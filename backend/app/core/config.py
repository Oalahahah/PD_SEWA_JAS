import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent

# ---------------------------------------------------------------------
# Path data lama (Apriori) — dipertahankan hanya untuk kompatibilitas.
# Aplikasi sekarang memakai hasil regresi pada folder ANALISIS_DATA.
# ---------------------------------------------------------------------
POSSIBLE_BERSIH_PATHS = [
    BASE_DIR / "DATA BERSIH" / "DATA_BERSIH.xlsx",
    BASE_DIR / "DATA_BERSIH.xlsx",
    BACKEND_DIR / "DATA BERSIH" / "DATA_BERSIH.xlsx",
]

POSSIBLE_HASIL_PATHS = [
    BASE_DIR / "ALGORITMA APRIORI" / "HASIL_Apriori_SewaJas.xlsx",
    BASE_DIR / "HASIL_Apriori_SewaJas.xlsx",
    BACKEND_DIR / "ALGORITMA APRIORI" / "HASIL_Apriori_SewaJas.xlsx",
]

# ---------------------------------------------------------------------
# Path data regresi (ANALISIS_DATA) — sumber utama aplikasi.
# ---------------------------------------------------------------------
ANALISIS_DATA_DIR = BASE_DIR / "ANALISIS_DATA"
REGRESI_DIR = ANALISIS_DATA_DIR / "REGRESI"
DATA_BERSIH_ANALISIS_DIR = ANALISIS_DATA_DIR / "DATA BERSIH"

# Alias untuk kompatibilitas jika modul lain merujuk nama variabel lama
REVISI_DIR = ANALISIS_DATA_DIR
DATA_BERSIH_REVISI_DIR = DATA_BERSIH_ANALISIS_DIR

POSSIBLE_REGRESI_PATHS = [
    REGRESI_DIR / "regresi_sewajas.xlsx",
    BASE_DIR / "REVISI V2" / "REGRESI" / "regresi_sewajas.xlsx",
    BASE_DIR / "regresi_sewajas.xlsx",
]

POSSIBLE_DATA_HARIAN_PATHS = [
    REGRESI_DIR / "perhitungan_prediksi_oktober_sewajas.xlsx",
    BASE_DIR / "REVISI V2" / "REGRESI" / "perhitungan_prediksi_oktober_sewajas.xlsx",
    BASE_DIR / "perhitungan_prediksi_oktober_sewajas.xlsx",
]

POSSIBLE_DATA_BERSIH_REVISI_PATHS = [
    DATA_BERSIH_ANALISIS_DIR / "SiapMining_2401020164.xlsx",
    DATA_BERSIH_ANALISIS_DIR / "DATA_BERSIH.xlsx",
    BASE_DIR / "REVISI V2" / "DATA BERSIH" / "SiapMining_2401020164.xlsx",
]


def get_existing_path(paths):
    for p in paths:
        if p.exists():
            return str(p)
    return str(paths[0])


DATA_BERSIH_PATH = get_existing_path(POSSIBLE_BERSIH_PATHS)
HASIL_APRIORI_PATH = get_existing_path(POSSIBLE_HASIL_PATHS)

REGRESI_PATH = get_existing_path(POSSIBLE_REGRESI_PATHS)
DATA_HARIAN_PATH = get_existing_path(POSSIBLE_DATA_HARIAN_PATHS)
DATA_BERSIH_REVISI_PATH = get_existing_path(POSSIBLE_DATA_BERSIH_REVISI_PATHS)

# Grafik siap pakai dari hasil regresi (disalin juga ke frontend/public)
GRAFIK_REGRESI = {
    "m1": "M1_aktual_vs_prediksi_harian.png",
    "m2": "M2_evaluasi_model.png",
    "m3": "M3_tren_per_event.png",
    "m4": "M4_aktual_vs_prediksi_per_tanggal.png",
}

CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "*"
]
