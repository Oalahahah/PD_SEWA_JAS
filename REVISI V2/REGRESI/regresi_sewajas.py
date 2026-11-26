#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Model regresi linear: Analisis Tren per Event dan Prediksi Jumlah Penyewaan Jas (Sewa Jas Tanjungpinang)

Dua bagian model (sesuai proposal dan arahan dosen):
  A. PREDIKSI  : jumlah transaksi HARIAN diregresikan terhadap urutan hari (regresi linear sederhana, rumus langsung/OLS).
                 Prediksi HANYA satu hari ke depan (1 Oktober 2026), untuk total maupun tiap Event, dan diuji bertahap
                 (walk-forward: tiap hari pada bagian testing diprediksi dari seluruh hari sebelumnya).
                 Data dibagi BERURUTAN menurut waktu: training -> validasi -> testing.
                   M1  Hari ke  (model regresi linear: Jumlah = Intercept + Slope x Hari ke)
                   B1  rata-rata data training (pembanding)
                   B2  nilai hari yang sama minggu lalu (pembanding)
  B. TREN      : jumlah transaksi HARIAN tiap Event diregresikan terhadap urutan hari (model yang sama dengan bagian A),
                 kemiringannya dibaca sebagai ARAH tren (kemiringan per hari, perubahan selama periode, R2, p-value,
                 interval kepercayaan 95%, koreksi Holm). Semua analisis memakai data harian; tidak ada agregasi bulanan.

Pemakaian:
    python regresi_sewajas.py DATA_BERSIH.xlsx [folder_output] [--split 60-20-20]

--split  : "a-b-c" = jumlah hari training-validasi-testing (jumlahnya harus sama dengan jumlah hari data),
           atau persen yang berjumlah 100, misalnya 60-20-20.
           Bawaan 60-20-20 (training 60%, validasi 20%, testing 20%, berurutan menurut waktu; sama dengan
           pembagian di perhitungan_prediksi_oktober_sewajas.xlsx). Contoh pembagian dalam hari: 110-36-37.
Keluaran: HASIL_MODEL.xlsx + folder grafik (PNG), termasuk grafik per tanggal dengan pembagian data.
"""
import os, sys, argparse
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ap = argparse.ArgumentParser()
ap.add_argument("bersih")
ap.add_argument("out", nargs="?", default="hasil_model")
ap.add_argument("--split", default="60-20-20")
args = ap.parse_args()
os.makedirs(os.path.join(args.out, "grafik"), exist_ok=True)

BLUE, ORANGE, GREY, GREEN = "#2F6B9A", "#D9822B", "#B8BEC6", "#5B9E6B"
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
NAMA_BLN = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun", 7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})

# ============================================================ data
t = pd.read_excel(args.bersih, sheet_name="LOG TRANSAKSI")
t["Tanggal Sewa"] = pd.to_datetime(t["Tanggal Sewa"])
tgl = pd.date_range(t["Tanggal Sewa"].min(), t["Tanggal Sewa"].max())
y = t.groupby(t["Tanggal Sewa"].dt.normalize()).size().reindex(tgl, fill_value=0).values.astype(float)
n = len(y)
x = np.arange(1, n + 1, dtype=float)
weekend = (tgl.dayofweek >= 5).astype(float)
naif7 = np.full(n, np.nan)
naif7[7:] = y[:-7]

# ============================================================ pembagian berurutan
p = [float(v) for v in args.split.split("-")]
if abs(sum(p) - 100) < 1e-9 and sum(p) != n:
    a_ = int(round(n * p[0] / 100)); b_ = int(round(n * (p[0] + p[1]) / 100))
elif int(sum(p)) == n:
    a_ = int(p[0]); b_ = int(p[0] + p[1])
else:
    sys.exit(f"--split harus berjumlah 100 (persen) atau {n} (hari); diberikan {sum(p):g}")
SEG = {"Training": (0, a_), "Validasi": (a_, b_), "Testing": (b_, n)}
seg = np.array(["Training"] * a_ + ["Validasi"] * (b_ - a_) + ["Testing"] * (n - b_))
print(f"Data harian: {n} hari ({tgl[0]:%d/%m/%Y} - {tgl[-1]:%d/%m/%Y}); "
      + ", ".join(f"{k} {j - i} hari ({tgl[i]:%d/%m} - {tgl[j - 1]:%d/%m})" for k, (i, j) in SEG.items()))


# ============================================================ regresi linear (OLS, rumus langsung)
def fit(X, upto, start=0):
    A = np.c_[np.ones(n), X]
    koef = np.linalg.lstsq(A[start:upto], y[start:upto], rcond=None)[0]
    return koef, A @ koef


def metrik(pred, i, j):
    e = y[i:j] - pred[i:j]
    ok = ~np.isnan(e)
    e, a = e[ok], y[i:j][ok]
    pos = a > 0
    return dict(MSE=np.mean(e ** 2), RMSE=np.sqrt(np.mean(e ** 2)), MAE=np.mean(np.abs(e)),
                R2=1 - np.sum(e ** 2) / np.sum((a - a.mean()) ** 2),
                Akurasi_1_WAPE=1 - np.sum(np.abs(e)) / np.sum(a),
                MAPE_hari_tidak_nol=np.mean(np.abs(e[pos] / a[pos])) * 100)


FITUR = {"M1 Hari ke": (x[:, None], 0)}                      # satu variabel penjelas: waktu (sesuai proposal)
pred, koef = {}, {}
for nm, (X, st) in FITUR.items():
    koef[nm], pred[nm] = fit(X, a_, st)
pred["B1 Rata-rata training"] = np.full(n, y[:a_].mean())
pred["B2 Hari sama minggu lalu"] = naif7

baris = []
for nm, pr in pred.items():
    for sg, (i, j) in SEG.items():
        baris.append({"Model": nm, "Bagian data": sg, "Jumlah hari": j - i, **metrik(pr, i, j)})
ev = pd.DataFrame(baris)
print("\nEvaluasi (model dilatih pada bagian training):")
print(ev.pivot(index="Model", columns="Bagian data", values="RMSE").reindex(list(pred), columns=list(SEG)).round(3).to_string())

terbaik = "M1 Hari ke"                                     # model regresi linear tunggal
print("Model regresi:", terbaik)

# prediksi hari pertama periode berikutnya, model dilatih pada training dan pada seluruh data
besok = tgl[-1] + pd.Timedelta(days=1)
fb = {"M1 Hari ke": [n + 1]}
pr_rows = []
for nm, (X, st) in FITUR.items():
    k_tr = koef[nm]; k_all = fit(X, n, st)[0]
    pr_rows.append({"Model": nm, "Tanggal": besok.date(), "Hari": HARI[besok.dayofweek],
                    "Prediksi (model training saja)": float(k_tr @ np.r_[1, fb[nm]]),
                    "Prediksi (model seluruh data)": float(k_all @ np.r_[1, fb[nm]])})
pr_hari = pd.DataFrame(pr_rows)
pr_hari["Pembulatan (training)"] = pr_hari["Prediksi (model training saja)"].round().clip(lower=0).astype(int)
pr_hari["Pembulatan (seluruh data)"] = pr_hari["Prediksi (model seluruh data)"].round().clip(lower=0).astype(int)
print(f"\nPrediksi {besok:%d/%m/%Y} ({HARI[besok.dayofweek]}):\n", pr_hari.iloc[:, [0, 3, 4, 5, 6]].round(3).to_string(index=False))

# tabel harian aktual vs prediksi
harian = pd.DataFrame({"Hari ke": x.astype(int), "Tanggal": tgl.date, "Hari": [HARI[d] for d in tgl.dayofweek], "Bagian data": seg, "Aktual": y})
for nm in pred:
    harian[nm] = pred[nm]

# ============================================================ A2. harian per Event + walk-forward (satu hari ke depan)
te_h = t[t["Kategori Event"].notna() & (t["Kategori Event"] != "Tidak diketahui")].copy()
EVS = list(te_h["Kategori Event"].value_counts().index)
SERI = {"Semua Event": y}
for e_ in EVS:
    SERI[e_] = te_h[te_h["Kategori Event"] == e_].groupby(te_h["Tanggal Sewa"].dt.normalize()).size().reindex(tgl, fill_value=0).values.astype(float)


def ols_k(yy, k):
    """koefisien (intercept, slope) dari hari ke-1 sampai ke-k"""
    return np.linalg.lstsq(np.c_[np.ones(k), x[:k]], yy[:k], rcond=None)[0]


def metrik_s(a, p):
    e = a - p; sst = np.sum((a - a.mean()) ** 2)
    return dict(RMSE=np.sqrt(np.mean(e ** 2)), MAE=np.mean(np.abs(e)),
                R2=(1 - np.sum(e ** 2) / sst) if sst > 0 else np.nan,
                Akurasi_1_WAPE=(1 - np.sum(np.abs(e)) / np.sum(a)) if np.sum(a) > 0 else np.nan)


ev_rows, wf_rows, pr_rows2 = [], [], []
for nm_s, yy in SERI.items():
    k_tr = ols_k(yy, a_); k_all = ols_k(yy, n); p_tr = k_tr[0] + k_tr[1] * x
    for sg, (i, j) in SEG.items():
        ev_rows.append({"Seri": nm_s, "Bagian data": sg, "Jumlah hari": j - i, **metrik_s(yy[i:j], p_tr[i:j])})
    # walk-forward: tiap hari testing diprediksi dari semua hari sebelumnya (satu hari ke depan, bertahap)
    pw = np.array([ols_k(yy, tt)[0] + ols_k(yy, tt)[1] * x[tt] for tt in range(b_, n)])
    wf_rows.append({"Seri": nm_s, "Jumlah hari": n - b_, "Total transaksi": int(yy.sum()), **metrik_s(yy[b_:], pw)})
    ph_tr = k_tr[0] + k_tr[1] * (n + 1); ph_all = k_all[0] + k_all[1] * (n + 1)
    pr_rows2.append({"Seri": nm_s, "Tanggal": besok.date(), "Hari": HARI[besok.dayofweek],
                     "Prediksi (model training saja)": ph_tr, "Prediksi (model seluruh data)": ph_all,
                     "Pembulatan (training)": int(max(round(ph_tr), 0)), "Pembulatan (seluruh data) = PREDIKSI RESMI": int(max(round(ph_all), 0))})
ev_s = pd.DataFrame(ev_rows); wf_s = pd.DataFrame(wf_rows); pr_s = pd.DataFrame(pr_rows2)
print("\nPrediksi satu hari ke depan (%s) per seri:" % f"{besok:%d/%m/%Y}")
print(pr_s.round(3).iloc[:, [0, 3, 4, 6]].to_string(index=False))
print("\nWalk-forward (testing, satu hari ke depan bertahap):")
print(wf_s.round(3).to_string(index=False))

# ============================================================ B. tren per Event (harian)
# Regresi harian: Jumlah transaksi per hari = Intercept + Slope x Hari ke, dihitung untuk total dan tiap Event.
tc = stats.t.ppf(0.975, n - 2)
rows = []
for nm_s, yy in SERI.items():
    lr = stats.linregress(x, yy)
    rows.append({"Event": nm_s, "Total transaksi": int(yy.sum()), "Hari ada transaksi": int((yy > 0).sum()),
                 "Kemiringan (transaksi/hari)": lr.slope, "Intercept": lr.intercept,
                 "Perubahan selama periode (transaksi/hari)": lr.slope * (n - 1),
                 "R2": lr.rvalue ** 2, "p-value": lr.pvalue,
                 "CI95 bawah": lr.slope - tc * lr.stderr, "CI95 atas": lr.slope + tc * lr.stderr})
tren = pd.DataFrame(rows)
# koreksi Holm hanya untuk Event (baris "Semua Event" tidak ikut keluarga uji)
ok = tren["Event"] != "Semua Event"
pv = tren.loc[ok, "p-value"].values; urut = np.argsort(pv); mm = len(pv); holm = np.empty(mm); mx = 0
for rank, idx in enumerate(urut):
    mx = max(mx, (mm - rank) * pv[idx]); holm[idx] = min(mx, 1.0)
tren.loc[ok, "p-value Holm"] = holm
pk = tren["p-value Holm"].fillna(tren["p-value"]); kem = tren["Kemiringan (transaksi/hari)"]
tren["Arah tren"] = np.where(pk < 0.05, np.where(kem > 0, "naik (signifikan)", "turun (signifikan)"),
                             np.where(tren["R2"] < 0.001, "datar (tidak ada tren jelas)",
                                      np.where(kem > 0, "cenderung naik (tidak signifikan)", "cenderung turun (tidak signifikan)")))
tren["Catatan"] = "p-value harian cenderung optimistis (hitungan harian banyak bernilai 0/1 dan ada pola akhir pekan): tafsirkan bersama besar kemiringan dan R2"
tren.loc[tren["Event"] == "Perayaan", "Catatan"] = ("campuran 17 Agustusan (hanya muncul di Agustus) dan kegiatan organisasi/komunitas non-mahasiswa; "
                                                    "pola tidak seragam sehingga garis lurus kurang cocok, tafsirkan hati-hati")
print("\nTren harian per Event:")
print(tren[["Event", "Total transaksi", "Kemiringan (transaksi/hari)", "R2", "p-value", "p-value Holm", "Arah tren"]].round(4).to_string(index=False))

# ============================================================ grafik
# 1. aktual vs prediksi
fig, ax = plt.subplots(figsize=(11, 4.3))
ax.plot(tgl, y, color=GREY, lw=1, label="Aktual")
ax.plot(tgl, pred["M1 Hari ke"], color=BLUE, lw=1.8, label="Prediksi M1 (hari ke)")
for sg, (i, j), warna in zip(SEG, SEG.values(), ["#EEF3F8", "#F8F1E8", "#EAF3EC"]):
    ax.axvspan(tgl[i], tgl[j - 1], color=warna, zorder=0); ax.text(tgl[i] + (tgl[j - 1] - tgl[i]) / 2, ax.get_ylim()[1] * 0.98, sg, ha="center", va="top", fontsize=9)
ax.set_ylabel("Transaksi per hari"); ax.set_title("Jumlah transaksi harian: aktual dan prediksi model regresi linear"); ax.legend(frameon=False, ncol=2, loc="upper left", bbox_to_anchor=(0, -0.08))
fig.tight_layout(); fig.savefig(os.path.join(args.out, "grafik", "M1_aktual_vs_prediksi_harian.png"), dpi=170); plt.close(fig)

# 2. RMSE & MAE per model
fig, axs = plt.subplots(1, 2, figsize=(11, 4))
nm_pendek = {k: k.split(" ")[0] for k in pred}
for ax, mt in zip(axs, ["RMSE", "MAE"]):
    w = 0.26
    for k, (sg, col) in enumerate(zip(SEG, [BLUE, ORANGE, GREEN])):
        v = [ev[(ev["Model"] == mm_) & (ev["Bagian data"] == sg)][mt].iloc[0] for mm_ in pred]
        bs = ax.bar(np.arange(len(pred)) + (k - 1) * w, v, w, color=col, label=sg)
        for b in bs: ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{b.get_height():.2f}", ha="center", va="bottom", fontsize=7)
    ax.set_xticks(range(len(pred))); ax.set_xticklabels([nm_pendek[k] for k in pred]); ax.set_title(f"{mt} per model dan bagian data")
axs[0].legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(args.out, "grafik", "M2_evaluasi_model.png"), dpi=170); plt.close(fig)

# 3. tren harian tiap Event: aktual harian, rata-rata 7 hari, dan garis regresi
evs = EVS; fig, axs = plt.subplots(2, 3, figsize=(12.5, 6.6))
for ax, e in zip(axs.ravel(), evs):
    yy = SERI[e]; r = tren[tren["Event"] == e].iloc[0]
    ax.plot(tgl, yy, color=GREY, lw=0.8, label="harian")
    ax.plot(tgl, pd.Series(yy).rolling(7, min_periods=1).mean().values, color=BLUE, lw=1.6, label="rata-rata 7 hari")
    ax.plot(tgl, r["Intercept"] + r["Kemiringan (transaksi/hari)"] * x, "--", color=ORANGE, lw=1.4, label="garis regresi")
    ax.set_title(f"{e}\nkemiringan {r['Kemiringan (transaksi/hari)']:+.4f}/hari, R2={r['R2']:.2f}, p Holm={r['p-value Holm']:.3f}", fontsize=9)
    ax.xaxis.set_major_locator(mdates.MonthLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m")); ax.tick_params(axis="x", labelsize=8); ax.set_ylim(bottom=0)
for ax in axs.ravel()[len(evs):]: ax.set_visible(False)
axs.ravel()[0].legend(frameon=False, fontsize=7)
fig.suptitle("Tren harian tiap Event dan garis regresi (untuk membaca arah tren)", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(args.out, "grafik", "M3_tren_per_event.png"), dpi=170); plt.close(fig)

# 4. grafik per TANGGAL: pembagian data, aktual vs prediksi
import matplotlib.dates as mdates
from matplotlib.patches import Patch
WARNA_SEG = {"Training": "#E6EEF5", "Validasi": "#F8EBD9", "Testing": "#E3F0E6"}
nilai_besok = float(pr_hari.loc[pr_hari["Model"] == terbaik, "Prediksi (model seluruh data)"].iloc[0])
rmse_val = float(ev[(ev["Model"] == terbaik) & (ev["Bagian data"] == "Validasi")]["RMSE"].iloc[0])
rmse_te = float(ev[(ev["Model"] == terbaik) & (ev["Bagian data"] == "Testing")]["RMSE"].iloc[0])
one = pd.Timedelta(days=1)
persen = {sg: 100 * (j - i) / n for sg, (i, j) in SEG.items()}


def tata_tanggal(ax, hari_antar=14):
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=hari_antar)); ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    ax.tick_params(axis="x", labelsize=8)


def blok_segmen(ax, label=True):
    for sg, (i, j) in SEG.items():
        ax.axvspan(tgl[i] - one / 2, tgl[j - 1] + one / 2, color=WARNA_SEG[sg], zorder=0)
        if i > 0: ax.axvline(tgl[i] - one / 2, color="black", ls="--", lw=0.9)
        if label:
            ax.text(tgl[i] + (tgl[j - 1] - tgl[i]) / 2, 1.02, f"{sg}\n{j - i} hari ({persen[sg]:.0f}%)", transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=8.5)


# aktual vs prediksi per tanggal (atas: seluruh periode, bawah: bagian testing)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(11.5, 7.4), gridspec_kw={"height_ratios": [1.1, 1]})
blok_segmen(a1)
a1.plot(tgl, y, "-", color="#9AA3AD", lw=1, label="Aktual")
a1.plot(tgl, pred[terbaik], "-", color=BLUE, lw=1.8, label=f"Prediksi {terbaik.split(' ')[0]}")
a1.errorbar([besok], [nilai_besok], yerr=[[min(1.96 * rmse_val, nilai_besok)], [1.96 * rmse_val]], fmt="*", ms=14, color=ORANGE, capsize=4, label=f"Prediksi {besok:%d/%m}")
a1.set_xlim(tgl[0] - one, besok + 3 * one); a1.set_ylim(0, max(y.max(), nilai_besok + 1.96 * rmse_val) * 1.1); tata_tanggal(a1)
a1.set_ylabel("Transaksi per hari"); a1.legend(frameon=False, fontsize=8, ncol=3, loc="upper left", bbox_to_anchor=(0, -0.12))
ti, tj = SEG["Testing"]
a2.axvspan(tgl[ti] - one / 2, tgl[tj - 1] + one / 2, color=WARNA_SEG["Testing"], zorder=0)
a2.plot(tgl[ti:tj], y[ti:tj], "o-", color="#4A5560", lw=1.1, ms=3.5, label="Aktual (testing)")
a2.plot(tgl[ti:tj], pred[terbaik][ti:tj], "s-", color=BLUE, lw=1.4, ms=3.5, label=f"Prediksi {terbaik.split(' ')[0]} (testing)")
a2.errorbar([besok], [nilai_besok], yerr=[[min(1.96 * rmse_val, nilai_besok)], [1.96 * rmse_val]], fmt="*", ms=14, color=ORANGE, capsize=4, label="Prediksi hari berikutnya (± 1,96 × RMSE validasi)")
a2.set_xlim(tgl[ti] - one, besok + 2 * one); a2.set_ylim(0, max(y[ti:tj].max(), nilai_besok + 1.96 * rmse_val) * 1.1); tata_tanggal(a2, 3)
a2.set_ylabel("Transaksi per hari"); a2.set_title(f"Bagian testing {tgl[ti]:%d/%m/%Y}–{tgl[tj - 1]:%d/%m/%Y}: RMSE {rmse_te:.2f}", fontsize=10)
a2.legend(frameon=False, fontsize=8, ncol=1, loc="upper left")
fig.suptitle(f"Aktual vs prediksi jumlah transaksi per tanggal — {terbaik}", fontsize=11, y=0.995)
fig.tight_layout(); fig.savefig(os.path.join(args.out, "grafik", "M4_aktual_vs_prediksi_per_tanggal.png"), dpi=170); plt.close(fig)

# ============================================================ tulis Excel
tot_te = ev_s[(ev_s["Seri"] == "Semua Event") & (ev_s["Bagian data"] == "Testing")].iloc[0]
cat = pd.DataFrame({"Keterangan": ["Jumlah hari data", "Pembagian data (hari)", "Model regresi", "Prediksi untuk tanggal", "Catatan", "Keterbatasan (apa adanya)"],
                    "Isi": [n, f"Training {a_} | Validasi {b_ - a_} | Testing {n - b_}", terbaik, f"{besok:%d/%m/%Y} ({HARI[besok.dayofweek]})",
                            "Regresi linear dihitung langsung (OLS), tidak ada epoch. Prediksi resmi = model dilatih ulang pada seluruh data; model training saja hanya sebagai pembanding.",
                            f"Model harian lemah: R2 testing total {tot_te['R2']:.2f} (<0 berarti tidak lebih baik dari rata-rata), akurasi 1-WAPE testing {tot_te['Akurasi_1_WAPE'] * 100:.0f}%. Hasil dibaca sebagai arah awal (data 6 bulan). Perayaan campuran 17 Agustusan (hanya Agustus) dan kegiatan organisasi non-mahasiswa, sehingga model linearnya paling buruk (R2 walk-forward sangat negatif); prediksi Perayaan tidak andal. p-value tren harian cenderung optimistis, tafsirkan bersama besar kemiringan dan R2."]})
with pd.ExcelWriter(os.path.join(args.out, "HASIL_MODEL.xlsx"), engine="openpyxl") as xw:
    cat.to_excel(xw, sheet_name="RINGKASAN", index=False)
    ev.to_excel(xw, sheet_name="EVALUASI MODEL", index=False)
    pr_hari.to_excel(xw, sheet_name="PREDIKSI HARIAN", index=False)
    tren.to_excel(xw, sheet_name="TREN PER EVENT", index=False)
    pr_s.to_excel(xw, sheet_name="PREDIKSI 1 HARI PER EVENT", index=False)
    ev_s.to_excel(xw, sheet_name="EVALUASI PER EVENT", index=False)
    wf_s.to_excel(xw, sheet_name="WALK-FORWARD TESTING", index=False)
    harian.to_excel(xw, sheet_name="AKTUAL VS PREDIKSI", index=False)
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
wb = load_workbook(os.path.join(args.out, "HASIL_MODEL.xlsx"))
for ws in wb:
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3864"); c.alignment = Alignment(horizontal="center", wrap_text=True)
    ws.freeze_panes = "A2"
    for col in ws.columns:
        w = max(len(str(c.value)) if c.value is not None else 0 for c in col[:60])
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(w + 2, 11), 48)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            if isinstance(c.value, float): c.number_format = "0.000"
wb.save(os.path.join(args.out, "HASIL_MODEL.xlsx"))
print("\nselesai:", os.path.join(args.out, "HASIL_MODEL.xlsx"))
