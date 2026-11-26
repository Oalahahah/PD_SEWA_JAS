# -*- coding: utf-8 -*-
"""Bangun DASBOR_SEWA_JAS_TANJUNGPINANG.xlsx (rumus hidup) dari DATA_BERSIH.xlsx"""
import sys
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.chart import LineChart, BarChart, Reference, Series
from openpyxl.chart.series import SeriesLabel
from openpyxl.chart.marker import DataPoint
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.formatting.rule import FormulaRule

SRC = sys.argv[1]
OUT = sys.argv[2]

# ------------------------------------------------------------------ gaya
FONT, FTITLE = "Trebuchet MS", "Comic Sans MS"
COCOA, CREAM, WHITE = "5B3A29", "FFF4E6", "FFFFFF"
PINK, PINK_L = "F26B8A", "FFDDE5"
EV = ["Pendidikan", "Profesional", "Perayaan", "Keluarga", "Kreatif"]
EV_DEEP = {"Pendidikan": "F26B8A", "Profesional": "2FA4A9", "Perayaan": "F0A030", "Keluarga": "4CBF8B", "Kreatif": "9B7FD6"}
EV_LIGHT = {"Pendidikan": "FFDDE5", "Profesional": "D6F1F2", "Perayaan": "FFE9C2", "Keluarga": "D8F3E4", "Kreatif": "E6DDF8"}
EV_ICON = {"Pendidikan": "🎓", "Profesional": "💼", "Perayaan": "🎉", "Keluarga": "💐", "Kreatif": "📸"}
SERI = ["Semua Event"] + EV                       # urutan seri di semua sheet
DCOL = dict(zip(SERI, ["D", "E", "F", "G", "H", "I"]))     # kolom jumlah harian di DATA HARIAN
PCOL = dict(zip(SERI, ["L", "M", "N", "O", "P", "Q"]))     # prediksi model training
WCOL = dict(zip(SERI, ["R", "S", "T", "U", "V", "W"]))     # prediksi bertahap (walk-forward)
HCOL = dict(zip(SERI, ["C", "D", "E", "F", "G", "H"]))     # kolom seri di HASIL
MCOL = dict(zip(SERI, ["X", "Y", "Z", "AA", "AB", "AC"]))  # rata-rata bergerak 7 hari (untuk grafik garis)


def F(sz=10, b=False, c=COCOA, name=FONT, i=False):
    return Font(name=name, size=sz, bold=b, color=c, italic=i)


def fill(h):
    return PatternFill("solid", fgColor=h)


def side(style="medium", c=COCOA):
    return Side(style=style, color=c)


def boxed(ws, rng, bg=None, style="medium", c=COCOA, merge=True):
    """(gabungkan sel lalu) beri bingkai 'stiker' di sekelilingnya"""
    a_, _, b_ = rng.partition(":")
    if merge and b_ and a_ != b_:
        ws.merge_cells(rng)
    cells = ws[rng]
    if not isinstance(cells, tuple):
        cells = ((cells,),)
    nr, nc = len(cells), len(cells[0])
    for i, row in enumerate(cells):
        for j, ce in enumerate(row):
            ce.border = Border(left=side(style, c) if j == 0 else None, right=side(style, c) if j == nc - 1 else None,
                               top=side(style, c) if i == 0 else None, bottom=side(style, c) if i == nr - 1 else None)
            if bg: ce.fill = fill(bg)


def put(ws, addr, value, font=None, al="center", fmt=None, wrap=False, va="center"):
    ce = ws[addr]
    ce.value = value
    ce.font = font or F()
    ce.alignment = Alignment(horizontal=al, vertical=va, wrap_text=wrap)
    if fmt: ce.number_format = fmt
    return ce


def judul_sheet(ws, text, ncol):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncol)
    put(ws, "A1", text, F(16, True, name=FTITLE), "left")
    ws.row_dimensions[1].height = 30


def kepala(ws, row, c1, texts, bg=PINK_L):
    for k, tx in enumerate(texts):
        put(ws, f"{L(c1 + k)}{row}", tx, F(10, True), "center", wrap=True).fill = fill(bg)
        ws[f"{L(c1 + k)}{row}"].border = Border(bottom=side("medium"))


# ------------------------------------------------------------------ data
db = pd.read_excel(SRC, sheet_name="DATA BERSIH")
N_TRX = len(db)
last_trx = N_TRX + 1
tgl_min, tgl_max = db["Tanggal Sewa"].min(), db["Tanggal Sewa"].max()
N_HARI = (tgl_max - tgl_min).days + 1
LAST = N_HARI + 1                                   # baris terakhir di DATA HARIAN
print("transaksi", N_TRX, "| hari", N_HARI)

wb = Workbook()
ws_d = wb.active; ws_d.title = "DASBOR"
ws_h = wb.create_sheet("HASIL")
ws_hr = wb.create_sheet("DATA HARIAN")
ws_t = wb.create_sheet("TREN HARIAN")
ws_b = wb.create_sheet("DATA BERSIH")
ws_k = wb.create_sheet("KAMUS & CATATAN")
for ws, col in zip(wb, ["FF8FA3", "FFB997", "FFE29A", "A7E3C8", "A9D6F5", "CDB4F6"]):
    ws.sheet_properties.tabColor = col
    ws.sheet_view.showGridLines = False

# ================================================================== DATA BERSIH
kepala(ws_b, 1, 1, ["Tanggal Sewa", "Kategori Event", "Jumlah Jenis", "Total Biaya (Ribu Rp)"])
for i, r in enumerate(db.itertuples(index=False), start=2):
    ws_b.cell(i, 1, r[0].to_pydatetime()).number_format = "dd/mm/yyyy"
    ws_b.cell(i, 2, r[1]); ws_b.cell(i, 3, int(r[2])); ws_b.cell(i, 4, int(r[3])).number_format = "#,##0"
    for j in range(1, 5):
        ws_b.cell(i, j).font = F(10); ws_b.cell(i, j).alignment = Alignment(horizontal="center")
for c, w in zip("ABCD", [16, 18, 14, 20]): ws_b.column_dimensions[c].width = w
ws_b.freeze_panes = "A2"
BT = f"'DATA BERSIH'!$A$2:$A${last_trx}"     # tanggal
BE = f"'DATA BERSIH'!$B$2:$B${last_trx}"     # event

# ================================================================== DATA HARIAN
heads = (["Hari ke", "Tanggal", "Jenis Hari"] + SERI + ["Hari", "Bagian Data"]
         + [f"Model: {s}" for s in SERI] + [f"Bertahap: {s}" for s in SERI] + [f"Rata2 7 hari: {s}" for s in SERI])
kepala(ws_hr, 1, 1, heads)
ws_hr.row_dimensions[1].height = 32
for s in EV:                                                # judul kolom Event = kriteria COUNTIFS
    ws_hr[f"{DCOL[s]}1"].value = s
ws_hr["D1"].value = "Semua Event"
HARI = '"Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"'
for r in range(2, LAST + 1):
    ws_hr[f"A{r}"] = 1 if r == 2 else f"=A{r - 1}+1"
    ws_hr[f"B{r}"] = f"=MIN({BT})" if r == 2 else f"=B{r - 1}+1"
    ws_hr[f"B{r}"].number_format = "dd/mm/yyyy"
    ws_hr[f"C{r}"] = f'=IF(WEEKDAY(B{r},2)>=6,"Akhir pekan","Hari kerja")'
    ws_hr[f"D{r}"] = f"=COUNTIF({BT},B{r})"
    for s in EV:
        c = DCOL[s]
        ws_hr[f"{c}{r}"] = f"=COUNTIFS({BT},$B{r},{BE},{c}$1)"
    ws_hr[f"J{r}"] = f"=CHOOSE(WEEKDAY(B{r},2),{HARI})"
    ws_hr[f"K{r}"] = f'=IF(A{r}<=HASIL!$C$7,"Training",IF(A{r}<=HASIL!$C$8,"Validasi","Testing"))'
    for s in SERI:
        hc = HCOL[s]
        ws_hr[f"{PCOL[s]}{r}"] = f"=HASIL!{hc}$16+HASIL!{hc}$15*$A{r}"
        ws_hr[f"{PCOL[s]}{r}"].number_format = "0.00"
        if r >= 4:     # hari ke-r-1 diprediksi dari hari ke-1 .. ke-(r-2)  (satu hari ke depan, bertahap)
            d = DCOL[s]
            ws_hr[f"{WCOL[s]}{r}"] = (f"=INTERCEPT({d}$2:{d}{r - 1},$A$2:$A{r - 1})"
                                      f"+SLOPE({d}$2:{d}{r - 1},$A$2:$A{r - 1})*$A{r}")
            ws_hr[f"{WCOL[s]}{r}"].number_format = "0.00"
    if r >= 8:     # rata-rata bergerak 7 hari terakhir (hanya untuk melihat pola pada grafik garis)
        for s in SERI:
            d = DCOL[s]
            ws_hr[f"{MCOL[s]}{r}"] = f"=AVERAGE({d}{r - 6}:{d}{r})"
            ws_hr[f"{MCOL[s]}{r}"].number_format = "0.00"
    for j in range(1, 30):
        ws_hr.cell(r, j).font = F(10); ws_hr.cell(r, j).alignment = Alignment(horizontal="center")
for j in range(1, 30):
    ws_hr.column_dimensions[L(j)].width = 12 if j not in (2, 3) else 13
ws_hr.freeze_panes = "D2"

# ================================================================== HASIL
H = ws_h
judul_sheet(H, "🧮 HASIL MODEL REGRESI LINEAR · Jumlah = Intercept + Slope × Hari ke", 8)
rows_set = [(3, "Jumlah hari data", f"=COUNT('DATA HARIAN'!A2:A{LAST})", "hari (1 April - 30 September 2026)"),
            (4, "Proporsi training", 0.6, "input (boleh diubah)"), (5, "Proporsi validasi", 0.2, "input (boleh diubah)"),
            (6, "Proporsi testing", "=1-C4-C5", ""),
            (7, "Hari terakhir training", "=ROUND(C3*C4,0)", "hari ke-1 sampai ini = training"),
            (8, "Hari terakhir validasi", "=ROUND(C3*(C4+C5),0)", "training + validasi"),
            (9, "Hari terakhir testing", "=C3", "sisanya = testing (berurutan menurut waktu)")]
for r, a, v, d in rows_set:
    put(H, f"A{r}", a, F(10, True), "left"); put(H, f"C{r}", v, F(10, True), "center")
    put(H, f"D{r}", d, F(9, i=True), "left")
for r in (4, 5, 6):
    H[f"C{r}"].number_format = "0%"
for r in (4, 5):                                   # sel input: huruf biru + latar kuning muda
    H[f"C{r}"].font = F(10, True, c="0000FF"); H[f"C{r}"].fill = fill("FFF3A8")

kepala(H, 11, 1, ["Ukuran", ""] + SERI)
for s in SERI:
    cc = H[f"{HCOL[s]}11"]
    if s in EV: cc.fill = fill(EV_LIGHT[s])
H.merge_cells("A11:B11")


def seg(col, a, b):
    return f"INDEX('DATA HARIAN'!${col}:${col},{a}+1):INDEX('DATA HARIAN'!${col}:${col},{b}+1)"


SEGM = {"train": ("1", "$C$7"), "val": ("$C$7+1", "$C$8"), "test": ("$C$8+1", "$C$9")}
ROWS = {}


def baris(r, label, fn, fmt="0.000", bold=False):
    ROWS[label] = r
    put(H, f"A{r}", label, F(10, bold), "left")
    for s in SERI:
        put(H, f"{HCOL[s]}{r}", fn(s), F(10, bold), "center", fmt)


def seksi(r, text):
    H.merge_cells(f"A{r}:H{r}")
    put(H, f"A{r}", text, F(10, True), "left").fill = fill("FFF1C2")


baris(12, "Total transaksi", lambda s: f"=SUM('DATA HARIAN'!{DCOL[s]}2:{DCOL[s]}{LAST})", "#,##0")
baris(13, "Persen dari total", lambda s: f"={HCOL[s]}12/$C$12", "0.0%")
seksi(14, "Model dilatih pada data training")
baris(15, "Slope (training)", lambda s: f"=SLOPE({seg(DCOL[s], *SEGM['train'])},{seg('A', *SEGM['train'])})", "0.0000")
baris(16, "Intercept (training)", lambda s: f"=INTERCEPT({seg(DCOL[s], *SEGM['train'])},{seg('A', *SEGM['train'])})", "0.0000")
seksi(17, "Evaluasi model training (satu kali dilatih)")


def err(s, k, kolom_pred=None):
    a, b = SEGM[k]
    y = seg(DCOL[s], a, b)
    if kolom_pred:
        return f"{y}-{seg(kolom_pred, a, b)}"
    return f"{y}-({HCOL[s]}$16+{HCOL[s]}$15*{seg('A', a, b)})"


def jml(k):
    a, b = SEGM[k]
    return f"({b}-({a})+1)"


for r, (lab, k) in zip((18, 19, 20), [("RMSE training", "train"), ("RMSE validasi", "val"), ("RMSE testing", "test")]):
    baris(r, lab, lambda s, k=k: f"=SQRT(SUMPRODUCT(({err(s, k)})^2)/{jml(k)})")
for r, (lab, k) in zip((21, 22, 23), [("MAE training", "train"), ("MAE validasi", "val"), ("MAE testing", "test")]):
    baris(r, lab, lambda s, k=k: f"=SUMPRODUCT(ABS({err(s, k)}))/{jml(k)}")
baris(24, "R² testing", lambda s: f'=IFERROR(1-SUMPRODUCT(({err(s, "test")})^2)/DEVSQ({seg(DCOL[s], *SEGM["test"])}),"n/a")')
baris(25, "Akurasi testing (1 - WAPE)", lambda s: f'=IFERROR(1-SUMPRODUCT(ABS({err(s, "test")}))/SUM({seg(DCOL[s], *SEGM["test"])}),"n/a")', "0.0%")
seksi(26, "Evaluasi bertahap (walk-forward): tiap hari testing diprediksi dari semua hari sebelumnya, satu hari ke depan")
baris(27, "RMSE testing (bertahap)", lambda s: f"=SQRT(SUMPRODUCT(({err(s, 'test', WCOL[s])})^2)/{jml('test')})")
baris(28, "MAE testing (bertahap)", lambda s: f"=SUMPRODUCT(ABS({err(s, 'test', WCOL[s])}))/{jml('test')}")
baris(29, "R² testing (bertahap)", lambda s: f'=IFERROR(1-SUMPRODUCT(({err(s, "test", WCOL[s])})^2)/DEVSQ({seg(DCOL[s], *SEGM["test"])}),"n/a")')
baris(30, "Akurasi testing bertahap (1 - WAPE)", lambda s: f'=IFERROR(1-SUMPRODUCT(ABS({err(s, "test", WCOL[s])}))/SUM({seg(DCOL[s], *SEGM["test"])}),"n/a")', "0.0%")
seksi(31, "Model dilatih ulang pada seluruh data (untuk prediksi akhir)")
baris(32, "Slope (semua data)", lambda s: f"=SLOPE('DATA HARIAN'!{DCOL[s]}2:{DCOL[s]}{LAST},'DATA HARIAN'!A2:A{LAST})", "0.0000")
baris(33, "Intercept (semua data)", lambda s: f"=INTERCEPT('DATA HARIAN'!{DCOL[s]}2:{DCOL[s]}{LAST},'DATA HARIAN'!A2:A{LAST})", "0.0000")
seksi(34, "Prediksi satu hari ke depan")
put(H, "A35", "Hari ke", F(10, True), "left"); put(H, "C35", "=C3+1", F(10, True))
put(H, "A36", "Tanggal prediksi", F(10, True), "left")
put(H, "C36", f"=MAX('DATA HARIAN'!B2:B{LAST})+1", F(10, True), fmt="dd/mm/yyyy")
put(H, "D36", f"=CHOOSE(WEEKDAY(C36,2),{HARI})", F(10, True))
baris(37, "Prediksi: model training saja (pembanding)", lambda s: f"={HCOL[s]}15*$C$35+{HCOL[s]}16", "0.00")
baris(38, "Prediksi: model seluruh data", lambda s: f"={HCOL[s]}32*$C$35+{HCOL[s]}33", "0.00")
baris(39, "PREDIKSI RESMI (dibulatkan, tidak negatif)", lambda s: f"=MAX(0,ROUND({HCOL[s]}38,0))", "0", True)
for s in SERI:
    H[f"{HCOL[s]}39"].fill = fill(EV_LIGHT.get(s, "FFE0E7"))
put(H, "A40", "Cek: jumlah 5 Event (belum dibulatkan) = total?", F(10, i=True), "left")
put(H, "C40", "=SUM(D38:H38)", F(10), fmt="0.000"); put(H, "D40", "=C38", F(10), fmt="0.000")
put(H, "E40", '=IF(ABS(C40-D40)<0.000001,"sama ✔","beda ✖")', F(10, True))
seksi(41, "Konteks akhir pekan (dari data harian)")
put(H, "A42", "Rata-rata transaksi per hari: akhir pekan", F(10), "left")
put(H, "C42", f"=(SUMIFS('DATA HARIAN'!D2:D{LAST},'DATA HARIAN'!J2:J{LAST},\"Sabtu\")+SUMIFS('DATA HARIAN'!D2:D{LAST},'DATA HARIAN'!J2:J{LAST},\"Minggu\"))"
                f"/(COUNTIF('DATA HARIAN'!J2:J{LAST},\"Sabtu\")+COUNTIF('DATA HARIAN'!J2:J{LAST},\"Minggu\"))", F(10), fmt="0.00")
put(H, "A43", "Rata-rata transaksi per hari: hari kerja", F(10), "left")
put(H, "C43", f"=(SUM('DATA HARIAN'!D2:D{LAST})-SUMIFS('DATA HARIAN'!D2:D{LAST},'DATA HARIAN'!J2:J{LAST},\"Sabtu\")-SUMIFS('DATA HARIAN'!D2:D{LAST},'DATA HARIAN'!J2:J{LAST},\"Minggu\"))"
                f"/(COUNT('DATA HARIAN'!A2:A{LAST})-COUNTIF('DATA HARIAN'!J2:J{LAST},\"Sabtu\")-COUNTIF('DATA HARIAN'!J2:J{LAST},\"Minggu\"))", F(10), fmt="0.00")
H.merge_cells("A45:H46")
put(H, "A45", "Catatan: regresi linear dihitung langsung (rumus tertutup), jadi tidak ada epoch. Loss = MSE; RMSE = akar MSE. "
              "Akurasi = 1 − WAPE (jumlah |error| dibagi jumlah nilai aktual). Prediksi resmi memakai model yang dilatih ulang pada seluruh data; "
              "model training saja hanya pembanding. Model memakai satu variabel penjelas saja (urutan hari).",
    F(9, i=True), "left", wrap=True, va="top")
H.column_dimensions["A"].width = 44; H.column_dimensions["B"].width = 2
for s in SERI: H.column_dimensions[HCOL[s]].width = 15
H.column_dimensions["D"].width = 15
H.freeze_panes = "C12"

# ================================================================== TREN HARIAN
T = ws_t
judul_sheet(T, "🌈 TREN HARIAN PER EVENT (regresi jumlah transaksi per hari terhadap urutan hari; hanya untuk membaca arah tren)", 12)
kepala(T, 3, 1, ["Event", "Total transaksi", "Persen", "Kemiringan (transaksi/hari)", "Perubahan selama periode (transaksi/hari)", "R²", "p-value", "p-value Holm",
                 "Arah tren", "Catatan", "Peringkat p", "(m−peringkat+1)×p"])
T.row_dimensions[3].height = 48
put(T, "A4", "x = Hari ke (kolom A sheet DATA HARIAN), y = jumlah transaksi per hari", F(9, i=True), "left")
ORD = EV + ["Semua Event"]                            # baris 5-9 = Event (keluarga uji Holm), baris 10 = total
XR = f"'DATA HARIAN'!$A$2:$A${LAST}"
for r, s in zip(range(5, 11), ORD):
    d = DCOL[s]; YR = f"'DATA HARIAN'!${d}$2:${d}${LAST}"
    put(T, f"A{r}", s, F(10, True), "left")
    if s in EV_LIGHT: T[f"A{r}"].fill = fill(EV_LIGHT[s])
    put(T, f"B{r}", f"=SUM({YR})", F(10, True), fmt="#,##0")
    put(T, f"C{r}", f"=B{r}/$B$10", F(10), fmt="0.0%")
    put(T, f"D{r}", f"=SLOPE({YR},{XR})", F(10), fmt="+0.0000;-0.0000")
    put(T, f"E{r}", f"=D{r}*(HASIL!$C$3-1)", F(10), fmt="+0.00;-0.00")
    put(T, f"F{r}", f"=RSQ({YR},{XR})", F(10), fmt="0.000")
    put(T, f"G{r}", f"=IFERROR(TDIST(ABS(D{r}/(STEYX({YR},{XR})/SQRT(DEVSQ({XR})))),HASIL!$C$3-2,2),1)", F(10), fmt="0.0000")
    if s != "Semua Event":
        put(T, f"K{r}", f"=RANK(G{r},$G$5:$G$9,1)", F(10), fmt="0")
        put(T, f"L{r}", f"=(5-K{r}+1)*G{r}", F(10), fmt="0.0000")
        put(T, f"H{r}", f"=MIN(1,SUMPRODUCT(MAX(($K$5:$K$9<=K{r})*$L$5:$L$9)))", F(10), fmt="0.0000")
        pk = f"H{r}"
    else:
        put(T, f"H{r}", "-", F(10))
        pk = f"G{r}"
    arah = (f'=IF({pk}<0.05,IF(D{r}>0,"naik (signifikan)","turun (signifikan)"),'
            f'IF(F{r}<0.001,"datar (tidak ada tren jelas)",IF(D{r}>0,"cenderung naik","cenderung turun")))')
    if s == "Perayaan":
        arah = arah + '&" ⚠ campuran"'
        T[f"J{r}"] = "Campuran 17 Agustusan (hanya muncul di Agustus) dan kegiatan organisasi/komunitas non-mahasiswa: pola tidak seragam, garis lurus kurang cocok, tafsirkan hati-hati."
    put(T, f"I{r}", arah, F(10, True), "left")
    T[f"J{r}"].font = F(9, i=True)
    T[f"J{r}"].alignment = Alignment(wrap_text=True, vertical="center")
T.merge_cells("A12:L14")
put(T, "A12", "Cara baca: kemiringan = tambahan transaksi per hari untuk setiap hari yang berlalu; 'Perubahan selama periode' = kemiringan × (jumlah hari − 1), yaitu perubahan garis tren dari hari pertama ke hari terakhir. "
              "Koreksi Holm dipakai karena 5 Event diuji sekaligus; baris Semua Event tidak ikut keluarga uji Holm (memakai p-value biasa). "
              "Hitungan harian per Event kebanyakan bernilai 0 atau 1 dan ada pola akhir pekan, sehingga p-value cenderung optimistis: tafsirkan bersama besar kemiringan dan R². "
              "Data hanya 6 bulan, jadi 'cenderung' berarti arah awal, belum pola musiman setahun penuh.",
    F(9, i=True), "left", wrap=True, va="top")
T.column_dimensions["A"].width = 16
for c, w in zip("BCDEFGH", [11, 9, 16, 18, 9, 10, 12]): T.column_dimensions[c].width = w
T.column_dimensions["I"].width = 30; T.column_dimensions["J"].width = 48
T.column_dimensions["K"].width = 11; T.column_dimensions["L"].width = 16
for r in range(5, 11): T.row_dimensions[r].height = 34

# ================================================================== KAMUS & CATATAN
K = ws_k
judul_sheet(K, "📖 KAMUS EVENT & CATATAN DATA", 3)
K.column_dimensions["A"].width = 26; K.column_dimensions["B"].width = 100
blok = [
    ("Definisi Event", None),
    ("Pendidikan", "Seminar, sidang, presentasi, wisuda, kegiatan kampus/sekolah, organisasi mahasiswa/pelajar (HMJ, BEM, UKM, OSIS) dll"),
    ("Profesional", "Interview/wawancara kerja, kegiatan profesional, acara formal dll"),
    ("Perayaan", "Acara 17 Agustusan, acara keagamaan, dan acara lainnya (termasuk kegiatan organisasi/komunitas non-mahasiswa)"),
    ("Keluarga", "Acara keluarga seperti pernikahan (termasuk pendamping pernikahan) dll"),
    ("Kreatif", "Pemotretan, yearbook dll"),
    ("Data", None),
    ("Jumlah penyewaan", "Jumlah transaksi unik per hari (bukan jumlah barang)."),
    ("Sumber", "Data nyata transaksi penyewaan 1 April - 30 September 2026 dari admin usaha, dicatat manual lalu didigitalkan. 706 transaksi unik dari 822 baris mentah (116 ID ganda dibuang)."),
    ("Hari tanpa transaksi", "Dihitung 0 (8 hari dari 183 hari)."),
    ("Feature engineering Event", "Event dibentuk dari Tujuan Penyewaan + Jenis Acara. Kegiatan organisasi oleh mahasiswa/pelajar masuk Pendidikan (26 transaksi); "
                                  "kegiatan organisasi non-mahasiswa/pelajar masuk Perayaan sebagai 'acara lainnya' (56 transaksi). 1 transaksi (SWJ0320) tanpa tujuan/jenis acara "
                                  "diisi Event paling dominan pada Kategori Pelanggannya (Mahasiswa: Pendidikan)."),
    ("Privasi", "Data tidak memuat nama, NIK, alamat, nomor HP, atau email pelanggan."),
    ("Model & asumsi", None),
    ("Model", "Regresi linear sederhana: Jumlah transaksi per hari = Intercept + Slope × Hari ke. Satu variabel penjelas (waktu)."),
    ("Tren per Event", "Regresi harian per Event: jumlah transaksi per hari = Intercept + Slope × Hari ke. Kemiringan dibaca sebagai arah tren; tidak ada agregasi bulanan. p-value harian cenderung optimistis (hitungan banyak bernilai 0/1, ada pola akhir pekan), jadi dibaca bersama besar kemiringan dan R²."),
    ("Pembagian data", "Berurutan menurut waktu: training 60%, validasi 20%, testing 20% (sel input di sheet HASIL, C4:C5)."),
    ("Prediksi", "Hanya satu hari ke depan (1 Oktober 2026), untuk total maupun tiap Event. Prediksi resmi = model dilatih ulang pada seluruh data, dibulatkan dan tidak negatif."),
    ("Evaluasi bertahap", "Walk-forward: setiap hari pada bagian testing diprediksi dari seluruh hari sebelumnya (satu hari ke depan)."),
    ("Keterbatasan (apa adanya)", "Model harian masih lemah: R² testing sekitar nol atau negatif, artinya belum lebih baik dari sekadar memakai rata-rata. Data baru 6 bulan, jadi hasil dibaca sebagai arah awal, "
                                  "bukan pola musiman setahun penuh. Akhir pekan jauh lebih ramai tetapi tidak dimasukkan sebagai variabel. Perayaan paling tidak andal karena campuran 17 Agustusan dan kegiatan organisasi non-mahasiswa."),
    ("Pembulatan", "Prediksi per Event dibulatkan satu per satu, jadi jumlahnya bisa berbeda dari total; sebelum dibulatkan jumlahnya sama persis."),
]
r = 3
for a, b in blok:
    if b is None:
        K.merge_cells(f"A{r}:B{r}"); put(K, f"A{r}", a, F(11, True, name=FTITLE), "left").fill = fill("FFF1C2")
    else:
        put(K, f"A{r}", a, F(10, True), "left", va="top")
        if a in EV_LIGHT: K[f"A{r}"].fill = fill(EV_LIGHT[a])
        put(K, f"B{r}", b, F(10), "left", wrap=True, va="top")
        K.row_dimensions[r].height = 15 * (1 + len(b) // 95)
    r += 1

# ================================================================== DASBOR
D = ws_d
D.column_dimensions["A"].width = 2.5; D.column_dimensions["U"].width = 2.5
for c in range(2, 21): D.column_dimensions[L(c)].width = 7.4
for rr in range(1, 78):
    for cc in range(1, 22): D.cell(rr, cc).fill = fill(CREAM)
D.sheet_view.zoomScale = 90

# --- banner
boxed(D, "B2:T3", "FFB3C6", "thick")
put(D, "B2", "🧁 Dasbor Sewa Jas Tanjungpinang 🧁", F(26, True, name=FTITLE))
D.row_dimensions[2].height = 26; D.row_dimensions[3].height = 26
D.merge_cells("B4:T4")
put(D, "B4", "tren & prediksi penyewaan jas · April – September 2026 · data nyata dari admin usaha ✨", F(10, i=True))
D.row_dimensions[4].height = 22

# --- KPI
KPI = [((2, 5), "FFE0E7", "F26B8A"), ((7, 10), "FFE5D4", "E4793A"), ((12, 15), "FFF1C2", "D99A00"), ((17, 20), "D9F5E8", "2E9E6E")]
TB = "'TREN HARIAN'"
kpi_val = [(f"=SUM('DATA HARIAN'!D2:D{LAST})", "#,##0", 24, "Total transaksi", '="1 April – 30 September 2026"'),
           (f"=AVERAGE('DATA HARIAN'!D2:D{LAST})", "0.0", 24, "Rata-rata per hari", '="transaksi per hari"'),
           (f"=INDEX({TB}!A5:A9,MATCH(MAX({TB}!B5:B9),{TB}!B5:B9,0))", "@", 18, "Event terlaris",
            f'=TEXT(MAX({TB}!B5:B9)/{TB}!B10,"0%")&" dari semua transaksi"'),
           ("=HASIL!C39", "0", 24, "Prediksi 1 Oktober", '="transaksi · "&TEXT(HASIL!C38,"0.00")&" sebelum dibulatkan"')]
for (c1, c2), bg, deep in KPI: pass
for ((c1, c2), bg, deep), (val, fmt, sz, lab, cap) in zip(KPI, kpi_val):
    a, b = L(c1), L(c2)
    boxed(D, f"{a}6:{b}9", bg, merge=False)
    D.merge_cells(f"{a}6:{b}6"); D.merge_cells(f"{a}7:{b}8"); D.merge_cells(f"{a}9:{b}9")
    put(D, f"{a}6", lab, F(10, True)); put(D, f"{a}7", val, F(sz, True, c=deep, name=FTITLE), fmt=fmt)
    put(D, f"{a}9", cap, F(8, i=True), wrap=True)
D.row_dimensions[6].height = 20; D.row_dimensions[7].height = 20; D.row_dimensions[8].height = 20; D.row_dimensions[9].height = 26

# --- prediksi per Event
D.merge_cells("B11:T11")
put(D, "B11", '="🔮 Prediksi 1 hari ke depan · "&HASIL!D36&", "&TEXT(HASIL!C36,"dd/mm/yyyy")&" (jumlah transaksi)"', F(14, True, name=FTITLE), "left")
D.row_dimensions[11].height = 26
CARD5 = [(2, 4), (6, 8), (10, 12), (14, 16), (18, 20)]
for (c1, c2), s in zip(CARD5, EV):
    a, b = L(c1), L(c2); hc = HCOL[s]
    boxed(D, f"{a}12:{b}15", EV_LIGHT[s], merge=False)
    D.merge_cells(f"{a}12:{b}12"); D.merge_cells(f"{a}13:{b}14"); D.merge_cells(f"{a}15:{b}15")
    put(D, f"{a}12", f"{EV_ICON[s]} {s}", F(10, True))
    put(D, f"{a}13", f"=HASIL!{hc}39", F(22, True, c=EV_DEEP[s], name=FTITLE), fmt="0")
    cap = f'=TEXT(HASIL!{hc}38,"0.00")&" sebelum dibulatkan"'
    if s == "Perayaan": cap += '&" · musiman ⚠"'
    put(D, f"{a}15", cap, F(8, i=True), wrap=True)
D.row_dimensions[12].height = 20; D.row_dimensions[13].height = 20; D.row_dimensions[14].height = 20; D.row_dimensions[15].height = 26
D.merge_cells("B16:T16")
put(D, "B16", "Angka per Event dibulatkan satu per satu, jadi jumlahnya bisa beda dari total (sebelum dibulatkan jumlahnya sama persis).", F(8, i=True), "left")

# --- grafik harian
D.merge_cells("B18:T18")
put(D, "B18", "📈 Transaksi per hari tiap Event (rata-rata 7 hari)", F(14, True, name=FTITLE), "left")
D.row_dimensions[18].height = 26


def gaya_chart(ch):
    ch.roundedCorners = False
    ch.graphical_properties = GraphicalProperties(solidFill=WHITE)
    ch.graphical_properties.line.solidFill = COCOA
    ch.graphical_properties.line.width = 22000


lc = LineChart(); lc.title = "Transaksi per hari menurut Event (rata-rata 7 hari)"
lc.height, lc.width = 8.6, 14.6
for ev in EV:
    lc.add_data(Reference(ws_hr, min_col=ws_hr[f"{MCOL[ev]}1"].column, min_row=8, max_row=LAST), titles_from_data=False)
    lc.series[-1].tx = SeriesLabel(v=ev)
lc.set_categories(Reference(ws_hr, min_col=2, min_row=8, max_row=LAST))
lc.x_axis.number_format = "dd/mm"; lc.x_axis.tickLblSkip = 21; lc.x_axis.tickMarkSkip = 21
for s_, ev in zip(lc.series, EV):
    s_.graphicalProperties.line.solidFill = EV_DEEP[ev]; s_.graphicalProperties.line.width = 24000
    s_.marker.symbol = "none"
    s_.smooth = False
lc.legend.position = "b"; lc.legend.overlay = False; lc.title.overlay = False
lc.x_axis.delete = False; lc.y_axis.delete = False
lc.y_axis.title = "jumlah transaksi"; lc.y_axis.title.overlay = False
lc.y_axis.majorGridlines.spPr = GraphicalProperties(); lc.y_axis.majorGridlines.spPr.line.solidFill = "F3DCCB"
gaya_chart(lc); D.add_chart(lc, "B19")

bc = BarChart(); bc.type = "bar"; bc.title = "Total transaksi per Event"
bc.height, bc.width = 8.6, 13.0
bc.add_data(Reference(T, min_col=2, min_row=5, max_row=9), titles_from_data=False)
bc.set_categories(Reference(T, min_col=1, min_row=5, max_row=9))
bs = bc.series[0]; bs.tx = SeriesLabel(v="Total transaksi")
for i, ev in enumerate(EV):
    pt = DataPoint(idx=i); pt.graphicalProperties = GraphicalProperties(solidFill=EV_DEEP[ev]); bs.dPt.append(pt)
bc.gapWidth = 45; bc.legend = None; bc.title.overlay = False
bc.x_axis.delete = False; bc.y_axis.delete = False; bc.x_axis.scaling.orientation = "maxMin"
bc.y_axis.majorGridlines.spPr = GraphicalProperties(); bc.y_axis.majorGridlines.spPr.line.solidFill = "F3DCCB"
from openpyxl.chart.label import DataLabelList
bs.dLbls = DataLabelList(); bs.dLbls.showVal = True; bs.dLbls.showSerName = False; bs.dLbls.showCatName = False; bs.dLbls.showLegendKey = False
gaya_chart(bc); D.add_chart(bc, "L19")

# --- tabel arah tren
D.merge_cells("B36:T36")
put(D, "B36", "🧭 Arah tren tiap Event (kemiringan harian)", F(14, True, name=FTITLE), "left")
D.row_dimensions[36].height = 26
cols = [("B", "D", "Event"), ("E", "F", "Transaksi"), ("G", "I", "Kemiringan/hari"), ("J", "L", "p-value Holm"), ("M", "T", "Arah tren")]
for a, b, tx in cols:
    boxed(D, f"{a}37:{b}37", "FFC2D1", "thin")
    put(D, f"{a}37", tx, F(10, True))
for r, s in zip(range(38, 44), ORD):
    tr = 5 + ORD.index(s)
    bg = EV_LIGHT.get(s, "FFF8EE")
    for a, b, _ in cols:
        boxed(D, f"{a}{r}", bg, "thin") if a == b else boxed(D, f"{a}{r}:{b}{r}", bg, "thin")
    put(D, f"B{r}", (EV_ICON.get(s, "🌟") + " " + s), F(10, True), "left")
    put(D, f"E{r}", f"={TB}!B{tr}", F(10), fmt="#,##0")
    put(D, f"G{r}", f"={TB}!D{tr}", F(10), fmt="+0.0000;-0.0000")
    put(D, f"J{r}", f"={TB}!H{tr}", F(10), fmt="0.0000")
    put(D, f"M{r}", f"={TB}!I{tr}", F(10, True), "left")
    D.row_dimensions[r].height = 20
D.merge_cells("B44:T44")
put(D, "B44", "Kemiringan = tambahan transaksi per hari. p-value harian cenderung optimistis, jadi baca bersama besar kemiringan (kecil) dan R² (rendah).", F(8, i=True), "left")
green, peach, lemon = fill("BDEBD3"), fill("FFD9C7"), fill("FFF1B0")
D.conditional_formatting.add("M38:T43", FormulaRule(formula=['ISNUMBER(SEARCH("(signifikan)",$M38))'], fill=fill("8ADBB1")))
D.conditional_formatting.add("M38:T43", FormulaRule(formula=['ISNUMBER(SEARCH("naik",$M38))'], fill=green))
D.conditional_formatting.add("M38:T43", FormulaRule(formula=['ISNUMBER(SEARCH("turun",$M38))'], fill=peach))

# --- seberapa bisa dipercaya
D.merge_cells("B46:T46")
put(D, "B46", "🔍 Seberapa bisa dipercaya?", F(14, True, name=FTITLE), "left")
D.row_dimensions[46].height = 26
dc = LineChart(); dc.title = "Total transaksi harian: aktual vs garis model"
dc.height, dc.width = 8.8, 15.8
dc.add_data(Reference(ws_hr, min_col=4, min_row=1, max_row=LAST), titles_from_data=True)
dc.add_data(Reference(ws_hr, min_col=12, min_row=1, max_row=LAST), titles_from_data=True)
dc.set_categories(Reference(ws_hr, min_col=2, min_row=2, max_row=LAST))
dc.series[0].tx = SeriesLabel(v="Aktual"); dc.series[1].tx = SeriesLabel(v="Garis model (training)")
dc.series[0].graphicalProperties.line.solidFill = "F26B8A"; dc.series[0].graphicalProperties.line.width = 15000
dc.series[1].graphicalProperties.line.solidFill = "3B2A20"; dc.series[1].graphicalProperties.line.width = 28000
for s in dc.series: s.marker.symbol = "none"; s.smooth = False
dc.x_axis.number_format = "dd/mm"; dc.x_axis.tickLblSkip = 21; dc.x_axis.tickMarkSkip = 21
dc.legend.position = "b"; dc.legend.overlay = False; dc.title.overlay = False
dc.x_axis.delete = False; dc.y_axis.delete = False
dc.y_axis.majorGridlines.spPr = GraphicalProperties(); dc.y_axis.majorGridlines.spPr.line.solidFill = "F3DCCB"
gaya_chart(dc); D.add_chart(dc, "B47")

MINI = [(47, "Akurasi testing (bertahap)", "=HASIL!C30", "0%", "1 − WAPE, total semua Event"),
        (51, "R² testing (bertahap)", "=HASIL!C29", "0.00", "di bawah 0 = belum lebih baik dari rata-rata"),
        (55, "RMSE testing (bertahap)", "=HASIL!C27", "0.00", "rata-rata selisih ± transaksi per hari")]
for r0, lab, f_, fmt, cap in MINI:
    boxed(D, f"N{r0}:T{r0 + 2}", "FFF1C2", merge=False)
    D.merge_cells(f"N{r0}:T{r0}"); D.merge_cells(f"N{r0 + 1}:T{r0 + 1}"); D.merge_cells(f"N{r0 + 2}:T{r0 + 2}")
    put(D, f"N{r0}", lab, F(9, True)); put(D, f"N{r0 + 1}", f_, F(18, True, c="D99A00", name=FTITLE), fmt=fmt)
    put(D, f"N{r0 + 2}", cap, F(8, i=True))
    D.row_dimensions[r0 + 1].height = 28
boxed(D, "N59:T63", "FFDDE5")
put(D, "N59", '="Jujur ya: modelnya masih lemah. Data baru 6 bulan, jadi baca sebagai arah awal, bukan ramalan pasti. Akhir pekan jauh lebih ramai (±"&TEXT(HASIL!C42,"0.0")&" vs ±"&TEXT(HASIL!C43,"0.0")&" transaksi/hari), tapi model hanya memakai urutan hari. Perayaan paling tidak andal karena campuran 17 Agustusan dan kegiatan organisasi non-mahasiswa."',
    F(9), "left", wrap=True, va="top")

# --- kamus event
D.merge_cells("B65:T65")
put(D, "B65", "📖 Kamus Event", F(14, True, name=FTITLE), "left")
D.row_dimensions[65].height = 26
DESK = {"Pendidikan": "Seminar, sidang, presentasi, wisuda, kegiatan kampus/sekolah, organisasi mahasiswa dll",
        "Profesional": "Interview kerja, kegiatan profesional, acara formal dll",
        "Perayaan": "Acara 17 Agustusan, acara keagamaan, dan acara lainnya",
        "Keluarga": "Acara keluarga seperti pendamping pernikahan dll",
        "Kreatif": "Pemotretan, yearbook dll"}
for (c1, c2), s in zip(CARD5, EV):
    a, b = L(c1), L(c2)
    boxed(D, f"{a}66:{b}66", EV_DEEP[s], "thin"); put(D, f"{a}66", f"{EV_ICON[s]} {s}", F(10, True, c=WHITE))
    boxed(D, f"{a}67:{b}70", EV_LIGHT[s], "thin"); put(D, f"{a}67", DESK[s], F(8), "center", wrap=True, va="top")
D.merge_cells("B72:T72")
put(D, "B72", "© Project Data Mining Course 2026 · Universitas Maritim Raja Ali Haji · Sewa Jas Tanjungpinang · rincian ada di sheet lain", F(8, i=True))

D.page_setup.orientation = "portrait"; D.page_setup.fitToWidth = 1; D.page_setup.fitToHeight = 1
D.sheet_properties.pageSetUpPr.fitToPage = True
D.print_area = "A1:U73"
wb.save(OUT)
print("tersimpan", OUT)
