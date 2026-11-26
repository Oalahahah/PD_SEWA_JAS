# Sewa Jas Tanjungpinang — Premium Liquid Glass Web Application
## Regresi Linear — Analisis Tren & Prediksi Jumlah Penyewaan

Website analitik modern full-stack (*React + Vite + Tailwind CSS + FastAPI*) dengan bahasa desain **Apple Liquid Glass**. Dibangun untuk Tugas Akhir Proyek Penambangan Data (Semester Ganjil 2026–2027) dan implementasi nyata pada UMKM **Sewa Jas Tanjungpinang**.

> **Versi 2 (REVISI V2):** aplikasi telah dialihkan dari *Temporal Association Rule Mining (Apriori)* menjadi **regresi linear sederhana (OLS)**. Semua angka diambil langsung dari `REVISI V2/REGRESI/regresi_sewajas.xlsx`, dan seluruh visual dirender langsung sebagai grafik interaktif dari data (bukan gambar statis).

---

## 1. Konsep Desain: Apple Liquid Glass Website

* **Floating Horizontal Top Navigation:** panel navigasi kaca mengambang di bagian atas layar.
* **Atmospheric Ambient Lighting:** gradien cahaya latar dinamis dalam palet *soft ice blue* dan *soft lavender*.
* **Liquid Glass Translucent Material:** kaca transparan dengan `backdrop-filter: blur(24px) saturate(160%)`.
* **Tujuh tab:** Ringkasan, Eksplorasi, Model Regresi, Evaluasi, Grafik, Prediksi, dan Profil Mitra.

---

## 2. Struktur Modul & Fitur Terintegrasi

1. **Ringkasan (Overview):**
   * Hero editorial dengan headline tren dan prediksi.
   * Metrik utama: 183 hari data, model M1 Hari ke, prediksi 5 transaksi, RMSE testing 2,903.
   * Pembagian data berurutan: Training 110 | Validasi 36 | Testing 37.
2. **Eksplorasi:**
   * Grafik interaktif tren transaksi bulanan, akumulasi per hari minggu, distribusi transaksi harian, dan total per event.
   * Tombol filter event dan klik batang grafik membuat seluruh visual ikut berubah.
3. **Model Regresi (Bab IV):**
   * Persamaan `Jumlah transaksi = 2,4292 + 0,01553 × Hari ke`.
   * Model pembanding B1 (rata-rata training) dan B2 (hari sama minggu lalu).
   * Tabel kemiringan, R², dan p-value tren per event.
4. **Evaluasi (Bab V):**
   * MSE, RMSE, MAE, R², dan akurasi 1-WAPE pada training, validasi, testing.
   * Grafik batang RMSE/MAE tiga model, walk-forward testing, dan evaluasi per event.
   * Catatan keterbatasan: R² negatif, data 6 bulan, prediksi Perayaan tidak andal.
5. **Grafik:**
   * M1: aktual vs prediksi harian dengan penanda Training/Validasi/Testing dan brush zoom.
   * M2: perbandingan RMSE dan MAE per model dalam grafik batang.
   * M3: satu grafik besar per event dengan tombol Pendidikan/Profesional/Perayaan/Keluarga/Kreatif.
   * M4: fokus testing dengan titik prediksi 01/10/2026 dan rentang ±1,96 × RMSE validasi.
6. **Prediksi:**
   * Prediksi resmi 1 Oktober 2026: **5 transaksi** (Pendidikan 2, Profesional 1, Perayaan 0, Keluarga 1, Kreatif 1).
7. **Profil Mitra:**
   * Profil owner UMKM dan ringkasan cakupan data.

---

## 3. Sumber Data

* `REVISI V2/REGRESI/regresi_sewajas.xlsx` — hasil regresi final (8 sheet).
* `REVISI V2/REGRESI/perhitungan_prediksi_oktober_sewajas.xlsx` — pendukung prediksi Oktober.
* `REVISI V2/DATA BERSIH/SiapMining_2401020164.xlsx` — data bersih revisi.
* `REVISI V2/REGRESI/M1_*.png` … `M4_*.png` — cadangan gambar hasil skrip; UI tidak lagi memakai file PNG ini.

---

## 4. Cara Menjalankan Aplikasi

### Cara 1: Launcher satu-klik (Windows)
Klik ganda **`start_app.bat`** (atau jalankan `.\\start_app.ps1` di PowerShell).

* **Frontend Web:** http://localhost:5173
* **Dokumentasi API:** http://localhost:8000/docs

### Cara 2: Manual

**1. Backend (FastAPI):**
```powershell
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**2. Frontend (React + Vite):**
```powershell
cd frontend
npm run dev
```

### Build produksi
```powershell
cd frontend
npm run build
```

---

## 5. Endpoint API Utama

| Endpoint | Keterangan |
|---|---|
| `GET /api/health` | Status layanan |
| `GET /api/stats/summary` | Ringkasan hasil regresi |
| `GET /api/regresi/ringkasan` | Ringkasan lengkap |
| `GET /api/regresi/evaluasi` | Evaluasi model (9 baris) |
| `GET /api/regresi/prediksi` | Prediksi 1 hari per event |
| `GET /api/regresi/prediksi-harian` | Ringkasan prediksi harian |
| `GET /api/regresi/tren` | Tren per event |
| `GET /api/regresi/evaluasi-event` | Evaluasi per event |
| `GET /api/regresi/walk-forward` | Walk-forward testing |
| `GET /api/regresi/harian` | 183 hari aktual vs prediksi |
| `GET /api/regresi/event-harian` | Data harian per event untuk grafik M3 |
| `GET /api/regresi/eda` | Statistik eksplorasi |
| `GET /api/regresi/grafik` | Daftar file grafik cadangan (PNG) |
