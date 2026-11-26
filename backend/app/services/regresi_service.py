# -*- coding: utf-8 -*-
"""Service pembaca hasil regresi dari ANALISIS_DATA/REGRESI/regresi_sewajas.xlsx.

Semua angka diambil langsung dari buku kerja hasil regresi agar aplikasi
selalu konsisten dengan laporan dan skrip regresi asli.
"""
import math
from datetime import datetime, date

import pandas as pd

from app.core.config import REGRESI_PATH, GRAFIK_REGRESI, DATA_BERSIH_REVISI_PATH


def _s(value):
    """Nilai ke string bersih."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ""
    return str(value).strip()


def _n(value, digits=4):
    """Nilai ke float Python (bukan numpy) atau None."""
    if value is None:
        return None
    try:
        if isinstance(value, float) and math.isnan(value):
            return None
        f = float(value)
    except (TypeError, ValueError):
        return None
    if digits is None:
        return f
    return round(f, digits)


def _i(value):
    n = _n(value, None)
    return int(n) if n is not None else 0


def _tanggal(value):
    if isinstance(value, (datetime, date, pd.Timestamp)):
        return {
            "iso": value.strftime("%Y-%m-%d"),
            "display": value.strftime("%d/%m/%Y"),
            "short": value.strftime("%d %b %Y"),
        }
    txt = _s(value)
    return {"iso": txt, "display": txt, "short": txt}


class RegresiService:
    def __init__(self):
        self._sheets = {}
        self._event_harian_cache = None
        self._load()

    # ------------------------------------------------------------------
    def _load(self):
        self._sheets = {}
        try:
            book = pd.read_excel(REGRESI_PATH, sheet_name=None)
            self._sheets = {str(k).strip().upper(): v for k, v in book.items()}
        except Exception as exc:  # pragma: no cover - diagnostic only
            print(f"[regresi_service] Gagal membaca {REGRESI_PATH}: {exc}")

    def _sheet(self, name):
        df = self._sheets.get(name.upper())
        return df if df is not None else pd.DataFrame()

    # ------------------------------------------------------------------
    def _perhitungan_prediksi(self):
        """Langkah hitung prediksi resmi, dihitung ulang dari sheet Excel."""
        harian = self.get_harian()
        xs = [r["hari"] for r in harian if r.get("hari")]
        ys = [r["aktual"] for r in harian if r.get("hari")]
        if len(xs) < 2 or len(xs) != len(ys):
            return None
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        if sxx == 0:
            return None
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        slope = sxy / sxx
        intercept = my - slope * mx
        hari_terakhir = max(xs)
        hari = hari_terakhir + 1
        mentah = intercept + slope * hari
        return {
            "hari_terakhir": hari_terakhir,
            "hari": hari,
            "intercept": round(intercept, 6),
            "slope": round(slope, 8),
            "rumus": f"Jumlah transaksi = {intercept:.6f} + {slope:.8f} × Hari ke",
            "substitusi": f"{intercept:.6f} + ({slope:.8f} × {hari}) = {mentah:.6f}",
            "mentah": round(mentah, 6),
            "pembulatan": int(math.floor(mentah + 0.5)),
        }

    def get_ringkasan(self):
        df = self._sheet("RINGKASAN")
        info = {}
        for _, row in df.iterrows():
            key = _s(row.iloc[0])
            if key:
                info[key] = row.iloc[1] if len(row) > 1 else None

        pred = self.get_prediksi()
        total = next((p for p in pred if p.get("seri") == "Semua Event"), {})
        evaluasi = self.get_evaluasi_model()
        testing = next(
            (e for e in evaluasi if e.get("model") == "M1 Hari ke" and e.get("bagian") == "Testing"),
            {},
        )
        tren = self.get_tren()
        semua = next((t for t in tren if t.get("event") == "Semua Event"), {})

        keterbatasan = _s(info.get("Keterbatasan (apa adanya)"))

        return {
            "jumlah_hari": _i(info.get("Jumlah hari data")),
            "pembagian_data": _s(info.get("Pembagian data (hari)")),
            "model": _s(info.get("Model regresi")),
            "tanggal_prediksi": _s(info.get("Prediksi untuk tanggal")),
            "catatan": _s(info.get("Catatan")),
            "keterbatasan": keterbatasan,
            "prediksi_total": total.get("prediksi_resmi"),
            "prediksi_per_event": [
                {"event": p["seri"], "jumlah": p["prediksi_resmi"]}
                for p in pred
                if p.get("seri") != "Semua Event"
            ],
            "rmse_testing": testing.get("rmse"),
            "r2_testing": testing.get("r2"),
            "akurasi_testing": testing.get("akurasi_1_wape"),
            "arah_tren": semua.get("arah_tren"),
            "kemiringan_semua": semua.get("kemiringan"),
            "grafik": GRAFIK_REGRESI,
            "perhitungan": self._perhitungan_prediksi(),
        }

    # ------------------------------------------------------------------
    def get_evaluasi_model(self):
        df = self._sheet("EVALUASI MODEL")
        rows = []
        for _, r in df.iterrows():
            rows.append({
                "model": _s(r.get("Model")),
                "bagian": _s(r.get("Bagian data")),
                "jumlah_hari": _i(r.get("Jumlah hari")),
                "mse": _n(r.get("MSE")),
                "rmse": _n(r.get("RMSE")),
                "mae": _n(r.get("MAE")),
                "r2": _n(r.get("R2")),
                "akurasi_1_wape": _n(r.get("Akurasi_1_WAPE")),
                "mape": _n(r.get("MAPE_hari_tidak_nol")),
            })
        return rows

    # ------------------------------------------------------------------
    def get_prediksi(self):
        df = self._sheet("PREDIKSI 1 HARI PER EVENT")
        rows = []
        for _, r in df.iterrows():
            seri = _s(r.iloc[0])
            if not seri:
                continue
            tanggal = _tanggal(r.iloc[1])
            rows.append({
                "seri": seri,
                "tanggal": tanggal,
                "hari": _s(r.iloc[2]),
                "training": _n(r.iloc[3]),
                "seluruh_data": _n(r.iloc[4]),
                "pembulatan_training": _i(r.iloc[5]),
                "prediksi_resmi": _i(r.iloc[6]),
            })
        return rows

    # ------------------------------------------------------------------
    def get_prediksi_harian_ringkas(self):
        df = self._sheet("PREDIKSI HARIAN")
        rows = []
        for _, r in df.iterrows():
            rows.append({
                "model": _s(r.iloc[0]),
                "tanggal": _tanggal(r.iloc[1]),
                "hari": _s(r.iloc[2]),
                "training": _n(r.iloc[3]),
                "seluruh_data": _n(r.iloc[4]),
                "pembulatan_training": _i(r.iloc[5]),
                "pembulatan_seluruh_data": _i(r.iloc[6]),
            })
        return rows

    # ------------------------------------------------------------------
    def get_tren(self):
        df = self._sheet("TREN PER EVENT")
        rows = []
        for _, r in df.iterrows():
            event = _s(r.get("Event"))
            if not event:
                continue
            rows.append({
                "event": event,
                "total_transaksi": _i(r.get("Total transaksi")),
                "hari_ada_transaksi": _i(r.get("Hari ada transaksi")),
                "kemiringan": _n(r.get("Kemiringan (transaksi/hari)"), 6),
                "intercept": _n(r.get("Intercept"), 4),
                "perubahan_periode": _n(r.get("Perubahan selama periode (transaksi/hari)"), 4),
                "r2": _n(r.get("R2")),
                "p_value": _n(r.get("p-value"), 6),
                "ci95_bawah": _n(r.get("CI95 bawah"), 6),
                "ci95_atas": _n(r.get("CI95 atas"), 6),
                "p_value_holm": _n(r.get("p-value Holm"), 6),
                "arah_tren": _s(r.get("Arah tren")),
                "catatan": _s(r.get("Catatan")),
            })
        return rows

    # ------------------------------------------------------------------
    def get_evaluasi_per_event(self):
        df = self._sheet("EVALUASI PER EVENT")
        rows = []
        for _, r in df.iterrows():
            seri = _s(r.iloc[0])
            if not seri:
                continue
            rows.append({
                "seri": seri,
                "bagian": _s(r.iloc[1]),
                "jumlah_hari": _i(r.iloc[2]),
                "rmse": _n(r.iloc[3]),
                "mae": _n(r.iloc[4]),
                "r2": _n(r.iloc[5]),
                "akurasi_1_wape": _n(r.iloc[6]),
            })
        return rows

    # ------------------------------------------------------------------
    def get_walk_forward(self):
        df = self._sheet("WALK-FORWARD TESTING")
        rows = []
        for _, r in df.iterrows():
            seri = _s(r.iloc[0])
            if not seri:
                continue
            rows.append({
                "seri": seri,
                "jumlah_hari": _i(r.iloc[1]),
                "total_transaksi": _i(r.iloc[2]),
                "rmse": _n(r.iloc[3]),
                "mae": _n(r.iloc[4]),
                "r2": _n(r.iloc[5]),
                "akurasi_1_wape": _n(r.iloc[6]),
            })
        return rows

    # ------------------------------------------------------------------
    def get_harian(self):
        df = self._sheet("AKTUAL VS PREDIKSI")
        rows = []
        for _, r in df.iterrows():
            hari = _i(r.iloc[0])
            if not hari:
                continue
            rows.append({
                "hari": hari,
                "tanggal": _tanggal(r.iloc[1]),
                "nama_hari": _s(r.iloc[2]),
                "bagian": _s(r.iloc[3]),
                "aktual": _i(r.iloc[4]),
                "m1": _n(r.iloc[5], 3),
                "b1": _n(r.iloc[6], 3),
                "b2": _n(r.iloc[7], 3),
            })
        return rows

    # ------------------------------------------------------------------
    def get_barang_populer(self, top=10):
        """Barang paling sering disewa, keseluruhan dan per event."""
        try:
            detail = pd.read_excel(
                DATA_BERSIH_REVISI_PATH, sheet_name="LOG DETAIL TRANSAKSI"
            )
            transaksi = pd.read_excel(
                DATA_BERSIH_REVISI_PATH, sheet_name="LOG TRANSAKSI"
            )
        except Exception as exc:  # pragma: no cover - diagnostic only
            print(f"[regresi_service] Gagal membaca data barang: {exc}")
            return {"semua": [], "per_event": {}, "total_unit": 0, "total_transaksi": 0}

        if not {"ID Transaksi", "Nama Barang", "Jumlah Unit"}.issubset(detail.columns):
            return {"semua": [], "per_event": {}, "total_unit": 0, "total_transaksi": 0}

        if {"ID Transaksi", "Kategori Event"}.issubset(transaksi.columns):
            df = detail.merge(
                transaksi[["ID Transaksi", "Kategori Event"]],
                on="ID Transaksi",
                how="left",
            )
        else:
            df = detail.copy()
            df["Kategori Event"] = "Semua Event"

        def ringkas(subset):
            bersih = subset.dropna(subset=["Nama Barang"])
            if bersih.empty:
                return []
            total = _n(bersih["Jumlah Unit"].sum(), None) or 0
            agregat = (
                bersih.groupby("Nama Barang")["Jumlah Unit"]
                .sum()
                .sort_values(ascending=False)
                .head(top)
            )
            return [
                {
                    "barang": _s(nama),
                    "unit": _i(unit),
                    "persentase": round(float(unit) / total * 100, 1) if total else 0,
                }
                for nama, unit in agregat.items()
            ]

        per_event = {}
        if "Kategori Event" in df.columns:
            events = df["Kategori Event"].dropna().astype(str).unique()
            for event in sorted(events):
                if event and event != "Tidak diketahui":
                    per_event[event] = ringkas(
                        df[df["Kategori Event"].astype(str) == event]
                    )

        return {
            "semua": ringkas(df),
            "per_event": per_event,
            "total_unit": _i(df["Jumlah Unit"].sum()),
            "total_transaksi": len(transaksi),
        }

    # ------------------------------------------------------------------
    def get_eda(self):
        harian = self.get_harian()
        tren = self.get_tren()
        event_harian = self.get_event_harian()

        nama_bulan = {4: "April", 5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus", 9: "September"}
        urutan_bulan = ["April", "Mei", "Juni", "Juli", "Agustus", "September"]
        urutan_hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        urutan_event = [t["event"] for t in tren if t["event"] != "Semua Event"]

        monthly = {}
        monthly_event = {}
        weekday = {}
        hari_per_weekday = {}
        distribusi = {}

        for row in harian:
            iso = row["tanggal"]["iso"]
            try:
                dt = datetime.strptime(iso, "%Y-%m-%d")
            except ValueError:
                continue
            bulan = nama_bulan.get(dt.month, str(dt.month))
            monthly[bulan] = monthly.get(bulan, 0) + row["aktual"]
            wd = row["nama_hari"] or dt.strftime("%A")
            weekday[wd] = weekday.get(wd, 0) + row["aktual"]
            hari_per_weekday[wd] = hari_per_weekday.get(wd, 0) + 1
            key = str(row["aktual"])
            distribusi[key] = distribusi.get(key, 0) + 1

        for row in event_harian:
            if row["event"] == "Semua Event":
                continue
            try:
                dt = datetime.strptime(row["tanggal"]["iso"], "%Y-%m-%d")
            except (ValueError, KeyError):
                continue
            bulan = nama_bulan.get(dt.month, str(dt.month))
            if bulan not in urutan_bulan or row["event"] not in urutan_event:
                continue
            ruang = monthly_event.setdefault(bulan, {e: 0 for e in urutan_event})
            ruang[row["event"]] += row["aktual"]

        monthly_data = [
            {"month": b, "transactions": monthly.get(b, 0)}
            for b in urutan_bulan if b in monthly
        ]
        monthly_event_data = [
            {"month": b, **{e: monthly_event.get(b, {}).get(e, 0) for e in urutan_event}}
            for b in urutan_bulan if b in monthly
        ]

        weekday_data = [
            {
                "day": h,
                "transactions": weekday.get(h, 0),
                "hari": hari_per_weekday.get(h, 0),
                "rata_rata": (
                    round(weekday[h] / hari_per_weekday[h], 2)
                    if hari_per_weekday.get(h)
                    else 0
                ),
            }
            for h in urutan_hari if h in weekday
        ]

        distribusi_data = [
            {"count": int(k), "hari": v}
            for k, v in sorted(distribusi.items(), key=lambda kv: int(kv[0]))
        ]

        total_aktual = sum(r["aktual"] for r in harian)
        hari_aktual = [r["aktual"] for r in harian if r["aktual"] > 0]

        return {
            "monthly": monthly_data,
            "monthly_event": monthly_event_data,
            "event_labels": urutan_event,
            "weekday": weekday_data,
            "distribution": distribusi_data,
            "barang": self.get_barang_populer(),
            "events": [
                {"event": t["event"], "total": t["total_transaksi"], "arah": t["arah_tren"]}
                for t in tren
            ],
            "stats": {
                "total_transaksi": total_aktual,
                "jumlah_hari": len(harian),
                "rata_rata_harian": round(total_aktual / len(harian), 2) if harian else 0,
                "rata_rata_hari_ada_transaksi": round(total_aktual / len(hari_aktual), 2) if hari_aktual else 0,
                "hari_terbanyak": max(weekday.items(), key=lambda kv: kv[1])[0] if weekday else "—",
            },
        }

    # ------------------------------------------------------------------
    def get_event_harian(self):
        """Data harian per event untuk grafik M3 yang dirender langsung.

        Diambil dari sheet LOG TRANSAKSI pada data bersih ANALISIS_DATA, dengan
        logika yang sama seperti skrip regresi asli: tanggal tanpa transaksi
        tetap diisi 0, kategori kosong/"Tidak diketahui" tidak masuk seri event,
        dan garis regresi memakai koefisien dari sheet TREN PER EVENT.
        """
        if self._event_harian_cache is not None:
            return self._event_harian_cache

        harian = self.get_harian()
        tren = self.get_tren()
        if not harian:
            self._event_harian_cache = []
            return []

        try:
            transaksi = pd.read_excel(
                DATA_BERSIH_REVISI_PATH, sheet_name="LOG TRANSAKSI"
            )
        except Exception as exc:  # pragma: no cover - diagnostic only
            print(f"[regresi_service] Gagal membaca {DATA_BERSIH_REVISI_PATH}: {exc}")
            transaksi = pd.DataFrame()

        tanggal = pd.to_datetime(
            [row["tanggal"]["iso"] for row in harian], errors="coerce"
        )
        tgl = pd.DatetimeIndex(tanggal)
        if tgl.isna().any():
            self._event_harian_cache = []
            return []

        events = [row["event"] for row in tren if row["event"] != "Semua Event"]
        if not events and not transaksi.empty and "Kategori Event" in transaksi.columns:
            events = list(
                transaksi.loc[
                    transaksi["Kategori Event"].notna()
                    & (transaksi["Kategori Event"] != "Tidak diketahui"),
                    "Kategori Event",
                ]
                .value_counts()
                .index
            )

        total = pd.Series([row["aktual"] for row in harian], index=tgl, dtype=float)
        series = {"Semua Event": total}

        if not transaksi.empty and "Tanggal Sewa" in transaksi.columns:
            tx = transaksi.copy()
            tx["_tanggal"] = pd.to_datetime(tx["Tanggal Sewa"], errors="coerce")
            tx = tx.dropna(subset=["_tanggal"])
            if not tx.empty:
                tx["_hari"] = tx["_tanggal"].dt.normalize()
                if "Kategori Event" in tx.columns:
                    te = tx.loc[
                        tx["Kategori Event"].notna()
                        & (tx["Kategori Event"] != "Tidak diketahui")
                    ]
                    for event in events:
                        harian_event = (
                            te.loc[te["Kategori Event"] == event]
                            .groupby("_hari")
                            .size()
                            .reindex(tgl, fill_value=0)
                            .astype(float)
                        )
                        series[event] = harian_event

        koef = {
            row["event"]: (row["intercept"], row["kemiringan"])
            for row in tren
        }
        rata = {name: values.rolling(7, min_periods=1).mean() for name, values in series.items()}

        rows = []
        for i, row in enumerate(harian):
            for name in ["Semua Event"] + [e for e in events if e in series]:
                intercept, slope = koef.get(name, (None, None))
                regresi = None
                if intercept is not None and slope is not None:
                    regresi = round(intercept + slope * row["hari"], 3)
                rows.append({
                    "hari": row["hari"],
                    "tanggal": row["tanggal"],
                    "nama_hari": row["nama_hari"],
                    "bagian": row["bagian"],
                    "event": name,
                    "aktual": _i(series[name].iloc[i]),
                    "rata7": round(float(rata[name].iloc[i]), 3),
                    "regresi": regresi,
                })

        self._event_harian_cache = rows
        return rows

    # ------------------------------------------------------------------
    def get_grafik(self):
        return [
            {
                "id": key,
                "file": filename,
                "url": f"/grafik-regresi/{filename}",
            }
            for key, filename in GRAFIK_REGRESI.items()
        ]


regresi_service = RegresiService()
