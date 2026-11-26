# -*- coding: utf-8 -*-
"""
Pembersihan data: Analisis Tren Penyewaan Jas berdasarkan Jenis Event
Input : file MENTAH (.xlsx) -> sheet TRANSAKSI, DETAIL TRANSAKSI, KODE BARANG (acuan)
Output: file BERSIH (.xlsx) -> DATA BERSIH            (4 variabel utama untuk analisis: Tanggal Sewa, Kategori Event, Jumlah Jenis, Total Biaya)
                               LOG TRANSAKSI        (semua variabel sheet TRANSAKSI, sudah bersih)
                               LOG DETAIL TRANSAKSI   (semua variabel sheet DETAIL TRANSAKSI, sudah bersih)
                               CATATAN KOREKSI      (daftar tiap perubahan: baris mentah, ID, kolom, nilai mentah -> nilai bersih, aturan)
Definisi Event (atribut baru hasil feature engineering dari Tujuan Penyewaan + Jenis Acara):
  Pendidikan  : seminar, sidang, presentasi, wisuda, kegiatan kampus/sekolah, organisasi mahasiswa/pelajar (HMJ, BEM, UKM, OSIS) dll
  Profesional : wawancara/interview kerja, kegiatan profesional, acara formal dll
  Keluarga    : acara keluarga seperti pernikahan (termasuk pendamping pernikahan) dll
  Perayaan    : 17 Agustusan, acara keagamaan, dan acara lainnya (termasuk kegiatan organisasi/komunitas non-mahasiswa)
  Kreatif     : pemotretan, yearbook dll
Pemakaian: python bersihkan_data.py Mentah_2401020164.xlsx DATA_BERSIH.xlsx
"""
import re, sys, difflib, datetime as dt
import pandas as pd
import numpy as np
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

SRC = sys.argv[1] if len(sys.argv) > 1 else "MENTAH.xlsx"
OUT = sys.argv[2] if len(sys.argv) > 2 else "DATA_BERSIH.xlsx"

BULAN = {"januari":1,"februari":2,"maret":3,"april":4,"mei":5,"juni":6,"juli":7,
         "agustus":8,"september":9,"oktober":10,"november":11,"desember":12}
NAMA_BULAN = {v: k.title() for k, v in BULAN.items()}
NAMA_HARI = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]

# ---------------- fungsi bantu ----------------
def bersih_teks(x):
    """huruf kecil, buang spasi ganda / nbsp / titik di ujung; '-' dan sejenisnya dianggap kosong"""
    if pd.isna(x): return ""
    s = re.sub(r"\s+", " ", str(x).replace("\xa0", " ")).strip().lower().strip(".").strip()
    return "" if s in {"-", "–", "—", "tidak diketahui", "tidak ada", "nan"} else s

def cocok(x, kanonik, alias=None, cutoff=0.78):
    """samakan penulisan x dengan salah satu nilai baku (alias dulu, lalu typo/fuzzy)"""
    s = bersih_teks(x)
    if not s: return None
    if alias and s in alias: return alias[s]
    peta = {k.lower(): k for k in kanonik}
    if s in peta: return peta[s]
    h = difflib.get_close_matches(s, list(peta), n=1, cutoff=cutoff)
    return peta[h[0]] if h else None

def norm_id(x):
    m = re.search(r"(\d+)", str(x))
    return f"SWJ{int(m.group(1)):04d}" if m else None

def parse_tanggal(x):
    if pd.isna(x): return pd.NaT
    if isinstance(x, (pd.Timestamp, dt.datetime)): return pd.Timestamp(x).normalize()
    s = re.sub(r"\s+", " ", str(x)).strip().lower()
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m: return pd.Timestamp(int(m[1]), int(m[2]), int(m[3]))
    m = re.fullmatch(r"(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})", s)
    if m:
        y = int(m[3]); y += 2000 if y < 100 else 0
        return pd.Timestamp(y, int(m[2]), int(m[1]))
    m = re.fullmatch(r"(\d{1,2}) ([a-z]+) (\d{4})", s)
    if m and m[2] in BULAN: return pd.Timestamp(int(m[3]), BULAN[m[2]], int(m[1]))
    return pd.NaT

def parse_rupiah(x):
    if pd.isna(x): return None
    if isinstance(x, (int, float)): return float(x)
    s = re.sub(r"[^\d]", "", str(x))
    return float(s) if s else None

def parse_angka(x):
    """'2 hari' / '1 hr' / '3 unit' / 2 -> 2"""
    if pd.isna(x): return None
    m = re.search(r"\d+", str(x))
    return int(m[0]) if m else None

# ---------------- acuan baku ----------------
kb = pd.read_excel(SRC, sheet_name="KODE BARANG", dtype=object)
kb.columns = [c.strip() for c in kb.columns]
NAMA_KODE = dict(zip(kb["Kode Barang"], kb["Nama Barang"]))
HARGA_KODE = {k: parse_rupiah(v) for k, v in zip(kb["Kode Barang"], kb["Harga Satuan"])}
KODE_NAMA = {n.lower(): k for k, n in NAMA_KODE.items()}

PELANGGAN = ["Mahasiswa","Pelajar","Pekerja","Pegawai","Anggota organisasi","Masyarakat umum"]
PELANGGAN_ALIAS = {"mhs":"Mahasiswa","anggota org":"Anggota organisasi"}
# Kategori Pelanggan = siapa orangnya (4 kelompok); Kategori Event = acaranya apa.
# Pegawai digabung ke Pekerja. "Anggota organisasi" bukan kelompok pelanggan (organisasi itu sifat acara),
# jadi ditentukan lewat fungsi pelanggan_akhir() di bawah.
PELANGGAN_RINGKAS = {"Mahasiswa":"Mahasiswa","Pelajar":"Pelajar","Pekerja":"Pekerja","Pegawai":"Pekerja",
                     "Masyarakat umum":"Umum"}
JENIS_TRX_RINGKAS = {"Penyewaan Satuan":"Satuan","Paket One Set":"Paket","Kombinasi Paket dan Tambahan Barang":"Kombinasi"}

TUJUAN = ["Kegiatan organisasi","Kegiatan kampus","Kegiatan sekolah","Kegiatan profesional","Wisuda","Seminar",
          "Sidang","Presentasi","Pernikahan","Pemotretan","Wawancara kerja","Acara formal",
          "17 Agustusan (HUT Kemerdekaan RI)","Acara keagamaan","Yearbook"]
TUJUAN_ALIAS = {"nikahan":"Pernikahan","photoshoot":"Pemotretan","interview kerja":"Wawancara kerja",
                "keg. sekolah":"Kegiatan sekolah","keg. kampus":"Kegiatan kampus","keg. organisasi":"Kegiatan organisasi",
                "buku tahunan":"Yearbook","pendamping pernikahan":"Pernikahan"}
JENIS = ["Akademik","Pendidikan","Kampus","Organisasi","Profesional","Formal","Keluarga","Kreatif","Perayaan Kemerdekaan","Keagamaan"]
JENIS_ALIAS = {"professional":"Profesional"}

# kategori event: dicocokkan dari Tujuan Penyewaan dulu; bila kosong -> Jenis Acara
KAT_TUJUAN = [
    ("Pendidikan",  ["seminar","sidang","presentasi","wisuda","kampus","sekolah"]),
    ("Organisasi",  ["organisasi"]),            # sementara; diputuskan di bawah menurut Kategori Pelanggan
    ("Profesional", ["wawancara","interview","profesional","acara formal"]),
    ("Keluarga",    ["pernikahan","nikah","pendamping","keluarga"]),
    ("Perayaan",    ["17 agustus","agustusan","keagamaan"]),
    ("Kreatif",     ["pemotretan","photoshoot","yearbook"]),
]
KAT_JENIS = {"akademik":"Pendidikan","pendidikan":"Pendidikan","kampus":"Pendidikan","organisasi":"Organisasi",
             "profesional":"Profesional","formal":"Profesional","keluarga":"Keluarga",
             "perayaan kemerdekaan":"Perayaan","keagamaan":"Perayaan","kreatif":"Kreatif"}
def kategori(tujuan, jenis):
    t = tujuan.lower() if isinstance(tujuan, str) else ""
    for kat, kunci in KAT_TUJUAN:
        if any(k in t for k in kunci): return kat
    return KAT_JENIS.get(jenis.lower()) if isinstance(jenis, str) else None

# ================= DETAIL TRANSAKSI =================
det = pd.read_excel(SRC, sheet_name="DETAIL TRANSAKSI", dtype=object)
det.columns = [c.strip() for c in det.columns]

def norm_kode(x):
    if pd.isna(x): return None
    s = re.sub(r"[^A-Z0-9]", "", str(x).upper())
    m = re.fullmatch(r"(SWJ[A-Z]+)(\d+)", s)
    return f"{m[1]}{int(m[2]):02d}" if m and f"{m[1]}{int(m[2]):02d}" in NAMA_KODE else None

def kode_dari_nama(x):
    s = bersih_teks(x)
    if not s: return None
    alias = {"rompi":"vest","vets":"vest","clana":"celana","celana panjang":"celana","jas hitam pria":"jas hitam","rokk":"rok"}
    s = alias.get(s, s)
    s = re.sub(r"\s+\(", " (", s)
    if s in KODE_NAMA: return KODE_NAMA[s]
    h = difflib.get_close_matches(s, list(KODE_NAMA), n=1, cutoff=0.75)
    return KODE_NAMA[h[0]] if h else None

d = pd.DataFrame()
d["ID Transaksi"] = det["ID Transaksi"].map(norm_id)
kode = det["Kode Barang"].map(norm_kode)
kode = kode.where(kode.notna(), det["Nama Barang"].map(kode_dari_nama))
d["Kode Barang"] = kode
d["Nama Barang"] = kode.map(NAMA_KODE)
d["Jumlah Unit"] = det["Jumlah Unit"].map(parse_angka).fillna(1).astype(int)
SUMBER = ["Satuan","Paket","Tambahan"]
SUMBER_ALIAS = {"sewa satuan":"Satuan","paket one set":"Paket","tambahan barang":"Tambahan"}
d["Sumber Komponen"] = det["Sumber Komponen"].map(lambda v: cocok(v, SUMBER, SUMBER_ALIAS))
h_raw = det["Harga Satuan Normal"].map(parse_rupiah)
d["Harga Satuan Normal"] = [h if h is not None else HARGA_KODE.get(k) for h, k in zip(h_raw, d["Kode Barang"])]
d["Durasi Sewa Hari"] = det["Durasi Sewa Hari"].map(parse_angka)

def ukuran(x):
    if pd.isna(x): return None
    s = re.sub(r"\s+", "", str(x)).upper().strip(".")
    if s in {"-","–","—"}: return "-"
    if s == "2XL": return "XXL"
    return s if s in {"S","M","L","XL","XXL"} else None
d["Ukuran"] = det["Ukuran"].map(ukuran)
d["Biaya Tambahan Ukuran"] = det["Biaya Tambahan Ukuran"].map(parse_rupiah)
d["Total Harga Barang"] = det["Total Harga Barang"].map(parse_rupiah)

# ukuran kosong: barang yang memang tak berukuran -> "-"; XL/XXL berbiaya 10.000; sisanya tidak diketahui
tanpa_ukuran = {k for k, g in d.dropna(subset=["Ukuran"]).groupby("Kode Barang") if (g["Ukuran"] == "-").mean() > 0.9}
def isi_ukuran(r):
    if pd.notna(r["Ukuran"]): return r["Ukuran"]
    return "-" if r["Kode Barang"] in tanpa_ukuran else "Tidak diketahui"
d["Ukuran"] = d.apply(lambda r: r["Ukuran"] if pd.notna(r["Ukuran"]) else isi_ukuran(r), axis=1)
d["Biaya Tambahan Ukuran"] = [b if pd.notna(b) else (10000.0 if u in ("XL","XXL") else 0.0)
                              for b, u in zip(d["Biaya Tambahan Ukuran"], d["Ukuran"])]

# ================= TRANSAKSI =================
raw = pd.read_excel(SRC, sheet_name="TRANSAKSI", dtype=object)
raw.columns = [c.strip() for c in raw.columns]
raw["ID"] = raw["ID Transaksi"].map(norm_id)
n_awal = len(raw)
dup = raw["ID"].duplicated(keep="first")
df = raw.loc[~dup].copy().reset_index(drop=True)

t = pd.DataFrame()
t["ID Transaksi"] = df["ID"]
t["Tanggal Sewa"] = df["Tanggal Sewa"].map(parse_tanggal)
t["Bulan"] = t["Tanggal Sewa"].map(lambda x: f"{NAMA_BULAN[x.month]} {x.year}" if pd.notna(x) else None)
t["Hari"] = t["Tanggal Sewa"].map(lambda x: NAMA_HARI[x.weekday()] if pd.notna(x) else None)
t["Kategori Pelanggan"] = df["Kategori Pelanggan"].map(lambda v: cocok(v, PELANGGAN, PELANGGAN_ALIAS))
t["Tujuan Penyewaan"] = df["Tujuan Penyewaan"].map(lambda v: cocok(v, TUJUAN, TUJUAN_ALIAS))
t["Jenis Acara"] = df["Jenis Acara"].map(lambda v: cocok(v, JENIS, JENIS_ALIAS))
t["Kategori Event"] = [kategori(a, b) for a, b in zip(t["Tujuan Penyewaan"], t["Jenis Acara"])]

# --- aturan konsistensi pelanggan x event ---
def pelanggan_akhir(pel, event, tujuan):
    if pel == "Anggota organisasi":                 # Ormas bukan jenis pelanggan
        return "Mahasiswa" if event == "Pendidikan" else "Umum"
    if pd.isna(pel):                                 # pelanggan kosong: tebak dari tujuan, kalau tidak bisa -> Umum
        if event == "Pendidikan":
            return "Pelajar" if tujuan == "Kegiatan sekolah" else "Mahasiswa"
        return "Umum"
    return PELANGGAN_RINGKAS[pel]
n_ormas = (t["Kategori Pelanggan"] == "Anggota organisasi").sum()
n_pel_kosong = t["Kategori Pelanggan"].isna().sum()
t["Kategori Pelanggan"] = [pelanggan_akhir(p, e, tj) for p, e, tj in
                           zip(t["Kategori Pelanggan"], t["Kategori Event"], t["Tujuan Penyewaan"])]
# Pelajar yang ikut kegiatan organisasi (misal OSIS) dihitung sebagai Pendidikan
mask_osis = (t["Kategori Pelanggan"] == "Pelajar") & (t["Kategori Event"] == "Organisasi")
n_osis = int(mask_osis.sum())
t.loc[mask_osis, "Kategori Event"] = "Pendidikan"
# Mahasiswa yang ikut kegiatan organisasi (HMJ/BEM/UKM) dihitung sebagai Pendidikan (kegiatan kampus)
mask_mhs_org = (t["Kategori Pelanggan"] == "Mahasiswa") & (t["Kategori Event"] == "Organisasi")
n_mhs_org = int(mask_mhs_org.sum())
t.loc[mask_mhs_org, "Kategori Event"] = "Pendidikan"
n_mhs_prof = 0   # tidak ada lagi: wawancara kerja/acara formal oleh mahasiswa tetap Profesional (sesuai definisi Event)
# Organisasi yang tersisa (bukan mahasiswa/pelajar: komunitas, ormas, dll) = "acara lainnya" -> Perayaan
mask_org_sisa = t["Kategori Event"] == "Organisasi"
n_org_sisa = int(mask_org_sisa.sum())
t.loc[mask_org_sisa, "Kategori Event"] = "Perayaan"
# Event yang masih kosong (tujuan & jenis acara sama-sama kosong) diisi Event dominan pada Kategori Pelanggan yang sama
dom_event = (t.dropna(subset=["Kategori Event"]).groupby("Kategori Pelanggan")["Kategori Event"]
             .agg(lambda s: s.value_counts().idxmax()))
# Umum x Pendidikan sengaja dipertahankan: bisa saja orang tua/wali mahasiswa atau pelajar (misal saat wisuda)
mask_umum_pdd = (t["Kategori Pelanggan"] == "Umum") & (t["Kategori Event"] == "Pendidikan")
n_umum_pdd = int(mask_umum_pdd.sum())

# Kategori Event yang masih kosong (tujuan & jenis acara sama-sama kosong) diisi Event yang paling dominan
# pada Kategori Pelanggan yang sama, dihitung dari transaksi yang Event-nya sudah diketahui
mask_ev_kosong = t["Kategori Event"].isna()
n_event_imputasi = int(mask_ev_kosong.sum())
t.loc[mask_ev_kosong, "Kategori Event"] = t.loc[mask_ev_kosong, "Kategori Pelanggan"].map(dom_event)
print("Event kosong diisi Event dominan per Kategori Pelanggan:", n_event_imputasi,
      t.loc[mask_ev_kosong, ["ID Transaksi", "Kategori Pelanggan", "Kategori Event"]].values.tolist())

# duplikat detail dibuang; detail hanya untuk transaksi yang ada
d = d[d["ID Transaksi"].isin(t["ID Transaksi"])]

# durasi per transaksi
dur_raw = df["Durasi Sewa Hari"].map(parse_angka)
kembali = df["Tanggal Rencana Kembali"].map(parse_tanggal)
dur_sel = (kembali - t["Tanggal Sewa"]).dt.days
dur_det = d.groupby("ID Transaksi")["Durasi Sewa Hari"].agg(lambda s: s.dropna().mode().iloc[0] if s.dropna().size else None)
t["Durasi Sewa Hari"] = [a if pd.notna(a) else (b if pd.notna(b) and b > 0 else dur_det.get(i))
                         for a, b, i in zip(dur_raw, dur_sel, t["ID Transaksi"])]
t["Durasi Sewa Hari"] = t["Durasi Sewa Hari"].astype(float).astype("Int64")
t["Tanggal Rencana Kembali"] = [k if pd.notna(k) else s + pd.Timedelta(days=int(n)) if pd.notna(s) and pd.notna(n) else pd.NaT
                                for k, s, n in zip(kembali, t["Tanggal Sewa"], t["Durasi Sewa Hari"])]

# durasi detail kosong -> durasi transaksi
dmap = dict(zip(t["ID Transaksi"], t["Durasi Sewa Hari"]))
d["Durasi Sewa Hari"] = [a if pd.notna(a) else dmap.get(i) for a, i in zip(d["Durasi Sewa Hari"], d["ID Transaksi"])]
d["Durasi Sewa Hari"] = d["Durasi Sewa Hari"].astype(float).astype("Int64")

# total harga barang kosong -> (harga normal + biaya tambahan ukuran) x durasi x unit
def hitung_barang(r):
    if pd.notna(r["Total Harga Barang"]): return r["Total Harga Barang"]
    if pd.notna(r["Harga Satuan Normal"]) and pd.notna(r["Durasi Sewa Hari"]):
        return (r["Harga Satuan Normal"] + r["Biaya Tambahan Ukuran"]) * r["Durasi Sewa Hari"] * r["Jumlah Unit"]
    return None
d["Total Harga Barang"] = d.apply(hitung_barang, axis=1)
d = d.drop_duplicates().reset_index(drop=True)

# sumber komponen kosong: transaksi tanpa paket -> Satuan
pk_raw = df["Jumlah Paket"].map(parse_angka)
t["Jumlah Paket"] = pk_raw.fillna(0).astype(int)
pk_map = dict(zip(t["ID Transaksi"], t["Jumlah Paket"]))
d["Sumber Komponen"] = [s if pd.notna(s) else ("Satuan" if pk_map.get(i, 0) == 0 else "Paket")
                        for s, i in zip(d["Sumber Komponen"], d["ID Transaksi"])]

# baris detail kembar yang lolos karena ada kolom kosong saat pengecekan pertama
d = d.drop_duplicates().reset_index(drop=True)
unit_raw = dict(zip(t["ID Transaksi"], df["Total Unit"].map(parse_angka)))
tot_raw = dict(zip(t["ID Transaksi"], df["Total"].map(parse_rupiah)))
buang = []
for idt, g in d.groupby("ID Transaksi"):
    unit_t, tot_t = unit_raw.get(idt), tot_raw.get(idt)
    satuan = pk_map.get(idt, 0) == 0
    unit_d, sum_d = g["Jumlah Unit"].sum(), g["Total Harga Barang"].sum()
    def kelebihan(u, sm):
        return (pd.notna(unit_t) and u > unit_t) or (satuan and pd.notna(tot_t) and sm > tot_t)
    if not kelebihan(unit_d, sum_d): continue
    kand = g[g.duplicated(["Kode Barang", "Sumber Komponen"], keep=False)].copy()
    kand["tdk"] = kand["Ukuran"] == "Tidak diketahui"
    kand = kand.sort_values("tdk", ascending=False, kind="stable")   # yang ukurannya kosong dibuang dulu
    for i, r in kand.iterrows():
        if not kelebihan(unit_d, sum_d): break
        buang.append(i); unit_d -= r["Jumlah Unit"]; sum_d -= r["Total Harga Barang"]
n_kembar = len(buang)
d = d.drop(index=buang).reset_index(drop=True)

# ukuran "Tidak diketahui": kalau ada biaya ukuran 10.000 -> XL, selain itu ukuran paling umum untuk barang tsb (non XL)
umum = {k: g["Ukuran"].value_counts().sort_index().idxmax()
        for k, g in d[d["Ukuran"].isin(["S", "M", "L"])].groupby("Kode Barang")}
n_ukuran_kosong = int((d["Ukuran"] == "Tidak diketahui").sum())
d["Ukuran"] = [("XL" if b >= 10000 else umum.get(k, "M")) if u == "Tidak diketahui" else u
               for u, b, k in zip(d["Ukuran"], d["Biaya Tambahan Ukuran"], d["Kode Barang"])]

# paket
def nama_paket(v, n):
    s = bersih_teks(v)
    if s: return "One Set"
    return "One Set" if n > 0 else "Tidak ada"
t["Nama Paket"] = [nama_paket(v, n) for v, n in zip(df["Nama Paket"], t["Jumlah Paket"])]

# jenis transaksi
JT = ["Penyewaan Satuan","Paket One Set","Kombinasi Paket dan Tambahan Barang"]
def jenis_trx(v, idt, n):
    s = bersih_teks(v)
    if "kombinasi" in s: return JT[2]
    if "paket" in s: return JT[1]
    if "satuan" in s: return JT[0]
    if n == 0: return JT[0]
    src = set(d.loc[d["ID Transaksi"] == idt, "Sumber Komponen"])
    return JT[2] if src - {"Paket"} else JT[1]
t["Jenis Transaksi"] = [jenis_trx(v, i, n) for v, i, n in zip(df["Jenis Transaksi"], t["ID Transaksi"], t["Jumlah Paket"])]

# jumlah jenis & total unit (kosong -> dihitung dari detail)
jj = d.groupby("ID Transaksi")["Kode Barang"].nunique()
tu = d.groupby("ID Transaksi")["Jumlah Unit"].sum()
# selalu dihitung dari detail supaya cocok dengan sheet LOG DETAIL TRANSAKSI
t["Jumlah Jenis"] = [jj.get(i) for i in t["ID Transaksi"]]
t["Total Unit"]   = [tu.get(i) for i in t["ID Transaksi"]]
for c in ["Jumlah Jenis", "Total Unit"]: t[c] = t[c].astype(float).astype("Int64")

# biaya
bp = df["Biaya Paket"].map(parse_rupiah); bt = df["Biaya Tambahan"].map(parse_rupiah); tt = df["Total"].map(parse_rupiah)
det_sum = d.groupby("ID Transaksi")["Total Harga Barang"].sum()
B, T_, TOT = [], [], []
for p, a, tot, i in zip(bp, bt, tt, t["ID Transaksi"]):
    p = None if pd.isna(p) else p; a = None if pd.isna(a) else a; tot = None if pd.isna(tot) else tot
    if tot is None:
        tot = p + a if p is not None and a is not None else det_sum.get(i)
    if p is None and tot is not None and a is not None: p = tot - a
    if a is None and tot is not None and p is not None: a = tot - p
    B.append(p); T_.append(a); TOT.append(tot)
t["Biaya Paket"], t["Biaya Tambahan"], t["Total Biaya"] = B, T_, TOT

# --- konsistensi komponen biaya: Total = Biaya Paket + Biaya Sewa Satuan + Biaya Tambahan ---
# Biaya Tambahan = biaya di luar harga dasar (selisih ukuran XL/XXL + barang tambahan di luar paket).
# Pada transaksi Satuan tidak ada paket, jadi harga dasar barang masuk "Biaya Sewa Satuan",
# dan hanya selisih ukuran yang menjadi "Biaya Tambahan" (sebelumnya seluruh nilai transaksi tercatat sebagai tambahan).
uk_sat = (d[d["Sumber Komponen"] == "Satuan"]
          .assign(u=lambda x: x["Biaya Tambahan Ukuran"] * x["Durasi Sewa Hari"].astype(float) * x["Jumlah Unit"])
          .groupby("ID Transaksi")["u"].sum())
sat = (t["Jenis Transaksi"] == "Penyewaan Satuan")
uk_t = t["ID Transaksi"].map(uk_sat).fillna(0.0)
t["Biaya Sewa Satuan"] = 0.0
t.loc[sat, "Biaya Sewa Satuan"] = (t["Total Biaya"] - t["Biaya Paket"].fillna(0) - uk_t)[sat]
t.loc[sat, "Biaya Tambahan"] = uk_t[sat]
sel = (t["Biaya Paket"].fillna(0) + t["Biaya Sewa Satuan"] + t["Biaya Tambahan"].fillna(0) - t["Total Biaya"]).abs()
print("transaksi dengan komponen biaya tidak cocok total:", int((sel > 0.5).sum()))

# ================= CATATAN KOREKSI (jejak tiap perubahan, mentah -> bersih) =================
def _fmt(v):
    if v is None or (not isinstance(v, (list, tuple)) and pd.isna(v)): return "(kosong)"
    if isinstance(v, (pd.Timestamp, dt.datetime)): return pd.Timestamp(v).strftime("%d/%m/%Y")
    if isinstance(v, float) and v == int(v): return str(int(v))
    return str(v).strip()
def _angka(v):
    try: return float(v)
    except Exception: return None
baris_mentah = (raw.index[~dup] + 2).tolist()          # nomor baris di sheet TRANSAKSI mentah (header = baris 1)
koreksi = []
for i, rid in enumerate(raw.loc[dup, "ID"].tolist()):
    koreksi.append([int(raw.index[dup][i] + 2), rid, "(seluruh baris)", rid, "(dibuang)", "ID Transaksi dobel: simpan kemunculan pertama, buang sisanya"])
KOL = [("Tanggal Sewa", "Tanggal Sewa", "Format tanggal diseragamkan menjadi satu jenis tanggal"),
       ("Kategori Pelanggan", "Kategori Pelanggan", "Penulisan diseragamkan; Anggota organisasi -> Mahasiswa/Umum, Pegawai -> Pekerja, kosong diisi dari tujuan"),
       ("Tujuan Penyewaan", "Tujuan Penyewaan", "Penulisan diseragamkan ke nilai baku (alias dan typo dicocokkan)"),
       ("Jenis Acara", "Jenis Acara", "Penulisan diseragamkan ke nilai baku (alias dan typo dicocokkan)"),
       ("Jenis Transaksi", "Jenis Transaksi", "Penulisan diseragamkan ke Satuan/Paket/Kombinasi"),
       ("Durasi Sewa Hari", "Durasi Sewa Hari", "Teks diubah ke angka; kosong dihitung dari tanggal kembali atau detail"),
       ("Total Unit", "Total Unit", "Dihitung ulang dari sheet detail bersih"),
       ("Jumlah Jenis", "Jumlah Jenis", "Dihitung ulang dari sheet detail bersih"),
       ("Biaya Paket", "Biaya Paket", "Teks diubah ke angka; kosong dihitung dari Total dan Biaya Tambahan"),
       ("Biaya Tambahan", "Biaya Tambahan", "Teks diubah ke angka; pada transaksi Satuan hanya berisi selisih ukuran (harga dasar masuk Biaya Sewa Satuan)"),
       ("Total", "Total Biaya", "Teks diubah ke angka; kosong dihitung dari Biaya Paket + Biaya Tambahan atau detail")]
for kr, kb_, aturan in KOL:
    for j in range(len(df)):
        mv, bv = df[kr].iloc[j], t[kb_].iloc[j]
        if kr == "Tanggal Sewa" and isinstance(mv, (pd.Timestamp, dt.datetime)) and pd.notna(bv) and pd.Timestamp(mv).normalize() == pd.Timestamp(bv): continue
        a, b = _angka(mv), _angka(bv)
        if a is not None and b is not None and not isinstance(mv, str) and a == b: continue
        if kb_ == "Jenis Transaksi": bv = JENIS_TRX_RINGKAS.get(bv, bv)
        if _fmt(mv) == _fmt(bv): continue
        koreksi.append([baris_mentah[j], t["ID Transaksi"].iloc[j], kr, _fmt(mv), _fmt(bv), aturan])
for nama, mask, aturan in [("Kategori Event", mask_osis | mask_mhs_org, "Kegiatan organisasi oleh mahasiswa/pelajar -> Pendidikan"),
                           ("Kategori Event", mask_org_sisa, "Kegiatan organisasi non-mahasiswa/pelajar -> Perayaan (acara lainnya)"),
                           ("Kategori Event", mask_ev_kosong, "Tujuan dan Jenis Acara kosong: Event diisi Event dominan pada Kategori Pelanggan yang sama")]:
    for j in np.where(mask.values)[0]:
        koreksi.append([baris_mentah[j], t["ID Transaksi"].iloc[j], nama,
                        f"Tujuan={_fmt(df['Tujuan Penyewaan'].iloc[j])}; Jenis Acara={_fmt(df['Jenis Acara'].iloc[j])}", t["Kategori Event"].iloc[j], aturan])
koreksi.append(["-", "(sheet DETAIL)", "(baris detail)", f"{len(det)} baris", f"{len(d)} baris",
                f"Baris detail dobel/kembar dibuang ({len(det) - len(d)} baris, termasuk {n_kembar} baris kembar yang ketahuan dari pemeriksaan unit dan total); nilai kosong di detail diisi sesuai aturan di laporan Bab III.4"])
log_k = pd.DataFrame(koreksi, columns=["Baris Mentah (TRANSAKSI)", "ID Transaksi", "Kolom", "Nilai Mentah", "Nilai Bersih", "Aturan"])
log_k = log_k.sort_values(["Baris Mentah (TRANSAKSI)"], key=lambda c: pd.to_numeric(c, errors="coerce"), kind="stable").reset_index(drop=True)
print("catatan koreksi:", len(log_k), "baris")


t = t.sort_values(["Tanggal Sewa", "ID Transaksi"]).reset_index(drop=True)
d = d.sort_values(["ID Transaksi", "Kode Barang"]).reset_index(drop=True)

# ---------- ringkasan ----------
print(f"transaksi mentah {n_awal} | duplikat dibuang {dup.sum()} | unik {len(t)} | detail bersih {len(d)}")
print("kategori event:\n" + t["Kategori Event"].value_counts(dropna=False).to_string())
print("sisa kosong TRANSAKSI:\n" + t.isna().sum()[lambda s: s > 0].to_string())
print("sisa kosong DETAIL:\n" + d.isna().sum()[lambda s: s > 0].to_string())
print(f"Ormas diubah: {n_ormas} | pelanggan kosong diisi: {n_pel_kosong} | Pelajar+Organisasi -> Pendidikan: {n_osis}")
print(f"Mahasiswa+Profesional -> Pendidikan: {n_mhs_prof} | Mahasiswa+Organisasi -> Pendidikan: {n_mhs_org} | Umum+Pendidikan dipertahankan: {n_umum_pdd}")
print(f"Organisasi non-mahasiswa/pelajar -> Perayaan (acara lainnya): {n_org_sisa}")
print(f"baris detail kembar dibuang: {n_kembar} | ukuran kosong diisi: {n_ukuran_kosong}")
print("tujuan kosong:", t["Tujuan Penyewaan"].isna().sum(), "| jenis acara kosong:", t["Jenis Acara"].isna().sum())

# ================= TULIS EXCEL =================
data_bersih = t.dropna(subset=["Tanggal Sewa", "Kategori Event", "Total Biaya"])[["Tanggal Sewa", "Kategori Event", "Jumlah Jenis", "Total Biaya"]].copy()
data_bersih["Total Biaya"] = (data_bersih["Total Biaya"] / 1000).round().astype(int)   # dalam ribuan rupiah (hilangkan 000)
data_bersih = data_bersih.rename(columns={"Total Biaya": "Total Biaya (Ribu Rp)"})
log_t = t[["ID Transaksi","Tanggal Sewa","Bulan","Hari","Kategori Pelanggan",
           "Kategori Event","Tujuan Penyewaan","Jenis Acara","Jenis Transaksi","Nama Paket","Jumlah Paket","Jumlah Jenis","Total Unit",
           "Durasi Sewa Hari","Tanggal Rencana Kembali","Biaya Paket","Biaya Sewa Satuan","Biaya Tambahan","Total Biaya"]].copy()
log_t["Jenis Transaksi"] = log_t["Jenis Transaksi"].map(JENIS_TRX_RINGKAS)
for c in ["Kategori Pelanggan","Kategori Event","Tujuan Penyewaan","Jenis Acara"]:
    log_t[c] = log_t[c].fillna("Tidak diketahui")
log_t = log_t.rename(columns={"Total Biaya": "Total"})
log_d = d.copy()

with pd.ExcelWriter(OUT, engine="openpyxl") as xw:
    data_bersih.to_excel(xw, sheet_name="DATA BERSIH", index=False)
    log_t.to_excel(xw, sheet_name="LOG TRANSAKSI", index=False)
    log_d.to_excel(xw, sheet_name="LOG DETAIL TRANSAKSI", index=False)
    log_k.to_excel(xw, sheet_name="CATATAN KOREKSI", index=False)

wb = load_workbook(OUT)
hdr = PatternFill("solid", fgColor="1F3864")
for ws in wb:
    for c in ws[1]:
        c.font = Font(name="Arial", bold=True, color="FFFFFF", size=10); c.fill = hdr
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"
    for col in ws.columns:
        w = max(len(str(c.value)) if c.value is not None else 0 for c in col[:200])
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(w + 3, 14), 40)
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font = Font(name="Arial", size=10)
    heads = {c.value: c.column for c in ws[1]}
    for name, col in heads.items():
        if "Tanggal" in name:
            for r in range(2, ws.max_row + 1): ws.cell(r, col).number_format = "dd/mm/yyyy"
        if name in ("Total","Biaya Paket","Biaya Sewa Satuan","Biaya Tambahan","Total Biaya (Ribu Rp)","Harga Satuan Normal","Biaya Tambahan Ukuran","Total Harga Barang","Total Biaya"):
            for r in range(2, ws.max_row + 1): ws.cell(r, col).number_format = "#,##0"
wb.save(OUT)
print("tersimpan:", OUT)
