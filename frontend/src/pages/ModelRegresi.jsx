import React, { useEffect, useState } from 'react';
import {
  Sigma,
  GitBranch,
  Play,
  Info,
  ArrowRight,
  CheckCircle2,
} from 'lucide-react';
import PageHeader from '../components/PageHeader';
import { getTrenPerEvent, getRegresiRingkasan } from '../services/api';

const norm = (v) => String(v ?? '').toLowerCase();

export default function ModelRegresi({ onNavigate }) {
  const [tren, setTren] = useState([]);
  const [ringkasan, setRingkasan] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getTrenPerEvent(), getRegresiRingkasan()])
      .then(([t, r]) => {
        setTren(t || []);
        setRingkasan(r);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-32 gap-3">
        <div className="w-8 h-8 rounded-full border-2 border-accent-blue/25 border-t-accent-blue animate-spin" />
        <span className="text-xs font-medium text-text-secondary">Memuat spesifikasi model...</span>
      </div>
    );
  }

  const semua = tren.find((t) => norm(t.event).includes('semua event')) || {};
  const events = tren.filter((t) => !norm(t.event).includes('semua event'));
  const fmt = (v, d = 4) => (v == null ? '—' : Number(v).toLocaleString('id-ID', { minimumFractionDigits: d, maximumFractionDigits: d }));
  const fmtP = (v) => (v == null ? '—' : v < 0.0001 ? '< 0,0001' : Number(v).toLocaleString('id-ID', { maximumFractionDigits: 4 }));

  return (
    <div className="space-y-8">
      <PageHeader
        chapter="Bab IV · Pembentukan Model"
        kicker="Regresi Linear Sederhana (OLS)"
        title="Model Regresi"
        description="Jumlah transaksi harian diregresikan terhadap urutan hari. Prediksi resmi hanya satu hari ke depan dan diuji bertahap dengan walk-forward testing."
      />

      {/* FORMULA */}
      <section className="liquid-glass p-6 sm:p-8 relative overflow-hidden">
        <div className="hero-grid opacity-40" />
        <div className="relative space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <span className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-violet-500 text-white flex items-center justify-center">
                <Sigma size={17} />
              </span>
              <div>
                <div className="text-[10px] font-extrabold uppercase tracking-[0.18em] text-accent-blue">
                  Model Utama
                </div>
                <h2 className="text-lg font-extrabold text-text-primary">M1 — Hari ke</h2>
              </div>
            </div>
            <span className="badge-soft badge-indigo w-fit">{ringkasan?.model || 'M1 Hari ke'}</span>
          </div>

          <div className="p-5 sm:p-7 rounded-2xl glass-tile text-center">
            <div className="text-[10px] font-extrabold uppercase tracking-[0.18em] text-text-muted mb-3">
              Persamaan Regresi · Semua Event
            </div>
            <div className="text-lg sm:text-2xl lg:text-3xl font-bold text-text-primary leading-relaxed">
              Jumlah transaksi ={' '}
              <span className="text-gradient">{fmt(semua.intercept, 4)}</span> +{' '}
              <span className="text-gradient">{fmt(semua.kemiringan, 5)}</span> × Hari ke
            </div>
            <p className="text-[10px] text-text-secondary mt-4">
              Kemiringan {fmt(semua.kemiringan, 5)} transaksi per hari berarti total transaksi naik sekitar{' '}
              {fmt(semua.perubahan_periode, 2)} transaksi selama 182 hari periode pengamatan.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {[
              {
                icon: GitBranch,
                title: 'Pembagian Berurutan',
                body: ringkasan?.pembagian_data || 'Training 110 | Validasi 36 | Testing 37',
              },
              {
                icon: Play,
                title: 'Tanpa Epoch',
                body: 'OLS dihitung langsung, bukan pelatihan iteratif seperti neural network.',
              },
              {
                icon: CheckCircle2,
                title: 'Prediksi Resmi',
                body: 'Model dilatih ulang pada seluruh 183 hari untuk memprediksi 1 Oktober 2026.',
              },
            ].map((b) => {
              const Icon = b.icon;
              return (
                <div key={b.title} className="glass-tile p-4 space-y-2">
                  <Icon size={17} className="text-accent-blue" />
                  <div className="text-xs font-bold text-text-primary">{b.title}</div>
                  <div className="text-[10px] text-text-secondary leading-relaxed">{b.body}</div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* MODEL PEMBANDING */}
      <section className="liquid-glass p-6 sm:p-8 space-y-4">
        <div className="flex items-center gap-2.5">
          <span className="w-2 h-2 rounded-full bg-violet-500" />
          <h2 className="text-base font-extrabold text-text-primary">Model & Pembanding</h2>
        </div>
        <div className="table-shell">
          <table>
            <thead>
              <tr>
                <th>Model</th>
                <th>Cara Kerja</th>
                <th>Peran</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="font-bold text-text-primary">M1 Hari ke</td>
                <td>Regresi linear: jumlah = intercept + slope × urutan hari</td>
                <td><span className="badge-soft badge-indigo">Model utama</span></td>
              </tr>
              <tr>
                <td className="font-bold text-text-primary">B1 Rata-rata training</td>
                <td>Memakai rata-rata jumlah transaksi harian pada 110 hari training</td>
                <td><span className="badge-soft badge-slate">Pembanding</span></td>
              </tr>
              <tr>
                <td className="font-bold text-text-primary">B2 Hari sama minggu lalu</td>
                <td>Memakai nilai transaksi pada hari yang sama pekan sebelumnya</td>
                <td><span className="badge-soft badge-slate">Pembanding</span></td>
              </tr>
            </tbody>
          </table>
        </div>
        <p className="text-[10px] text-text-secondary leading-relaxed flex gap-2">
          <Info size={14} className="shrink-0 mt-0.5 text-accent-blue" />
          M1 mengalahkan kedua pembanding pada RMSE validasi dan testing. Namun, R² testing tetap negatif,
          sehingga hasil dibaca sebagai arah tren awal, bukan prediksi yang sangat akurat.
        </p>
      </section>

      {/* TREN PER EVENT */}
      <section className="liquid-glass p-6 sm:p-8 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
          <div>
            <div className="text-[10px] font-extrabold uppercase tracking-[0.18em] text-accent-blue mb-1">
              Bagian B · Analisis Tren
            </div>
            <h2 className="text-base font-extrabold text-text-primary">Kemiringan Tren per Event</h2>
          </div>
          <p className="text-[10px] text-text-muted max-w-sm">
            Kemiringan dibaca sebagai perubahan jumlah transaksi per hari. Positif berarti tren naik.
          </p>
        </div>

        <div className="table-shell">
          <table>
            <thead>
              <tr>
                <th>Event</th>
                <th className="text-right">Total</th>
                <th className="text-right">Slope / hari</th>
                <th className="text-right">R²</th>
                <th className="text-right">p-value</th>
                <th>Arah Tren</th>
              </tr>
            </thead>
            <tbody>
              {tren.map((t) => (
                <tr key={t.event}>
                  <td className="font-semibold text-text-primary">{t.event}</td>
                  <td className="text-right metric-number">{t.total_transaksi}</td>
                  <td className="text-right metric-number font-bold text-emerald-600 dark:text-emerald-400">
                    {fmt(t.kemiringan, 5)}
                  </td>
                  <td className="text-right metric-number">{fmt(t.r2, 4)}</td>
                  <td className="text-right metric-number">{fmtP(t.p_value)}</td>
                  <td>
                    <span
                      className={`badge-soft ${
                        norm(t.arah_tren).includes('signifikan') && !norm(t.arah_tren).includes('tidak')
                          ? 'badge-emerald'
                          : norm(t.arah_tren).includes('datar')
                          ? 'badge-slate'
                          : 'badge-amber'
                      }`}
                    >
                      {t.arah_tren}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div className="p-4 rounded-2xl glass-tile space-y-2">
            <div className="text-xs font-bold text-text-primary">Event dengan tren naik signifikan</div>
            <p className="text-[10px] text-text-secondary leading-relaxed">
              {events
                .filter((e) => norm(e.arah_tren).includes('signifikan') && !norm(e.arah_tren).includes('tidak'))
                .map((e) => e.event)
                .join(', ') || '—'}
              . Kenaikan paling kuat terlihat pada Kreatif dan Keluarga.
            </p>
          </div>
          <div className="p-4 rounded-2xl glass-tile space-y-2">
            <div className="text-xs font-bold text-text-primary">Catatan interpretasi</div>
            <p className="text-[10px] text-text-secondary leading-relaxed">
              Event Perayaan datar dan tidak andal diprediksi. Nilai p-value harian cenderung optimistis
              karena banyak hari bernilai 0/1 serta ada pola akhir pekan.
            </p>
          </div>
        </div>

        <button
          onClick={() => onNavigate && onNavigate('grafik')}
          className="liquid-btn-primary inline-flex items-center gap-2"
        >
          <span>Lihat grafik tren</span>
          <ArrowRight size={14} />
        </button>
      </section>
    </div>
  );
}
