# PANDUAN MENJALANKAN APLIKASI & DOKUMENTASI BAB VI LAPORAN AKHIR

> **Metode Pemodelan:** aplikasi mengimplementasikan **regresi linear (analisis tren & prediksi penyewaan jas)**. Berikut panduan menjalankan aplikasi (React + FastAPI).

---

## 1. Menjalankan Aplikasi (Cara Tercepat)

1. Buka folder proyek di Windows Explorer.
2. Klik ganda **`start_app.bat`** (atau jalankan `.\\start_app.ps1` di PowerShell).
3. Tunggu hingga dua jendela terminal terbuka, lalu buka browser:
   * **Frontend:** http://localhost:5173
   * **Dokumentasi API:** http://localhost:8000/docs

Jika menjalankan manual:

```powershell
# Terminal 1 — Backend
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2 — Frontend
cd frontend
npm run dev
```

---

## 2. Menu Aplikasi dan Hubungannya dengan Laporan

| Menu | Fungsi | Hubungan Laporan |
| :--- | :--- | :--- |
| **Ringkasan** | Hero, KPI 183 hari, prediksi 5 transaksi, RMSE testing 2,903, pembagian Training/Validasi/Testing. | Bab I & Bab IV |
| **Eksplorasi** | Grafik interaktif tren bulanan, hari minggu, distribusi harian, total per event; tombol filter event. | Bab II (EDA) |
| **Model Regresi** | Persamaan `Jumlah = 2,4292 + 0,01553 × Hari ke`, model pembanding B1/B2, tren per event. | Bab IV |
| **Evaluasi** | MSE, RMSE, MAE, R², akurasi 1-WAPE, perbandingan RMSE, walk-forward, evaluasi per event. | Bab V |
| **Grafik** | Grafik M1–M4 dirender langsung dari data: M1 brush zoom, M2 RMSE/MAE, M3 grafik besar per event, M4 prediksi 01/10/2026. | Bab IV & V |
| **Prediksi** | Prediksi resmi 01/10/2026: 5 transaksi (Pendidikan 2, Profesional 1, Perayaan 0, Keluarga 1, Kreatif 1). | Bab V & VI |
| **Profil Mitra** | Profil owner Sewa Jas Tanjungpinang dan ringkasan cakupan data. | Bab III & VI |

---

## 3. Panduan Screenshot untuk BAB VI

Gunakan **`Windows Key + Shift + S`** untuk mengambil tangkapan layar.

### VI.1 Desain Implementasi
* **Gambar VI.1 — Tampilan Visualisasi Grafik Regresi**
  * Buka menu **Grafik**.
  * Tampilkan M1 dengan area Training/Validasi/Testing dan brush di bawah grafik.
  * Gulir ke M3, klik tombol **Pendidikan**, **Profesional**, **Perayaan**, **Keluarga**, atau **Kreatif** untuk berganti grafik besar.
  * Keterangan: "Gambar VI.1 Tampilan Visualisasi Hasil Regresi pada Aplikasi".
* **Gambar VI.2 — Tampilan Prediksi Satu Hari ke Depan**
  * Buka menu **Prediksi**.
  * Tampilkan tanggal 01/10/2026 dan angka total 5 transaksi beserta rincian per event.
  * Keterangan: "Gambar VI.2 Antarmuka Prediksi Jumlah Penyewaan".
* **Gambar VI.3 — Eksplorasi Data Interaktif**
  * Buka menu **Eksplorasi**, klik tombol event misalnya **Pendidikan**.
  * Tampilkan semua grafik yang ikut berubah dan klik batang "Total Transaksi per Event".
  * Keterangan: "Gambar VI.3 Grafik Eksplorasi Data yang Dapat Diklik".

### VI.2 Kesimpulan
Naraskan kesimpulan dengan hasil pemodelan:
1. Model regresi memberi gambaran arah tren harian dan prediksi awal untuk satu hari ke depan.
2. M1 lebih baik daripada rata-rata training dan hari sama minggu lalu pada RMSE validasi/testing.
3. Hasil tetap dibaca hati-hati karena R² testing negatif dan data hanya 6 bulan; prediksi event Perayaan tidak andal.

### Lampiran
Sertakan tangkapan layar menu **Eksplorasi**, **Model Regresi**, dan **Evaluasi**, serta struktur kode pada `backend/app/services/regresi_service.py` dan `frontend/src/pages/VisualisasiGrafik.jsx`.

---

## 4. Tips Rekaman Video Akhir (5–7 menit)

1. **0:00–1:00** — Pembukaan dan profil mitra Sewa Jas Tanjungpinang.
2. **1:00–2:00** — Latar belakang: pencatatan manual dan perlunya analisis tren.
3. **2:00–3:30** — Metode: regresi linear sederhana, split berurutan, dan metrik evaluasi.
4. **3:30–5:30** — Live demo aplikasi:
   * Tampilkan Ringkasan dan Eksplorasi.
   * Buka Model Regresi, tunjukkan persamaan dan tren per event.
   * Buka Grafik, perlihatkan M1–M4; di M3 klik beberapa tombol event dan di M4 tunjukkan prediksi 01/10/2026.
   * Buka Prediksi, tunjukkan angka 5 transaksi untuk 01/10/2026.
5. **5:30–selesai** — Kesimpulan, keterbatasan model, dan penutup.

Gunakan OBS Studio atau fitur bawaan Windows (**`Windows Key + Alt + R`**).

---

## 5. Sumber Data

Seluruh angka berasal dari `ANALISIS_DATA/REGRESI/regresi_sewajas.xlsx`. Backend membaca file tersebut setiap kali aplikasi dimulai, sehingga perubahan pada buku kerja akan langsung tampil setelah backend di-restart.
