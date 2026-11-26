import React, { useEffect, useState } from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Cell,
} from 'recharts';
import { AlertTriangle, CheckCircle2, Activity, Target, Sigma } from 'lucide-react';
import PageHeader from '../components/PageHeader';
import { useTheme } from '../context/ThemeContext';
import { getChartTheme, tooltipStyle } from '../utils/chartTheme';
import { getEvaluasiModel, getEvaluasiPerEvent, getWalkForward } from '../services/api';

const fmt = (v, d = 3) => (v == null ? '—' : Number(v).toLocaleString('id-ID', { minimumFractionDigits: d, maximumFractionDigits: d }));
const pct = (v) => (v == null ? '—' : `${(Number(v) * 100).toFixed(1)}%`);

export default function EvaluasiModel() {
  const [evaluasi, setEvaluasi] = useState([]);
  const [perEvent, setPerEvent] = useState([]);
  const [walk, setWalk] = useState([]);
  const [loading, setLoading] = useState(true);
  const { isDark } = useTheme();
  const ct = getChartTheme(isDark);

  useEffect(() => {
    Promise.all([getEvaluasiModel(), getEvaluasiPerEvent(), getWalkForward()])
      .then(([e, p, w]) => {
        setEvaluasi(e || []);
        setPerEvent(p || []);
        setWalk(w || []);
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
        <span className="text-xs font-medium text-text-secondary">Memuat hasil evaluasi...</span>
      </div>
    );
  }

  const m1 = evaluasi.filter((e) => e.model === 'M1 Hari ke');
  const testing = m1.find((e) => e.bagian === 'Testing') || {};
  const validasi = m1.find((e) => e.bagian === 'Validasi') || {};
  const training = m1.find((e) => e.bagian === 'Training') || {};

  const chartData = ['Training', 'Validasi', 'Testing'].map((bagian) => {
    const row = {};
    ['M1 Hari ke', 'B1 Rata-rata training', 'B2 Hari sama minggu lalu'].forEach((model) => {
      const found = evaluasi.find((e) => e.model === model && e.bagian === bagian);
      const key = model === 'M1 Hari ke' ? 'M1' : model === 'B1 Rata-rata training' ? 'B1' : 'B2';
      row[key] = found ? Number(found.rmse) : 0;
    });
    row.bagian = bagian;
    return row;
  });

  const cards = [
    { label: 'RMSE Testing M1', value: fmt(testing.rmse, 3), caption: 'Lebih baik dari B1 & B2', icon: Activity, tone: 'text-emerald-600 dark:text-emerald-400' },
    { label: 'R² Testing', value: fmt(testing.r2, 3), caption: 'Negatif → di bawah rata-rata', icon: Sigma, tone: 'text-rose-600 dark:text-rose-400' },
    { label: 'Akurasi 1-WAPE', value: pct(testing.akurasi_1_wape), caption: 'Bagian testing', icon: Target, tone: 'text-amber-600 dark:text-amber-400' },
    { label: 'RMSE Walk-Forward', value: fmt(walk.find((w) => w.seri === 'Semua Event')?.rmse, 3), caption: '37 hari prediksi bertahap', icon: CheckCircle2, tone: 'text-indigo-600 dark:text-indigo-400' },
  ];

  const axisProps = { stroke: ct.axis, tick: { fill: ct.tick, fontSize: 11 }, tickLine: false };

  return (
    <div className="space-y-8">
      <PageHeader
        chapter="Bab V · Evaluasi"
        kicker="Metrik Regresi"
        title="Evaluasi Model"
        description="Kinerja model diukur dengan MSE, RMSE, MAE, R², dan akurasi 1-WAPE pada tiga bagian data yang berurutan."
      />

      <section className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        {cards.map((c) => {
          const Icon = c.icon;
          return (
            <div key={c.label} className="liquid-glass p-4 sm:p-5 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-[9px] sm:text-[10px] font-extrabold uppercase tracking-wider text-text-muted">{c.label}</span>
                <Icon size={16} className={c.tone} />
              </div>
              <div className={`metric-number text-2xl sm:text-3xl font-extrabold ${c.tone}`}>{c.value}</div>
              <div className="text-[10px] text-text-secondary">{c.caption}</div>
            </div>
          );
        })}
      </section>

      <section className="liquid-glass p-5 sm:p-7 space-y-4">
        <div className="flex items-center gap-2.5">
          <span className="w-2 h-2 rounded-full bg-accent-blue" />
          <h2 className="text-sm font-extrabold text-text-primary">Perbandingan RMSE Model</h2>
        </div>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ top: 8, right: 10, left: -16, bottom: 4 }}>
              <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} vertical={false} />
              <XAxis dataKey="bagian" {...axisProps} />
              <YAxis {...axisProps} />
              <Tooltip contentStyle={tooltipStyle(ct)} cursor={{ fill: 'rgba(99,102,241,0.06)' }} />
              <Legend wrapperStyle={{ fontSize: 11, color: ct.legend }} />
              <Bar dataKey="M1" name="M1 Hari ke" fill="#5b6cff" radius={[6, 6, 0, 0]} maxBarSize={40} />
              <Bar dataKey="B1" name="B1 Rata-rata" fill="#a855f7" radius={[6, 6, 0, 0]} maxBarSize={40} />
              <Bar dataKey="B2" name="B2 Minggu lalu" fill="#f59e0b" radius={[6, 6, 0, 0]} maxBarSize={40} />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <p className="text-[10px] text-text-secondary leading-relaxed">
          M1 memiliki RMSE paling rendah pada data validasi (3,724) dan testing (2,903). Selisihnya memang
          tidak besar, tetapi konsisten.
        </p>
      </section>

      <section className="liquid-glass p-5 sm:p-7 space-y-4">
        <div className="flex items-center gap-2.5">
          <span className="w-2 h-2 rounded-full bg-violet-500" />
          <h2 className="text-sm font-extrabold text-text-primary">Tabel Evaluasi Model</h2>
        </div>
        <div className="table-shell">
          <table>
            <thead>
              <tr>
                <th>Model</th>
                <th>Bagian</th>
                <th className="text-right">Hari</th>
                <th className="text-right">MSE</th>
                <th className="text-right">RMSE</th>
                <th className="text-right">MAE</th>
                <th className="text-right">R²</th>
                <th className="text-right">1-WAPE</th>
              </tr>
            </thead>
            <tbody>
              {evaluasi.map((e, i) => (
                <tr key={`${e.model}-${e.bagian}-${i}`} className={e.model === 'M1 Hari ke' ? 'bg-indigo-500/5' : ''}>
                  <td className="font-semibold text-text-primary">{e.model}</td>
                  <td>{e.bagian}</td>
                  <td className="text-right metric-number">{e.jumlah_hari}</td>
                  <td className="text-right metric-number">{fmt(e.mse)}</td>
                  <td className="text-right metric-number font-bold">{fmt(e.rmse)}</td>
                  <td className="text-right metric-number">{fmt(e.mae)}</td>
                  <td className={`text-right metric-number ${e.r2 < 0 ? 'text-rose-600 dark:text-rose-400' : ''}`}>{fmt(e.r2)}</td>
                  <td className="text-right metric-number">{pct(e.akurasi_1_wape)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="liquid-glass p-5 sm:p-7 space-y-4">
          <div className="flex items-center gap-2.5">
            <span className="w-2 h-2 rounded-full bg-emerald-500" />
            <h2 className="text-sm font-extrabold text-text-primary">Walk-Forward Testing</h2>
          </div>
          <div className="table-shell">
            <table>
              <thead>
                <tr>
                  <th>Seri</th>
                  <th className="text-right">RMSE</th>
                  <th className="text-right">R²</th>
                  <th className="text-right">1-WAPE</th>
                </tr>
              </thead>
              <tbody>
                {walk.map((w) => (
                  <tr key={w.seri}>
                    <td className="font-semibold text-text-primary">{w.seri}</td>
                    <td className="text-right metric-number">{fmt(w.rmse)}</td>
                    <td className={`text-right metric-number ${w.r2 < 0 ? 'text-rose-600 dark:text-rose-400' : ''}`}>{fmt(w.r2)}</td>
                    <td className="text-right metric-number">{pct(w.akurasi_1_wape)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="text-[10px] text-text-secondary leading-relaxed">
            Setiap hari pada bagian testing diprediksi hanya dari hari-hari sebelumnya. Akurasi 1-WAPE
            Semua Event sebesar {pct(walk.find((w) => w.seri === 'Semua Event')?.akurasi_1_wape)}.
          </p>
        </div>

        <div className="liquid-glass p-5 sm:p-7 space-y-4">
          <div className="flex items-center gap-2.5">
            <AlertTriangle size={16} className="text-amber-500" />
            <h2 className="text-sm font-extrabold text-text-primary">Keterbatasan Model</h2>
          </div>
          <ul className="text-[11px] text-text-secondary space-y-2.5 leading-relaxed">
            {[
              'R² testing bernilai negatif (-0,118), sehingga model tidak lebih baik dari rata-rata.',
              'Data hanya mencakup 6 bulan, sehingga tren jangka panjang belum dapat disimpulkan.',
              'Prediksi event Perayaan tidak andal karena campuran Agustusan dan kegiatan komunitas.',
              'p-value tren harian cenderung optimistis karena banyak hari bernilai 0/1 dan pola akhir pekan.',
            ].map((item) => (
              <li key={item} className="flex gap-2.5">
                <span className="mt-1.5 w-1 h-1 rounded-full bg-amber-500 shrink-0" />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
      </section>

      <section className="liquid-glass p-5 sm:p-7 space-y-4">
        <div className="flex items-center gap-2.5">
          <span className="w-2 h-2 rounded-full bg-cyan-500" />
          <h2 className="text-sm font-extrabold text-text-primary">Evaluasi per Event</h2>
        </div>
        <div className="table-shell">
          <table>
            <thead>
              <tr>
                <th>Event</th>
                <th>Bagian</th>
                <th className="text-right">RMSE</th>
                <th className="text-right">MAE</th>
                <th className="text-right">R²</th>
                <th className="text-right">1-WAPE</th>
              </tr>
            </thead>
            <tbody>
              {perEvent.map((e, i) => (
                <tr key={`${e.seri}-${e.bagian}-${i}`}>
                  <td className="font-semibold text-text-primary">{e.seri}</td>
                  <td>{e.bagian}</td>
                  <td className="text-right metric-number">{fmt(e.rmse)}</td>
                  <td className="text-right metric-number">{fmt(e.mae)}</td>
                  <td className={`text-right metric-number ${e.r2 < 0 ? 'text-rose-600 dark:text-rose-400' : ''}`}>{fmt(e.r2)}</td>
                  <td className="text-right metric-number">{pct(e.akurasi_1_wape)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
