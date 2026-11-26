# -*- coding: utf-8 -*-
"""
SISTEM ANALISIS REGRESI - SEWA JAS TANJUNGPINANG
Versi Pemodelan: regresi linear sederhana (OLS) untuk tren dan prediksi.
Catatan: launcher utama adalah React + FastAPI (start_app.bat). File ini
disediakan sebagai alternatif Streamlit dengan sumber data yang sama.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

# ================= Konfigurasi =================
BASE = Path(__file__).resolve().parent
REGRESI_DIR = BASE / "ANALISIS_DATA" / "REGRESI"
if not REGRESI_DIR.exists():
    REGRESI_DIR = BASE / "REVISI V2" / "REGRESI"
XLSX = REGRESI_DIR / "regresi_sewajas.xlsx"

st.set_page_config(
    page_title="Sewa Jas Tanjungpinang - Regresi Linear",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .stApp { background: linear-gradient(135deg, #F5F7FB 0%, #E8F1FA 50%, #E6E0F2 100%); }
    .block-container { padding-top: 2rem; }
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.62);
        backdrop-filter: blur(18px) saturate(150%);
        border: 1px solid rgba(255,255,255,0.8);
        border-radius: 1.1rem;
        padding: 1rem 1.2rem;
        box-shadow: 0 8px 30px rgba(70,100,150,0.08);
    }
    h1, h2, h3 { color: #29384D; }
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_sheets():
    return pd.read_excel(XLSX, sheet_name=None)


if not XLSX.exists():
    st.error(f"File hasil regresi tidak ditemukan: {XLSX}")
    st.stop()

sheets = load_sheets()
ringkasan = sheets["RINGKASAN"].copy()
evaluasi = sheets["EVALUASI MODEL"].copy()
prediksi = sheets["PREDIKSI 1 HARI PER EVENT"].copy()
tren = sheets["TREN PER EVENT"].copy()
harian = sheets["AKTUAL VS PREDIKSI"].copy()

info = dict(zip(ringkasan["Keterangan"], ringkasan["Isi"]))
m1_testing = evaluasi[
    (evaluasi["Model"] == "M1 Hari ke") & (evaluasi["Bagian data"] == "Testing")
].iloc[0]
pred_total = prediksi[prediksi.iloc[:, 0] == "Semua Event"].iloc[0]

st.title("📈 Analisis Regresi Penyewaan Jas")
st.caption(
    "Sewa Jas Tanjungpinang · Analisis Data · Regresi linear sederhana (OLS) · "
    "1 April – 30 September 2026"
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Hari Data", info.get("Jumlah hari data", 183))
c2.metric("Model", info.get("Model regresi", "M1 Hari ke"))
c3.metric("Prediksi 01/10/2026", int(pred_total.iloc[-1]), "transaksi")
c4.metric("RMSE Testing", f"{m1_testing['RMSE']:.3f}", f"R² {m1_testing['R2']:.3f}")

tab1, tab2, tab3, tab4 = st.tabs([
    "Ringkasan & Model",
    "Evaluasi",
    "Grafik Regresi (M1–M4)",
    "Data Harian",
])

with tab1:
    st.subheader("Ringkasan Proses")
    st.write(info.get("Pembagian data (hari)", ""))
    st.info(info.get("Catatan", ""))
    st.warning(info.get("Keterbatasan (apa adanya)", ""))

    st.subheader("Tren per Event")
    st.dataframe(
        tren[[
            "Event", "Total transaksi", "Kemiringan (transaksi/hari)",
            "R2", "p-value", "Arah tren",
        ]],
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Prediksi 1 Hari per Event")
    st.dataframe(prediksi, use_container_width=True, hide_index=True)

with tab2:
    st.subheader("Evaluasi Model")
    st.dataframe(evaluasi, use_container_width=True, hide_index=True)

    st.subheader("Walk-Forward Testing")
    st.dataframe(sheets["WALK-FORWARD TESTING"], use_container_width=True, hide_index=True)

    st.subheader("Evaluasi per Event")
    st.dataframe(sheets["EVALUASI PER EVENT"], use_container_width=True, hide_index=True)

with tab3:
    grafik = [
        ("M1 — Aktual vs Prediksi Harian", "M1_aktual_vs_prediksi_harian.png"),
        ("M2 — Evaluasi Model", "M2_evaluasi_model.png"),
        ("M3 — Tren per Event", "M3_tren_per_event.png"),
        ("M4 — Aktual vs Prediksi per Tanggal", "M4_aktual_vs_prediksi_per_tanggal.png"),
    ]
    for judul, nama in grafik:
        path = REGRESI_DIR / nama
        st.subheader(judul)
        if path.exists():
            st.image(str(path), use_container_width=True)
        else:
            st.warning(f"Gambar tidak ditemukan: {path}")

with tab4:
    st.subheader("Aktual vs Prediksi (183 hari)")
    st.dataframe(harian, use_container_width=True, hide_index=True)
