import React, { useEffect, useState } from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts';
import { Target, CalendarDays, Info, ArrowRight, AlertTriangle, Sigma } from 'lucide-react';
import PageHeader from '../components/PageHeader';
import { useTheme } from '../context/ThemeContext';
import { getChartTheme, tooltipStyle } from '../utils/chartTheme';
import { getPrediksi, getRegresiRingkasan } from '../services/api';

export default function Prediksi({ onNavigate }) {
  const [prediksi, setPrediksi] = useState([]);
  const [ringkasan, setRingkasan] = useState(null);
  const [loading, setLoading] = useState(true);
  const { isDark } = useTheme();
  const ct = getChartTheme(isDark);

  useEffect(() => {
    Promise.all([getPrediksi(), getRegresiRingkasan()])
      .then(([p, r]) => {
        setPrediksi(p || []);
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
        <span className="text-xs font-medium text-text-secondary">Memuat hasil prediksi...</span>
      </div>
    );
  }

  const total = prediksi.find((p) => p.seri === 'Semua Event') || {};
  const events = prediksi.filter((p) => p.seri !== 'Semua Event');
  const chartData = events.map((p) => ({
    event: p.seri,
    prediksi: p.prediksi_resmi,
    mentah: Number((p.seluruh_data ?? 0).toFixed(2)),
  }));
  const hitung = ringkasan?.perhitungan || null;
  const fmt = (v, d = 6) =>
    v == null
      ? '—'
      : Number(v).toLocaleString('id-ID', { minimumFractionDigits: d, maximumFractionDigits: d });
  const id = (teks) => (teks || '').replace(/\./g, ',');

  const axisProps = { stroke: ct.axis, tick: { fill: ct.tick, fontSize: 11 }, tickLine: false };

  return (
    <div className="space-y-8">
      <PageHeader
        chapter="Bagian A · Prediksi"
        kicker="Satu Hari ke Depan"
        title="Prediksi Penyewaan"
        description="Prediksi jumlah transaksi untuk 1 Oktober 2026 menggunakan model yang dilatih ulang pada seluruh 183 hari data."
      />

      <section className="liquid-glass p-6 sm:p-8 relative overflow-hidden">
        <div className="hero-glow right-0 top-0 w-72 h-72 opacity-60" />
        <div className="relative grid grid-cols-1 lg:grid-cols-3 gap-6 items-center">
          <div className="lg:col-span-2 space-y-4">
            <div className="flex items-center gap-2.5">
              <CalendarDays size={18} className="text-accent-blue" />
              <span className="text-[10px] font-extrabold uppercase tracking-[0.18em] text-accent-blue">
                Tanggal Prediksi
              </span>
            </div>
            <div className="text-3xl sm:text-4xl font-extrabold text-text-primary tracking-tight">
              {ringkasan?.tanggal_prediksi || '01/10/2026 (Kamis)'}
            </div>
            <p className="text-xs text-text-secondary leading-relaxed max-w-xl">
              Sesuai proposal, model hanya memprediksi satu hari ke depan. Angka resmi adalah pembulatan
              dari model yang memakai seluruh data, bukan model training saja.
            </p>
          </div>

          <div className="p-6 rounded-3xl glass-tile text-center space-y-2">
            <div className="inline-flex items-center gap-2 text-[10px] font-extrabold uppercase tracking-[0.16em] text-text-muted">
              <Target size={14} /> Total Prediksi
            </div>
            <div className="metric-number text-6xl font-extrabold text-gradient">{total.prediksi_resmi ?? 5}</div>
            <div className="text-[10px] text-text-secondary">transaksi</div>
            <div className="pt-3 border-t border-line/10 text-[10px] text-text-secondary">
              Nilai mentah {total.seluruh_data != null ? Number(total.seluruh_data).toFixed(3) : '5,287'}
            </div>
          </div>
        </div>
      </section>

      {hitung && (
        <section className="liquid-glass p-5 sm:p-7 space-y-5">
          <div className="flex items-center gap-2.5 flex-wrap">
            <Sigma size={16} className="text-accent-blue" />
            <h2 className="text-sm font-extrabold text-text-primary">
              Cara angka {total.prediksi_resmi ?? hitung.pembulatan} dihitung
            </h2>
            <span className="ml-auto text-[9px] font-bold uppercase tracking-[0.12em] text-text-muted">
              dihitung ulang dari Excel saat aplikasi dibuka
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div className="glass-tile p-4 space-y-1.5">
              <div className="text-[9px] font-extrabold uppercase tracking-[0.12em] text-text-muted">
                Langkah 1 · Urutan hari
              </div>
              <div className="metric-number text-xl font-extrabold text-text-primary">
                {fmt(hitung.hari_terakhir, 0)} → {fmt(hitung.hari, 0)}
              </div>
              <p className="text-[10px] text-text-secondary leading-relaxed">
                Data terakhir hari ke-{hitung.hari_terakhir}, jadi besok hari ke-{hitung.hari}.
              </p>
            </div>
            <div className="glass-tile p-4 space-y-1.5">
              <div className="text-[9px] font-extrabold uppercase tracking-[0.12em] text-text-muted">
                Langkah 2 · Koefisien OLS
              </div>
              <div className="metric-number text-sm font-extrabold text-gradient break-words">
                a = {fmt(hitung.intercept, 6)} · b = {fmt(hitung.slope, 8)}
              </div>
              <p className="text-[10px] text-text-secondary leading-relaxed">
              Intercept dan kemiringan garis dari 183 hari data.
              </p>
            </div>
            <div className="glass-tile p-4 space-y-1.5">
              <div className="text-[9px] font-extrabold uppercase tracking-[0.12em] text-text-muted">
                Langkah 3 · Hasil
              </div>
              <div className="metric-number text-xl font-extrabold text-gradient">
                {fmt(hitung.mentah, 6)} → {hitung.pembulatan}
              </div>
              <p className="text-[10px] text-text-secondary leading-relaxed">
                Nilai mentah dibulatkan jadi jumlah transaksi.
              </p>
            </div>
          </div>

          <div className="rounded-2xl p-4 sm:p-5 bg-gradient-to-br from-indigo-500/[0.08] via-violet-500/[0.06] to-cyan-500/[0.08] border border-indigo-500/20 space-y-2">
            <div className="text-[9px] font-extrabold uppercase tracking-[0.14em] text-accent-blue">
              Rumus dan substitusi
            </div>
            <div className="metric-number text-sm sm:text-base font-extrabold text-text-primary break-words">
              {id(hitung.rumus)}
            </div>
            <div className="metric-number text-sm sm:text-base font-bold text-gradient break-words">
              = {id(hitung.substitusi)} → dibulatkan <span className="text-xl">{hitung.pembulatan}</span> transaksi
            </div>
          </div>

          <p className="text-[10px] text-text-secondary leading-relaxed flex gap-2">
            <Info size={14} className="shrink-0 mt-0.5 text-accent-blue" />
            Pembanding: model training saja memberi {fmt(total.training, 4)} transaksi →{' '}
            {total.pembulatan_training ?? '—'}. Angka resmi memakai model yang dilatih ulang pada seluruh
            183 hari, sesuai proposal.
          </p>
        </section>
      )}

      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 liquid-glass p-5 sm:p-7 space-y-4">
          <div className="flex items-center gap-2.5">
            <span className="w-2 h-2 rounded-full bg-accent-blue" />
            <h2 className="text-sm font-extrabold text-text-primary">Prediksi per Event</h2>
          </div>
          <div className="table-shell">
            <table>
              <thead>
                <tr>
                  <th>Event</th>
                  <th className="text-right">Nilai mentah</th>
                  <th className="text-right">Training</th>
                  <th className="text-right">Prediksi Resmi</th>
                </tr>
              </thead>
              <tbody>
                <tr className="bg-indigo-500/5">
                  <td className="font-extrabold text-text-primary">Semua Event</td>
                  <td className="text-right metric-number">{total.seluruh_data != null ? Number(total.seluruh_data).toFixed(3) : '—'}</td>
                  <td className="text-right metric-number">{total.pembulatan_training ?? '—'}</td>
                  <td className="text-right metric-number font-extrabold text-accent-blue">{total.prediksi_resmi ?? '—'}</td>
                </tr>
                {events.map((p) => (
                  <tr key={p.seri}>
                    <td className="font-semibold text-text-primary">{p.seri}</td>
                    <td className="text-right metric-number">{p.seluruh_data != null ? Number(p.seluruh_data).toFixed(3) : '—'}</td>
                    <td className="text-right metric-number">{p.pembulatan_training ?? '—'}</td>
                    <td className="text-right metric-number font-bold">{p.prediksi_resmi ?? '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="text-[10px] text-text-secondary leading-relaxed flex gap-2">
            <Info size={14} className="shrink-0 mt-0.5 text-accent-blue" />
            Prediksi resmi per event: Pendidikan 2, Profesional 1, Perayaan 0, Keluarga 1, Kreatif 1.
            Jumlah kelima event sama dengan total 5 transaksi.
          </p>
        </div>

        <div className="lg:col-span-5 liquid-glass p-5 sm:p-7 space-y-4">
          <div className="flex items-center gap-2.5">
            <span className="w-2 h-2 rounded-full bg-violet-500" />
            <h2 className="text-sm font-extrabold text-text-primary">Visual Prediksi per Event</h2>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 8, right: 8, left: -20, bottom: 4 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} vertical={false} />
                <XAxis dataKey="event" {...axisProps} />
                <YAxis {...axisProps} allowDecimals={false} />
                <Tooltip contentStyle={tooltipStyle(ct)} cursor={{ fill: 'rgba(99,102,241,0.06)' }} />
                <Bar dataKey="prediksi" name="Prediksi resmi" radius={[8, 8, 0, 0]} maxBarSize={48}>
                  {chartData.map((_, i) => (
                    <Cell key={i} fill={ct.palette[i % ct.palette.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="text-[10px] text-text-secondary leading-relaxed">
            Event Perayaan diprediksi 0 transaksi karena trennya datar dan tidak andal. Angka ini bukan
            berarti tidak ada penyewaan, melainkan model tidak menangkap pola event tersebut.
          </p>
        </div>
      </section>

      <section className="liquid-glass p-5 sm:p-7 space-y-4">
        <div className="flex items-center gap-2.5">
          <AlertTriangle size={16} className="text-amber-500" />
          <h2 className="text-sm font-extrabold text-text-primary">Catatan Penggunaan Hasil</h2>
        </div>
        <p className="text-[11px] text-text-secondary leading-relaxed">
          {ringkasan?.keterbatasan ||
            'Model harian lemah: R² testing total -0,12, akurasi 1-WAPE testing 56%. Hasil dibaca sebagai arah awal dari data 6 bulan. Prediksi Perayaan tidak andal.'}
        </p>
        <div className="flex flex-col sm:flex-row gap-3 pt-2">
          <button
            onClick={() => onNavigate && onNavigate('grafik')}
            className="liquid-btn-primary inline-flex items-center gap-2"
          >
            <span>Lihat grafik prediksi</span>
            <ArrowRight size={14} />
          </button>
          <button
            onClick={() => onNavigate && onNavigate('evaluation')}
            className="liquid-btn-secondary inline-flex items-center gap-2"
          >
            <span>Lihat evaluasi model</span>
          </button>
        </div>
      </section>
    </div>
  );
}
