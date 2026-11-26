# -*- coding: utf-8 -*-
"""
EDA (Exploratory Data Analysis): Analisis Tren per Event dan Prediksi Jumlah Penyewaan Jas (Sewa Jas Tanjungpinang)
Sesuai RTM Bab II.3: kondisi data, permasalahan data, summary data, visualisasi, pola/sebaran data.

Input : MENTAH.xlsx (sheet TRANSAKSI, DETAIL TRANSAKSI)  dan  DATA_BERSIH.xlsx (hasil bersihkan_data.py)
Output: <folder>/EDA_HASIL.xlsx  +  <folder>/grafik/EDA_*.png
Pemakaian: python eda_sewajas.py MENTAH.xlsx DATA_BERSIH.xlsx [folder_output]
"""
import os, re, sys
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MENTAH = sys.argv[1] if len(sys.argv) > 1 else "MENTAH.xlsx"
BERSIH = sys.argv[2] if len(sys.argv) > 2 else "DATA_BERSIH.xlsx"
OUT = sys.argv[3] if len(sys.argv) > 3 else "hasil_eda"
os.makedirs(os.path.join(OUT, "grafik"), exist_ok=True)
G = lambda f: os.path.join(OUT, "grafik", f)

BLUE, ORANGE, GREY, GREEN, RED = "#2F6B9A", "#D9822B", "#B8BEC6", "#5B9E6B", "#C0504D"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]


def simpan(fig, nama):
    fig.tight_layout(); fig.savefig(G(nama), dpi=170); plt.close(fig)


# ================================================================ data
raw = pd.read_excel(MENTAH, sheet_name="TRANSAKSI", dtype=object)
raw.columns = [c.strip() for c in raw.columns]
rawd = pd.read_excel(MENTAH, sheet_name="DETAIL TRANSAKSI", dtype=object)
rawd.columns = [c.strip() for c in rawd.columns]
t = pd.read_excel(BERSIH, sheet_name="LOG TRANSAKSI")
t["Tanggal Sewa"] = pd.to_datetime(t["Tanggal Sewa"])
d = pd.read_excel(BERSIH, sheet_name="LOG DETAIL TRANSAKSI")
te = t[t["Kategori Event"] != "Tidak diketahui"].copy()
EVENTS = list(te["Kategori Event"].value_counts().index)

KOSONG = {"", "-", "–", "—", "nan", "none", "tidak diketahui", "tidak ada"}


def kosong(v):
    return pd.isna(v) or str(v).replace("\xa0", " ").strip().lower() in KOSONG


# ================================================================ A. kondisi & masalah data MENTAH
def norm_id(x):
    m = re.search(r"(\d+)", str(x)); return f"SWJ{int(m.group(1)):04d}" if m else None


def format_tanggal(x):
    if pd.isna(x): return "kosong"
    if isinstance(x, (pd.Timestamp, __import__("datetime").datetime)): return "tanggal Excel (benar)"
    s = str(x).strip().lower()
    if re.fullmatch(r"\d{4}-\d{1,2}-\d{1,2}", s): return "teks yyyy-mm-dd"
    if re.fullmatch(r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}", s): return "teks dd/mm/yyyy"
    if re.fullmatch(r"\d{1,2} [a-z]+ \d{4}", s): return "teks 'd bulan yyyy'"
    return "tidak terbaca"


ringkas = pd.DataFrame({"Keterangan": [
    "Jumlah baris TRANSAKSI (mentah)", "Jumlah ID Transaksi unik (setelah ID dinormalkan)", "Baris ID ganda (dibuang)",
    "Jumlah baris DETAIL TRANSAKSI (mentah)", "Jumlah baris DETAIL TRANSAKSI (bersih)", "Jumlah transaksi bersih (dipakai analisis)",
    "Periode data", "Jumlah hari dalam periode", "Hari tanpa transaksi", "Jumlah kolom TRANSAKSI mentah"],
    "Nilai": [len(raw), raw["ID Transaksi"].map(norm_id).nunique(), len(raw) - raw["ID Transaksi"].map(norm_id).nunique(),
              len(rawd), len(d), len(t),
              f"{t['Tanggal Sewa'].min():%d/%m/%Y} - {t['Tanggal Sewa'].max():%d/%m/%Y}",
              (t["Tanggal Sewa"].max() - t["Tanggal Sewa"].min()).days + 1,
              (t["Tanggal Sewa"].max() - t["Tanggal Sewa"].min()).days + 1 - t["Tanggal Sewa"].nunique(), raw.shape[1]]})

mv = pd.DataFrame({"Kolom": raw.columns,
                   "Jumlah kosong/'-'": [int(raw[c].map(kosong).sum()) for c in raw.columns]})
mv["Persen"] = (mv["Jumlah kosong/'-'"] / len(raw) * 100).round(1)
mv["Catatan"] = ""
mv.loc[mv["Kolom"] == "Nama Paket", "Catatan"] = "'-' / kosong wajar untuk transaksi satuan (tanpa paket)"
mv.loc[mv["Kolom"] == "Jumlah Paket", "Catatan"] = "'-' / kosong dibaca 0 paket"
mv = mv.sort_values("Jumlah kosong/'-'", ascending=False).reset_index(drop=True)

ft = raw["Tanggal Sewa"].map(format_tanggal).value_counts().rename_axis("Format Tanggal Sewa (mentah)").reset_index(name="Jumlah")

var = []
for c in ["Kategori Pelanggan", "Tujuan Penyewaan", "Jenis Acara", "Jenis Transaksi"]:
    v = raw[c].dropna().astype(str)
    var.append({"Kolom": c, "Variasi penulisan (mentah)": v.nunique(),
                "Setelah huruf kecil & rapikan spasi": v.map(lambda s: re.sub(r"\s+", " ", s.replace("\xa0", " ")).strip().lower().strip(".")).nunique()})
var = pd.DataFrame(var)

# durasi/unit/biaya: pemeriksaan konsistensi data bersih
cek = pd.DataFrame({"Pemeriksaan (data bersih)": [
    "Total = Biaya Paket + Biaya Sewa Satuan + Biaya Tambahan (baris tidak cocok)",
    "Jumlah Jenis sama dengan Total Unit (baris sama)",
    "Transaksi tanpa Kategori Event (tidak ikut analisis tren)",
    "Nilai kosong tersisa di LOG TRANSAKSI"],
    "Hasil": [int(((t["Biaya Paket"].fillna(0) + t["Biaya Sewa Satuan"].fillna(0) + t["Biaya Tambahan"].fillna(0) - t["Total"]).abs() > 0.5).sum()),
              f"{int((t['Jumlah Jenis'] == t['Total Unit']).sum())} dari {len(t)}",
              int((t["Kategori Event"] == "Tidak diketahui").sum()),
              int(t.isna().sum().sum())]})

# ================================================================ B. statistik deskriptif
num = ["Total", "Durasi Sewa Hari", "Total Unit", "Jumlah Jenis", "Jumlah Paket", "Biaya Paket", "Biaya Sewa Satuan", "Biaya Tambahan"]
desk = t[num].describe().T[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]]
desk["skewness"] = t[num].skew()
desk = desk.rename(columns={"count": "n", "mean": "rata-rata", "std": "simpangan baku", "50%": "median"}).reset_index().rename(columns={"index": "Variabel"})

y = t.groupby(t["Tanggal Sewa"].dt.normalize()).size().reindex(pd.date_range(t["Tanggal Sewa"].min(), t["Tanggal Sewa"].max()), fill_value=0)
harian = y.describe().to_frame("Transaksi per hari").T
harian["median"] = y.median(); harian["modus"] = y.mode().iloc[0]; harian["skewness"] = y.skew(); harian["hari tanpa transaksi"] = int((y == 0).sum())

# outlier Total (IQR)
q1, q3 = t["Total"].quantile([.25, .75]); iqr = q3 - q1
batas = q3 + 1.5 * iqr
outl = t[t["Total"] > batas][["ID Transaksi", "Tanggal Sewa", "Kategori Event", "Jenis Transaksi", "Total Unit", "Durasi Sewa Hari", "Total"]]

# ringkasan harian per Event (semua analisis memakai data harian)
tgl_all = pd.date_range(t["Tanggal Sewa"].min(), t["Tanggal Sewa"].max())
seri_h = {"Semua Event": y}
for e_ in EVENTS:
    seri_h[e_] = te[te["Kategori Event"] == e_].groupby(te["Tanggal Sewa"].dt.normalize()).size().reindex(tgl_all, fill_value=0)
ev_tab = pd.DataFrame([{"Kategori Event": k, "Total transaksi": int(v.sum()), "Persen": round(v.sum() / y.sum() * 100, 1),
                        "Rata-rata per hari": v.mean(), "Median per hari": v.median(), "Maksimum per hari": int(v.max()),
                        "Hari ada transaksi": int((v > 0).sum()), "Hari tanpa transaksi": int((v == 0).sum())}
                       for k, v in seri_h.items()])
ev_biaya = te.groupby("Kategori Event")["Total"].agg(["count", "mean", "median", "std", "min", "max"]).loc[EVENTS].reset_index()

hr_tab = t["Hari"].value_counts().reindex(HARI).rename_axis("Hari").reset_index(name="Transaksi")
hr_tab["Persen"] = (hr_tab["Transaksi"] / len(t) * 100).round(1)
n_hari = pd.Series(y.index.dayofweek).value_counts().sort_index().values
hr_tab["Jumlah hari dalam periode"] = n_hari
hr_tab["Rata-rata per hari"] = (hr_tab["Transaksi"] / hr_tab["Jumlah hari dalam periode"]).round(2)

barang = d.groupby("Nama Barang").agg(Unit=("Jumlah Unit", "sum"), Baris=("ID Transaksi", "size")).sort_values("Unit", ascending=False).reset_index()
barang["Persen unit"] = (barang["Unit"] / barang["Unit"].sum() * 100).round(1)

# ================================================================ C. korelasi / hubungan
def cramers_v(a, b):
    ct = pd.crosstab(a, b)
    chi2 = stats.chi2_contingency(ct)[0]; n = ct.values.sum(); r, k = ct.shape
    phi2 = max(0, chi2 / n - (k - 1) * (r - 1) / (n - 1)); rr = r - (r - 1) ** 2 / (n - 1); kk = k - (k - 1) ** 2 / (n - 1)
    return np.sqrt(phi2 / max(min(kk - 1, rr - 1), 1e-9)), stats.chi2_contingency(ct)[1]


kat = {"Event": te["Kategori Event"], "Pelanggan": te["Kategori Pelanggan"], "Jenis Transaksi": te["Jenis Transaksi"],
       "Hari": te["Hari"]}      # "akhir pekan" tidak dimasukkan: turunan langsung dari Hari (V = 1, tidak informatif)
nama = list(kat)
V = pd.DataFrame(index=nama, columns=nama, dtype=float); P = V.copy()
for a in nama:
    for b in nama:
        V.loc[a, b], P.loc[a, b] = (1.0, 0.0) if a == b else cramers_v(kat[a], kat[b])
pasang = [{"Variabel 1": a, "Variabel 2": b, "Cramér's V": V.loc[a, b], "p-value chi-kuadrat": P.loc[a, b]}
          for i, a in enumerate(nama) for b in nama[i + 1:]]
pasang = pd.DataFrame(pasang).sort_values("Cramér's V", ascending=False).reset_index(drop=True)
pasang["Kekuatan"] = pd.cut(pasang["Cramér's V"], [-1, .1, .3, .5, 2], labels=["sangat lemah", "lemah", "sedang", "kuat"])

kn = ["Total", "Durasi Sewa Hari", "Total Unit", "Jumlah Paket"]
sp = t[kn].corr(method="spearman")

xt = pd.crosstab(te["Kategori Event"], te["Kategori Pelanggan"]).loc[EVENTS]
xt_pct = (xt.div(xt.sum(axis=1), axis=0) * 100).round(1)

# uji: apakah jumlah transaksi akhir pekan > hari kerja
ap = y[y.index.dayofweek >= 5]; hk = y[y.index.dayofweek < 5]
u = stats.mannwhitneyu(ap, hk, alternative="greater")
uji = pd.DataFrame({"Perbandingan": ["Rata-rata transaksi per hari: akhir pekan vs hari kerja"],
                    "Akhir pekan": [ap.mean()], "Hari kerja": [hk.mean()], "Uji": ["Mann-Whitney U (satu sisi)"],
                    "p-value": ["< 0,001" if u.pvalue < 0.001 else f"{u.pvalue:.3f}"]})

# ================================================================ D. grafik
# 1. rata-rata transaksi per hari menurut Event
fig, ax = plt.subplots(figsize=(8, 4))
nm1 = [k for k in seri_h if k != "Semua Event"]; v1 = [seri_h[k].mean() for k in nm1]
bs = ax.bar(nm1, v1, color=BLUE)
for b_, k in zip(bs, nm1):
    ax.text(b_.get_x() + b_.get_width() / 2, b_.get_height() + .03, f"{b_.get_height():.2f}\n(total {int(seri_h[k].sum())})", ha="center", fontsize=8)
ax.set_ylim(0, max(v1) * 1.25); ax.set_ylabel("Rata-rata transaksi per hari"); ax.set_title(f"Rata-rata transaksi per hari menurut Event (rata-rata semua Event {y.mean():.2f}/hari)")
simpan(fig, "EDA_01_rata2_harian_per_event.png")

# 2. garis harian per Event (rata-rata bergerak 7 hari)
fig, ax = plt.subplots(figsize=(10, 4.5))
for e, c in zip(EVENTS, [BLUE, ORANGE, GREEN, RED, "#7A5FA0", "#8C8C8C"]):
    ax.plot(tgl_all, seri_h[e].rolling(7, min_periods=1).mean(), "-", label=e, color=c, lw=1.8)
ax.set_ylabel("Transaksi per hari (rata-rata 7 hari)"); ax.set_title("Jumlah transaksi harian menurut Event (rata-rata bergerak 7 hari)"); ax.legend(frameon=False, ncol=3)
simpan(fig, "EDA_02_garis_harian_per_event.png")

# 3. histogram transaksi per hari
fig, ax = plt.subplots(figsize=(7.5, 4))
ax.hist(y.values, bins=np.arange(-0.5, y.max() + 1.5, 1), color=BLUE, edgecolor="white")
ax.axvline(y.mean(), color=ORANGE, ls="--", label=f"rata-rata {y.mean():.2f}"); ax.axvline(y.median(), color=GREEN, ls=":", label=f"median {y.median():.0f}")
ax.set_xlabel("Transaksi per hari"); ax.set_ylabel("Jumlah hari"); ax.set_title("Sebaran jumlah transaksi per hari"); ax.legend(frameon=False)
simpan(fig, "EDA_03_histogram_transaksi_harian.png")

# 4. per hari dalam seminggu
fig, ax = plt.subplots(figsize=(8, 4))
cols = [ORANGE if h in ("Sabtu", "Minggu") else BLUE for h in hr_tab["Hari"]]
bs = ax.bar(hr_tab["Hari"], hr_tab["Rata-rata per hari"], color=cols)
for b, v in zip(bs, hr_tab["Rata-rata per hari"]): ax.text(b.get_x() + b.get_width() / 2, v + .05, f"{v:.1f}", ha="center", fontsize=9)
ax.set_ylabel("Rata-rata transaksi per hari"); ax.set_title("Rata-rata transaksi menurut hari dalam seminggu"); ax.set_ylim(0, hr_tab["Rata-rata per hari"].max() * 1.15)
simpan(fig, "EDA_04_per_hari_dalam_seminggu.png")

# 5. boxplot total biaya per Event
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.boxplot([te.loc[te["Kategori Event"] == e, "Total"] / 1000 for e in EVENTS], tick_labels=EVENTS, patch_artist=True,
           boxprops=dict(facecolor="#DCE8F2"), medianprops=dict(color=ORANGE, lw=2), flierprops=dict(marker="o", ms=3, alpha=.5))
ax.set_ylabel("Total biaya per transaksi (ribu Rp)"); ax.set_title("Sebaran total biaya per transaksi menurut Event")
simpan(fig, "EDA_05_boxplot_biaya_per_event.png")

# 6. histogram total biaya + durasi
fig, axs = plt.subplots(1, 2, figsize=(10, 4))
axs[0].hist(t["Total"] / 1000, bins=20, color=BLUE, edgecolor="white"); axs[0].axvline(t["Total"].median() / 1000, color=ORANGE, ls="--", label=f"median {t['Total'].median() / 1000:.0f} rb")
axs[0].set_xlabel("Total biaya (ribu Rp)"); axs[0].set_ylabel("Jumlah transaksi"); axs[0].set_title("Sebaran total biaya"); axs[0].legend(frameon=False)
vc = t["Durasi Sewa Hari"].value_counts().sort_index()
axs[1].bar(vc.index.astype(str) + " hari", vc.values, color=BLUE)
for i, v in enumerate(vc.values): axs[1].text(i, v + 5, str(v), ha="center", fontsize=9)
axs[1].set_title("Durasi sewa"); axs[1].set_ylabel("Jumlah transaksi")
simpan(fig, "EDA_06_sebaran_biaya_dan_durasi.png")

# 7. proporsi jenis transaksi, pelanggan, event
fig, axs = plt.subplots(1, 3, figsize=(13, 4))
for ax, (jud, s) in zip(axs, [("Jenis transaksi", t["Jenis Transaksi"]), ("Kategori pelanggan", t["Kategori Pelanggan"]), ("Kategori Event", te["Kategori Event"])]):
    vc = s.value_counts()
    bs = ax.barh(vc.index[::-1], vc.values[::-1], color=BLUE)
    for b, v in zip(bs, vc.values[::-1]): ax.text(v + 3, b.get_y() + b.get_height() / 2, f"{v} ({v / vc.sum() * 100:.0f}%)", va="center", fontsize=8)
    ax.set_xlim(0, vc.max() * 1.35); ax.set_title(jud)
simpan(fig, "EDA_07_proporsi_kategori.png")

# 8. nilai kosong data mentah
mv_p = mv[(mv["Jumlah kosong/'-'"] > 0) & (mv["Kolom"] != "Nama Paket")].sort_values("Jumlah kosong/'-'")   # Nama Paket kosong itu wajar (transaksi satuan)
fig, ax = plt.subplots(figsize=(8, 5))
bs = ax.barh(mv_p["Kolom"], mv_p["Jumlah kosong/'-'"], color=RED)
for b, v, p in zip(bs, mv_p["Jumlah kosong/'-'"], mv_p["Persen"]): ax.text(v + 2, b.get_y() + b.get_height() / 2, f"{v} ({p:.0f}%)", va="center", fontsize=8)
ax.set_xlim(0, mv_p["Jumlah kosong/'-'"].max() * 1.2); ax.set_title(f"Nilai kosong atau '-' per kolom pada data mentah (n = {len(raw)} baris)\nNama Paket tidak ditampilkan: kosong wajar pada transaksi satuan", fontsize=10)
simpan(fig, "EDA_08_nilai_kosong_mentah.png")

# 9. heatmap Cramér's V
fig, ax = plt.subplots(figsize=(6.5, 5.5))
im = ax.imshow(V.values.astype(float), cmap="Blues", vmin=0, vmax=1)
ax.set_xticks(range(len(nama))); ax.set_xticklabels(nama, rotation=40, ha="right"); ax.set_yticks(range(len(nama))); ax.set_yticklabels(nama)
for i in range(len(nama)):
    for j in range(len(nama)): ax.text(j, i, f"{V.values[i, j]:.2f}", ha="center", va="center", fontsize=8, color="white" if V.values[i, j] > .55 else "black")
ax.spines[:].set_visible(False); fig.colorbar(im, shrink=.8, label="Cramér's V"); ax.set_title("Keterkaitan antar variabel kategorik")
simpan(fig, "EDA_09_heatmap_cramers_v.png")

# 10. Event x Pelanggan (persen baris)
fig, ax = plt.subplots(figsize=(8, 4.2))
bawah = np.zeros(len(EVENTS)); pal = [BLUE, ORANGE, GREEN, GREY]
for c, col in zip(xt_pct.columns, pal):
    ax.barh(xt_pct.index, xt_pct[c], left=bawah, label=c, color=col); bawah += xt_pct[c].values
ax.invert_yaxis(); ax.set_xlabel("Persen transaksi dalam Event"); ax.set_title("Komposisi kategori pelanggan pada tiap Event"); ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(.5, -.15))
simpan(fig, "EDA_10_event_x_pelanggan.png")

# 11. deret harian + rata-rata bergerak (pola waktu)
fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(y.index, y.values, color=GREY, lw=1, label="Transaksi per hari")
ax.plot(y.index, y.rolling(7, center=True).mean(), color=BLUE, lw=2, label="Rata-rata 7 hari (hanya untuk melihat pola)")
ax.set_ylabel("Transaksi per hari"); ax.set_title("Deret waktu jumlah transaksi harian"); ax.legend(frameon=False, loc="upper left")
simpan(fig, "EDA_11_deret_waktu_harian.png")

# ================================================================ E. Excel
sheets = {"RINGKASAN": ringkas, "NILAI KOSONG MENTAH": mv, "FORMAT TANGGAL MENTAH": ft, "VARIASI PENULISAN": var,
          "KONSISTENSI BERSIH": cek, "STATISTIK DESKRIPTIF": desk, "TRANSAKSI PER HARI": harian.reset_index(drop=True),
          "OUTLIER TOTAL": outl, "RINGKASAN PER EVENT": ev_tab, "BIAYA PER EVENT": ev_biaya,
          "PER HARI SEMINGGU": hr_tab, "UJI AKHIR PEKAN": uji, "BARANG": barang, "EVENT X PELANGGAN (%)": xt_pct.reset_index(),
          "CRAMERS V (PASANGAN)": pasang, "SPEARMAN NUMERIK": sp.reset_index().rename(columns={"index": "Variabel"})}
with pd.ExcelWriter(os.path.join(OUT, "EDA_HASIL.xlsx"), engine="openpyxl") as xw:
    for k, v in sheets.items(): v.to_excel(xw, sheet_name=k[:31], index=False)
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
wb = load_workbook(os.path.join(OUT, "EDA_HASIL.xlsx"))
for ws in wb:
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3864"); c.alignment = Alignment(horizontal="center", wrap_text=True)
    ws.freeze_panes = "A2"
    for col in ws.columns:
        w = max(len(str(c.value)) if c.value is not None else 0 for c in col[:60])
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(w + 2, 11), 60)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            if isinstance(c.value, float): c.number_format = "#,##0.00"
wb.save(os.path.join(OUT, "EDA_HASIL.xlsx"))

# ================================================================ ringkasan di layar
pd.set_option("display.width", 200)
print(ringkas.to_string(index=False)); print("\nNilai kosong mentah:\n", mv[mv.iloc[:, 1] > 0].to_string(index=False))
print("\nFormat tanggal mentah:\n", ft.to_string(index=False)); print("\nVariasi penulisan:\n", var.to_string(index=False))
print("\nKonsistensi:\n", cek.to_string(index=False)); print("\nDeskriptif:\n", desk.round(2).to_string(index=False))
print("\nTransaksi per hari:\n", harian.round(2).to_string(index=False)); print(f"\nOutlier Total > {batas:,.0f}: {len(outl)} transaksi")
print("\nRingkasan harian per Event:\n", ev_tab.round(2).to_string(index=False))
print("\nPer hari:\n", hr_tab.to_string(index=False)); print("\nUji akhir pekan:\n", uji.to_string(index=False))
print("\nCramér's V:\n", pasang.round(3).to_string(index=False)); print("\nSpearman:\n", sp.round(2).to_string())
print("\nEvent x pelanggan (%):\n", xt_pct.to_string()); print("\nBarang:\n", barang.to_string(index=False))
print("\nselesai:", os.path.join(OUT, "EDA_HASIL.xlsx"))
