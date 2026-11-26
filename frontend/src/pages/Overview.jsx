import React, { useEffect, useState } from 'react';
import { getRegresiRingkasan } from '../services/api';
import {
  Database,
  CalendarRange,
  Sigma,
  Target,
  ArrowUpRight,
  TrendingUp,
  LineChart,
  Image as ImageIcon,
  ArrowRight,
  AlertTriangle,
} from 'lucide-react';

const PIPELINE = [
  {
    id: 'exploration',
    step: '01',
    title: 'Data Harian',
    desc: '183 hari transaksi April–September 2026, agregat per tanggal.',
    icon: Database,
  },
  {
    id: 'model',
    step: '02',
    title: 'Model Regresi',
    desc: 'Regresi linear sederhana OLS: jumlah = intercept + slope × hari ke.',
    icon: Sigma,
  },
  {
    id: 'evaluation',
    step: '03',
    title: 'Evaluasi Model',
    desc: 'RMSE, MAE, R², dan akurasi 1-WAPE pada training, validasi, testing.',
    icon: LineChart,
  },
  {
    id: 'grafik',
    step: '04',
    title: 'Visualisasi',
    desc: 'Grafik aktual vs prediksi, evaluasi model, dan tren per event.',
    icon: ImageIcon,
  },
];

export default function Overview({ onNavigate }) {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getRegresiRingkasan()
      .then((data) => {
        setStats(data);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  const value = (key, fallback) => (loading ? '···' : stats?.[key] ?? fallback);
  const pct = (v, fallback) =>
    loading ? '···' : v == null ? fallback : `${(Number(v) * 100).toFixed(1)}%`;

  const metrics = [
    {
      label: 'Hari Data',
      value: value('jumlah_hari', 183),
      caption: '1 April – 30 September 2026',
      icon: CalendarRange,
      accent: 'from-indigo-500 to-blue-500',
    },
    {
      label: 'Model',
      value: value('model', 'M1 Hari ke'),
      caption: 'Regresi linear sederhana (OLS)',
      icon: Sigma,
      accent: 'from-violet-500 to-fuchsia-500',
      compact: true,
    },
    {
      label: 'Prediksi 01/10',
      value: value('prediksi_total', 5),
      caption: 'Total transaksi (pembulatan resmi)',
      icon: Target,
      accent: 'from-cyan-500 to-teal-500',
    },
    {
      label: 'RMSE Testing',
      value: value('rmse_testing', 2.903),
      caption: `Akurasi 1-WAPE ${pct(stats?.akurasi_testing, '56,2%')}`,
      icon: TrendingUp,
      accent: 'from-amber-500 to-orange-500',
    },
  ];

  const splits = [
    { name: 'Training', count: 110, range: 'Hari 1–110', badge: 'badge-indigo', dot: 'bg-[#5b6cff]' },
    { name: 'Validasi', count: 36, range: 'Hari 111–146', badge: 'badge-amber', dot: 'bg-[#e07b39]' },
    { name: 'Testing', count: 37, range: 'Hari 147–183', badge: 'badge-rose', dot: 'bg-[#d9534f]' },
  ];

  return (
    <div className="space-y-10 sm:space-y-14">
      {/* ============ HERO ============ */}
      <section className="relative isolate flex flex-col items-center justify-center text-center min-h-[58vh] sm:min-h-[66vh] -mt-2 sm:-mt-6 overflow-hidden">
        <div className="hero-grid" />
        <div className="hero-glow left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 animate-pulse-glow" />
        <div className="hero-ghost hidden md:block left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 text-[15vw]">
          REGRESI
        </div>

        <div className="relative z-10 flex flex-col items-center gap-6 sm:gap-7 animate-fade-up">
          <div className="inline-flex items-center gap-2.5 text-[9px] sm:text-[10px] font-extrabold uppercase tracking-[0.28em] text-text-muted">
            <span className="relative flex h-2 w-2">
              <span className="absolute inline-flex h-full w-full rounded-full bg-accent-blue opacity-60 animate-ping" />
              <span className="relative inline-flex h-2 w-2 rounded-full bg-accent-blue" />
            </span>
            Regresi Linear · Analisis Tren & Prediksi
          </div>

          <h1 className="text-[2.55rem] leading-[0.98] sm:text-6xl lg:text-7xl xl:text-[5.5rem] font-extrabold tracking-[-0.045em] text-text-primary">
            Tren Penyewaan
            <br />
            dan{' '}
            <span className="text-gradient text-gradient-animated">Prediksinya.</span>
          </h1>

          <div className="flex items-center gap-3 text-[9px] sm:text-[10px] font-bold uppercase tracking-[0.24em] text-text-muted">
            <span className="h-px w-8 bg-gradient-to-r from-transparent to-accent-blue/60" />
            Sewa Jas Tanjungpinang • 2026
            <span className="h-px w-8 bg-gradient-to-l from-transparent to-accent-blue/60" />
          </div>
        </div>

        <div className="absolute bottom-0 left-1/2 -translate-x-1/2 hidden sm:flex flex-col items-center gap-2 text-text-muted">
          <span className="text-[8px] font-extrabold uppercase tracking-[0.28em]">Telusuri Data</span>
          <span className="h-9 w-px bg-gradient-to-b from-accent-blue/60 to-transparent" />
        </div>
      </section>

      {/* ============ METRIC STRIP ============ */}
      <section className="liquid-glass p-2 sm:p-3 animate-fade-up">
        <div className="grid grid-cols-2 lg:grid-cols-4">
          {metrics.map((m, idx) => {
            const Icon = m.icon;
            return (
              <div
                key={m.label}
                className={`group relative rounded-2xl p-4 sm:p-5 transition-all duration-300 hover:bg-surface-white/40 ${
                  idx !== 0 ? 'border-l border-line/10' : ''
                } ${idx === 2 ? 'max-lg:border-l-0 max-lg:border-t' : ''} ${
                  idx === 3 ? 'max-lg:border-t' : ''
                }`}
              >
                <div className="flex items-center justify-between mb-4">
                  <span className="text-[9px] sm:text-[10px] font-extrabold uppercase tracking-[0.12em] text-text-muted">
                    {m.label}
                  </span>
                  <span
                    className={`w-8 h-8 rounded-xl bg-gradient-to-br ${m.accent} text-white flex items-center justify-center shadow-lg shadow-indigo-500/20 transition-transform duration-300 group-hover:scale-110`}
                  >
                    <Icon size={15} />
                  </span>
                </div>
                <div
                  className={`metric-number font-extrabold text-text-primary tracking-tight mb-1 ${
                    m.compact ? 'text-lg sm:text-xl lg:text-2xl' : 'text-2xl sm:text-3xl'
                  }`}
                >
                  {m.value}
                </div>
                <div className="text-[10px] sm:text-[11px] font-medium text-text-secondary leading-snug">
                  {m.caption}
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* ============ CONTEXT BENTO ============ */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8">
        <div className="lg:col-span-7 liquid-glass p-6 sm:p-8 space-y-5">
          <div className="flex items-center gap-2.5">
            <span className="w-2 h-2 rounded-full bg-gradient-to-r from-indigo-500 to-violet-500" />
            <h2 className="text-lg font-extrabold text-text-primary tracking-tight">
              Tujuan Analisis & Konteks Mitra
            </h2>
          </div>

          <p className="text-xs sm:text-sm text-text-secondary leading-relaxed">
            Mitra <strong className="text-text-primary">Sewa Jas Tanjungpinang</strong> mencatat transaksi
            secara manual. Penelitian ini membangun model regresi linear untuk membaca arah tren harian
            dan memprediksi jumlah transaksi satu hari ke depan, sehingga penentuan stok tidak lagi
            hanya berdasarkan perkiraan.
          </p>

          <div className="p-4 sm:p-5 rounded-2xl glass-tile space-y-3">
            <div className="text-[10px] font-extrabold text-text-primary uppercase tracking-[0.14em]">
              Dua Bagian Analisis
            </div>
            <ul className="text-xs text-text-secondary space-y-2 leading-relaxed">
              {[
                'Prediksi: jumlah transaksi harian diregresikan terhadap urutan hari (M1 Hari ke).',
                'Prediksi resmi hanya satu hari ke depan, yaitu 1 Oktober 2026.',
                'Tren: kemiringan garis regresi per event dibaca sebagai arah tren penyewaan.',
                'Model diuji bertahap (walk-forward) pada 37 hari bagian testing.',
              ].map((item) => (
                <li key={item} className="flex gap-2.5">
                  <span className="mt-1.5 w-1 h-1 rounded-full bg-accent-blue shrink-0" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="text-xs sm:text-sm text-text-secondary leading-relaxed">
            <span className="font-bold text-text-primary">Hasil tren umum: </span>
            {value('arah_tren', 'naik (signifikan)')} dengan kemiringan{' '}
            <strong className="text-text-primary">
              {value('kemiringan_semua', 0.01553)} transaksi per hari
            </strong>
            . Grafik hasil regresi tersedia pada tab Visualisasi.
          </div>
        </div>

        <div className="lg:col-span-5 liquid-glass p-6 sm:p-8 space-y-5">
          <div className="flex items-center gap-2.5">
            <CalendarRange size={18} className="text-accent-blue" />
            <h2 className="text-lg font-extrabold text-text-primary tracking-tight">
              Pembagian Data Berurutan
            </h2>
          </div>

          <div className="space-y-3">
            {splits.map((s) => (
              <div key={s.name} className="glass-tile glass-tile-hover p-3.5 flex items-start gap-3">
                <span className={`w-2.5 h-2.5 rounded-full ${s.dot} mt-1.5 shrink-0`} />
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-xs font-bold text-text-primary">{s.name}</span>
                    <span className={`badge-soft ${s.badge}`}>{s.range}</span>
                  </div>
                  <div className="flex items-end justify-between gap-2 mt-1.5">
                    <p className="text-[10.5px] text-text-secondary leading-normal">Urutan waktu kronologis</p>
                    <span className="metric-number text-sm font-extrabold text-text-primary">
                      {s.count} hari
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="pt-3 border-t border-line/10 grid grid-cols-3 gap-2 text-center">
            <div>
              <div className="metric-number text-lg font-extrabold text-emerald-700 dark:text-emerald-400">
                {pct(stats?.akurasi_testing, '56,2%')}
              </div>
              <div className="text-[9px] font-bold uppercase tracking-wider text-text-muted">Akurasi</div>
            </div>
            <div>
              <div className="metric-number text-lg font-extrabold text-amber-700 dark:text-amber-400">
                {value('rmse_testing', 2.903)}
              </div>
              <div className="text-[9px] font-bold uppercase tracking-wider text-text-muted">RMSE</div>
            </div>
            <div>
              <div className="metric-number text-lg font-extrabold text-text-secondary">
                {value('r2_testing', -0.118)}
              </div>
              <div className="text-[9px] font-bold uppercase tracking-wider text-text-muted">R²</div>
            </div>
          </div>

          <div className="flex gap-2.5 p-3 rounded-xl bg-amber-500/10 border border-amber-500/20">
            <AlertTriangle size={15} className="text-amber-600 shrink-0 mt-0.5" />
            <p className="text-[10px] text-amber-800 dark:text-amber-300 leading-relaxed">
              R² bernilai negatif pada testing. Model dibaca sebagai arah awal dari data 6 bulan,
              bukan prediksi jangka panjang.
            </p>
          </div>
        </div>
      </section>

      {/* ============ PIPELINE ============ */}
      <section className="liquid-glass p-6 sm:p-8 relative overflow-hidden">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3 mb-6">
          <div>
            <div className="text-[10px] font-extrabold uppercase tracking-[0.2em] text-accent-blue mb-1.5">
              Alur Sistem
            </div>
            <h2 className="text-lg sm:text-xl font-extrabold text-text-primary tracking-tight">
              Dari Data Harian ke Grafik Prediksi
            </h2>
          </div>
          <p className="text-[11px] text-text-muted max-w-xs">
            Empat tahap analisis regresi yang saling terhubung dalam satu alur kerja.
          </p>
        </div>

        <div className="relative">
          <div className="hidden lg:block absolute top-9 left-[6%] right-[6%] h-px pipeline-line" />
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5 relative">
            {PIPELINE.map((p) => {
              const Icon = p.icon;
              return (
                <button
                  key={p.step}
                  onClick={() => onNavigate && onNavigate(p.id)}
                  className="group glass-tile glass-tile-hover p-4 text-left"
                >
                  <div className="flex items-center justify-between mb-4">
                    <span className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 via-violet-500 to-cyan-500 text-white flex items-center justify-center shadow-lg shadow-indigo-500/25">
                      <Icon size={16} />
                    </span>
                    <span className="text-[10px] font-extrabold tracking-widest text-text-muted">
                      {p.step}
                    </span>
                  </div>
                  <div className="flex items-center gap-1.5 text-sm font-bold text-text-primary">
                    <span>{p.title}</span>
                    <ArrowUpRight
                      size={13}
                      className="opacity-0 -translate-x-1 group-hover:opacity-100 group-hover:translate-x-0 transition-all text-accent-blue"
                    />
                  </div>
                  <p className="text-[10.5px] text-text-secondary leading-relaxed mt-1">{p.desc}</p>
                </button>
              );
            })}
          </div>
        </div>

        <div className="mt-6 pt-5 border-t border-line/10 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
          <p className="text-[11px] text-text-secondary leading-relaxed max-w-xl">
            Dataset: <strong className="text-text-primary">183 hari</strong> ·{' '}
            <strong className="text-text-primary">{value('pembagian_data', 'Training 110 | Validasi 36 | Testing 37')}</strong>{' '}
            · prediksi resmi{' '}
            <strong className="text-text-primary">{value('prediksi_total', 5)} transaksi</strong> pada{' '}
            {value('tanggal_prediksi', '01/10/2026')}
          </p>
          <button
            onClick={() => onNavigate && onNavigate('grafik')}
            className="inline-flex items-center gap-2 text-[11px] font-bold text-accent-blue hover:gap-3 transition-all"
          >
            <span>Lihat grafik regresi</span>
            <ArrowRight size={14} />
          </button>
        </div>
      </section>
    </div>
  );
}
