import React, { useEffect, useMemo, useState } from 'react';
import {
  ComposedChart,
  LineChart,
  Line,
  BarChart,
  Bar,
  Scatter,
  Brush,
  LabelList,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceArea,
  ReferenceLine,
} from 'recharts';
import {
  Activity,
  BarChart3,
  TrendingUp,
  Target,
  Info,
  Layers,
} from 'lucide-react';
import PageHeader from '../components/PageHeader';
import { useTheme } from '../context/ThemeContext';
import { getChartTheme, tooltipStyle } from '../utils/chartTheme';
import {
  getDataHarian,
  getEvaluasiModel,
  getTrenPerEvent,
  getEventHarian,
  getPrediksi,
  getRegresiRingkasan,
} from '../services/api';

const BAGIAN = ['Training', 'Validasi', 'Testing'];
const BAGIAN_FILL = {
  Training: 'rgba(99, 102, 241, 0.07)',
  Validasi: 'rgba(245, 158, 11, 0.09)',
  Testing: 'rgba(16, 185, 129, 0.09)',
};

function fmt(value, digits = 2) {
  if (value === null || value === undefined || value === '') return '—';
  const n = Number(value);
  return Number.isNaN(n) ? '—' : n.toFixed(digits);
}

function shortModel(model = '') {
  return String(model).split(' ')[0];
}

function tickTanggal(iso) {
  const parts = String(iso).split('-');
  return parts.length === 3 ? `${parts[2]}/${parts[1]}` : iso;
}

function buildMetricData(rows, key) {
  const models = [...new Set(rows.map((r) => r.model).filter(Boolean))];
  return models.map((model) => {
    const item = { model };
    BAGIAN.forEach((bagian) => {
      const found = rows.find((r) => r.model === model && r.bagian === bagian);
      item[bagian] = found && found[key] !== null && found[key] !== undefined
        ? Number(found[key])
        : null;
    });
    return item;
  });
}

function CardShell({ icon: Icon, title, badge, desc, children, action }) {
  return (
    <section className="liquid-glass p-5 sm:p-6 space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
        <div className="flex items-start gap-3 min-w-0">
          <span className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-violet-500 text-white flex items-center justify-center shrink-0">
            <Icon size={16} />
          </span>
          <div className="min-w-0 space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-sm sm:text-base font-extrabold text-text-primary">{title}</h2>
              <span className="badge-soft badge-indigo">{badge}</span>
            </div>
            <p className="text-[10px] sm:text-[11px] text-text-secondary leading-relaxed max-w-2xl">
              {desc}
            </p>
          </div>
        </div>
        {action}
      </div>
      {children}
    </section>
  );
}

export default function VisualisasiGrafik() {
  const [data, setData] = useState({
    harian: [],
    evaluasi: [],
    tren: [],
    eventHarian: [],
    prediksi: [],
    ringkasan: null,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [series, setSeries] = useState({
    aktual: true,
    m1: true,
    b1: false,
    b2: false,
  });
  const [eventGrafik, setEventGrafik] = useState(null);
  const { isDark } = useTheme();
  const ct = getChartTheme(isDark);

  useEffect(() => {
    let alive = true;
    Promise.allSettled([
      getDataHarian(),
      getEvaluasiModel(),
      getTrenPerEvent(),
      getEventHarian(),
      getPrediksi(),
      getRegresiRingkasan(),
    ]).then((results) => {
      if (!alive) return;
      const value = (index, fallback) => (
        results[index]?.status === 'fulfilled' ? results[index].value : fallback
      );
      setData({
        harian: value(0, []) || [],
        evaluasi: value(1, []) || [],
        tren: value(2, []) || [],
        eventHarian: value(3, []) || [],
        prediksi: value(4, []) || [],
        ringkasan: value(5, null),
      });
      const gagal = results.filter((r) => r.status === 'rejected');
      if (gagal.length) {
        console.warn('[VisualisasiGrafik] Sebagian data grafik gagal dimuat:', gagal);
        setError('Sebagian data tidak dapat dimuat. Grafik yang tersedia tetap ditampilkan.');
      }
    }).finally(() => {
      if (alive) setLoading(false);
    });
    return () => { alive = false; };
  }, []);

  const axis = {
    stroke: ct.axis,
    tick: { fill: ct.tick, fontSize: 10 },
    tickLine: false,
  };
  const tooltip = tooltipStyle(ct);

  const segmen = useMemo(() => BAGIAN.map((bagian) => {
    const rows = data.harian.filter((r) => r.bagian === bagian);
    if (!rows.length) return null;
    return {
      bagian,
      x1: rows[0].tanggal.display,
      x2: rows[rows.length - 1].tanggal.display,
      jumlah: rows.length,
      persen: Math.round((rows.length / data.harian.length) * 100),
    };
  }).filter(Boolean), [data.harian]);

  const monthTicks = useMemo(() => {
    const seen = new Set();
    return data.harian.reduce((acc, row) => {
      const iso = row.tanggal.iso;
      const key = iso.slice(0, 7);
      if (!seen.has(key)) {
        seen.add(key);
        acc.push(iso);
      }
      return acc;
    }, []);
  }, [data.harian]);

  const rmseData = useMemo(() => buildMetricData(data.evaluasi, 'rmse'), [data.evaluasi]);
  const maeData = useMemo(() => buildMetricData(data.evaluasi, 'mae'), [data.evaluasi]);

  const eventRows = useMemo(() => {
    const fromTren = data.tren.filter((t) => t.event && t.event !== 'Semua Event');
    if (fromTren.length) return fromTren;
    return [...new Set(data.eventHarian.map((r) => r.event).filter((e) => e && e !== 'Semua Event'))]
      .map((event) => ({ event }));
  }, [data.tren, data.eventHarian]);

  const eventAktif = eventRows.find((e) => e.event === eventGrafik) || eventRows[0];
  const eventChartData = useMemo(
    () => data.eventHarian.filter((r) => r.event === eventAktif?.event),
    [data.eventHarian, eventAktif?.event],
  );

  const prediksiTotal = data.prediksi.find((p) => p.seri === 'Semua Event');
  const rmseValidasi = data.evaluasi.find(
    (e) => e.model === 'M1 Hari ke' && e.bagian === 'Validasi',
  )?.rmse;
  const tanggalPrediksi = String(
    data.ringkasan?.tanggal_prediksi || prediksiTotal?.tanggal?.display || '',
  ).split(' ')[0];
  const margin = rmseValidasi ? 1.96 * Number(rmseValidasi) : 0;
  const prediksiAngka = prediksiTotal?.prediksi_resmi;
  const m4TestingRows = useMemo(
    () => data.harian.filter((r) => r.bagian === 'Testing'),
    [data.harian],
  );
  const prediksiHari = Number(prediksiTotal?.hari)
    || (m4TestingRows[m4TestingRows.length - 1]?.hari || 0) + 1;

  const m4Data = useMemo(() => {
    const testing = m4TestingRows.map((r) => ({
      x: r.hari,
      label: r.tanggal.display,
      aktual: r.aktual,
      m1: r.m1,
      errorBar: null,
      errLow: null,
      errHigh: null,
    }));
    if (prediksiAngka !== undefined && tanggalPrediksi) {
      const bawah = Math.max(0, prediksiAngka - margin);
      const atas = prediksiAngka + margin;
      // Tiga titik dengan X numerik sama membentuk batang error vertikal.
      testing.push(
        {
          x: prediksiHari,
          label: tanggalPrediksi,
          prediksi: null,
          errorBar: bawah,
          errLow: bawah,
          errHigh: null,
        },
        {
          x: prediksiHari,
          label: tanggalPrediksi,
          prediksi: prediksiAngka,
          errorBar: prediksiAngka,
          errLow: null,
          errHigh: null,
        },
        {
          x: prediksiHari,
          label: tanggalPrediksi,
          prediksi: null,
          errorBar: atas,
          errLow: null,
          errHigh: atas,
        },
      );
    }
    return testing;
  }, [m4TestingRows, prediksiAngka, tanggalPrediksi, margin, prediksiHari]);

  const m4LabelMap = useMemo(
    () => Object.fromEntries(m4Data.map((r) => [r.x, r.label])),
    [m4Data],
  );
  const m4Ticks = useMemo(() => {
    const ticks = m4TestingRows
      .filter((r, i) => i % 5 === 0 || i === m4TestingRows.length - 1)
      .map((r) => r.hari);
    return [...new Set([...ticks, prediksiHari])];
  }, [m4TestingRows, prediksiHari]);

  const m1Lines = [
    { key: 'aktual', name: 'Aktual', color: ct.tickStrong, width: 1.2 },
    { key: 'm1', name: 'M1 Hari ke', color: ct.palette[0], width: 2.2 },
    { key: 'b1', name: 'B1 Rata-rata', color: ct.palette[1], width: 1.4, dash: '5 4' },
    { key: 'b2', name: 'B2 Minggu lalu', color: ct.palette[2], width: 1.4, dash: '2 4' },
  ];

  const toggleSeries = (key) => {
    setSeries((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  return (
    <div className="space-y-8">
      <PageHeader
        chapter="Visualisasi · Grafik Regresi"
        kicker="M1 sampai M4 · Direct Render"
        title="Visualisasi Grafik"
        description="Grafik regresi dirender langsung dari data Excel hasil analisis pemodelan di aplikasi. Arahkan kursor untuk melihat nilai, geser brush untuk zoom, dan pilih seri yang ingin ditampilkan."
      />

      {error && (
        <div className="liquid-glass px-5 py-3 flex items-start gap-2.5 text-[11px] text-amber-600 dark:text-amber-300">
          <Info size={14} className="shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <div className="liquid-glass p-10 text-center text-xs text-text-secondary">
          Menyiapkan grafik dari buku kerja regresi…
        </div>
      ) : (
        <>
          {/* =============================== M1 =============================== */}
          <CardShell
            icon={Activity}
            title="M1 — Aktual vs Prediksi Harian"
            badge="Prediksi Harian"
            desc="Perbandingan transaksi aktual dengan model M1 (hari ke), serta pembanding B1 (rata-rata training) dan B2 (hari yang sama minggu lalu) selama 183 hari."
            action={(
              <div className="flex flex-wrap gap-1.5">
                {m1Lines.map((line) => (
                  <button
                    key={line.key}
                    onClick={() => toggleSeries(line.key)}
                    className={`px-2.5 py-1 rounded-lg text-[10px] font-bold border transition-all ${
                      series[line.key]
                        ? 'border-transparent text-white shadow-sm'
                        : 'border-line/20 text-text-secondary hover:text-text-primary'
                    }`}
                    style={series[line.key] ? { backgroundColor: line.color } : undefined}
                  >
                    {line.name}
                  </button>
                ))}
              </div>
            )}
          >
            <div className="h-[360px]">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data.harian} margin={{ top: 14, right: 14, left: -14, bottom: 4 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} vertical={false} />
                  {segmen.map((s) => (
                    <ReferenceArea
                      key={s.bagian}
                      x1={s.x1}
                      x2={s.x2}
                      fill={BAGIAN_FILL[s.bagian]}
                      label={{
                        value: `${s.bagian} · ${s.jumlah} hari`,
                        position: 'insideTop',
                        fill: ct.tick,
                        fontSize: 9,
                      }}
                    />
                  ))}
                  <XAxis
                    dataKey="tanggal.display"
                    {...axis}
                    interval="preserveStartEnd"
                    minTickGap={34}
                  />
                  <YAxis {...axis} allowDecimals={false} width={42} />
                  <Tooltip
                    contentStyle={tooltip}
                    formatter={(v, name) => [fmt(v, 3), name]}
                    labelFormatter={(label) => `Tanggal ${label}`}
                  />
                  {m1Lines.map((line) => (
                    <Line
                      key={line.key}
                      type="monotone"
                      dataKey={line.key}
                      name={line.name}
                      stroke={line.color}
                      strokeWidth={line.width}
                      strokeDasharray={line.dash}
                      dot={false}
                      connectNulls={false}
                      hide={!series[line.key]}
                      isAnimationActive={false}
                    />
                  ))}
                  <Brush
                    dataKey="tanggal.display"
                    height={22}
                    stroke={ct.axis}
                    fill={isDark ? 'rgba(15,23,42,0.55)' : 'rgba(255,255,255,0.65)'}
                    travellerWidth={8}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
            <div className="flex flex-wrap gap-2">
              {segmen.map((s) => (
                <span key={s.bagian} className="badge-soft text-[10px]">
                  <span
                    className="inline-block w-2 h-2 rounded-full mr-1.5"
                    style={{ background: BAGIAN_FILL[s.bagian].replace('0.0', '0.9') }}
                  />
                  {s.bagian}: {s.jumlah} hari ({s.persen}%)
                </span>
              ))}
            </div>
          </CardShell>

          {/* =============================== M2 =============================== */}
          <CardShell
            icon={BarChart3}
            title="M2 — Evaluasi Model"
            badge="RMSE & MAE"
            desc="Perbandingan kesalahan prediksi M1 dan dua model pembanding pada data training, validasi, dan testing. Nilai lebih rendah lebih baik."
            action={(
              <div className="flex flex-wrap gap-2 text-[9px] font-bold text-text-secondary">
                {BAGIAN.map((bagian, i) => (
                  <span key={bagian} className="inline-flex items-center gap-1.5">
                    <span
                      className="inline-block w-2.5 h-2.5 rounded-sm"
                      style={{ background: ct.palette[i] }}
                    />
                    {bagian}
                  </span>
                ))}
              </div>
            )}
          >
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              {[
                { key: 'rmseData', label: 'RMSE', rows: rmseData },
                { key: 'maeData', label: 'MAE', rows: maeData },
              ].map((metric) => (
                <div key={metric.key} className="h-60 rounded-2xl border border-line/10 bg-white/20 dark:bg-slate-950/20 p-2">
                  <div className="text-[10px] font-extrabold uppercase tracking-widest text-text-muted px-2 pt-1">
                    {metric.label} per model
                  </div>
                  <div className="h-[205px]">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={metric.rows} margin={{ top: 18, right: 8, left: -18, bottom: 0 }} barGap={3}>
                        <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} vertical={false} />
                        <XAxis dataKey="model" tickFormatter={shortModel} {...axis} />
                        <YAxis {...axis} allowDecimals={false} width={40} />
                        <Tooltip
                          contentStyle={tooltip}
                          formatter={(v, name) => [fmt(v), name]}
                        />
                        {BAGIAN.map((bagian, i) => (
                          <Bar
                            key={bagian}
                            dataKey={bagian}
                            name={bagian}
                            fill={ct.palette[i]}
                            radius={[5, 5, 0, 0]}
                            isAnimationActive={false}
                          >
                            <LabelList
                              dataKey={bagian}
                              position="top"
                              fontSize={9}
                              fill={ct.tick}
                              formatter={(v) => fmt(v)}
                            />
                          </Bar>
                        ))}
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              ))}
            </div>
            <div className="flex items-start gap-2 rounded-xl bg-amber-500/10 px-3 py-2.5 text-[10px] text-text-secondary leading-relaxed">
              <Info size={13} className="shrink-0 mt-0.5 text-amber-500" />
              <span>
                M1 memiliki RMSE testing terendah, tetapi R² testing bernilai negatif (−0,12).
                Artinya model ini masih lebih lemah daripada sekadar memakai rata-rata; hasil dibaca sebagai arah awal, bukan ramalan presisi.
              </span>
            </div>
          </CardShell>

          {/* =============================== M3 =============================== */}
          <CardShell
            icon={TrendingUp}
            title="M3 — Tren per Event"
            badge="Grafik Besar"
            desc="Pilih satu event untuk melihat grafik besarnya. Garis harian, rata-rata 7 hari, dan garis regresi ditampilkan dalam satu area yang mudah dibaca."
            action={(
              <div className="flex flex-wrap gap-2 text-[9px] font-bold text-text-secondary">
                {[
                  { label: 'Harian', color: ct.tick },
                  { label: 'Rata-rata 7 hari', color: ct.palette[0] },
                  { label: 'Garis regresi', color: '#f59e0b' },
                ].map((item) => (
                  <span key={item.label} className="inline-flex items-center gap-1.5">
                    <span className="inline-block w-3 h-0.5" style={{ background: item.color }} />
                    {item.label}
                  </span>
                ))}
              </div>
            )}
          >
            <div className="flex flex-wrap gap-2">
              {eventRows.map((tren) => {
                const aktif = eventAktif?.event === tren.event;
                return (
                  <button
                    key={tren.event}
                    onClick={() => setEventGrafik(tren.event)}
                    className={`px-4 py-2 rounded-xl text-[11px] font-bold border transition-all ${
                      aktif
                        ? 'bg-accent-blue text-white border-transparent shadow-md'
                        : 'border-line/20 text-text-secondary hover:text-text-primary hover:border-accent-blue/40'
                    }`}
                  >
                    {tren.event}
                  </button>
                );
              })}
            </div>

            {eventAktif && (
              <div className="flex flex-wrap items-center gap-2">
                <span className="badge-soft badge-indigo text-[10px]">{eventAktif.event}</span>
                <span className="text-[10px] text-text-secondary">
                  kemiringan <strong className="text-text-primary">{fmt(eventAktif.kemiringan, 4)}</strong>/hari
                </span>
                <span className="text-[10px] text-text-secondary">
                  R² <strong className="text-text-primary">{fmt(eventAktif.r2, 2)}</strong>
                </span>
                <span className="text-[10px] text-text-secondary">
                  p Holm <strong className="text-text-primary">{fmt(eventAktif.p_value_holm, 3)}</strong>
                </span>
                <span className="badge-soft badge-emerald text-[9px]">{eventAktif.arah_tren || '—'}</span>
              </div>
            )}

            <div className="h-[420px]">
              {eventChartData.length ? (
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={eventChartData} margin={{ top: 14, right: 18, left: -12, bottom: 4 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} vertical={false} />
                    <XAxis
                      dataKey="tanggal.iso"
                      {...axis}
                      ticks={monthTicks}
                      tickFormatter={tickTanggal}
                      interval={0}
                    />
                    <YAxis {...axis} allowDecimals={false} width={44} domain={[0, 'auto']} />
                    <Tooltip
                      contentStyle={tooltip}
                      formatter={(v, name) => [fmt(v, 3), name]}
                      labelFormatter={(label) => tickTanggal(label)}
                    />
                    <Line
                      dataKey="aktual"
                      name="Harian"
                      stroke={ct.tick}
                      strokeWidth={1.2}
                      dot={false}
                      isAnimationActive={false}
                    />
                    <Line
                      dataKey="rata7"
                      name="Rata-rata 7 hari"
                      stroke={ct.palette[0]}
                      strokeWidth={2.2}
                      dot={false}
                      isAnimationActive={false}
                    />
                    <Line
                      dataKey="regresi"
                      name="Garis regresi"
                      stroke="#f59e0b"
                      strokeWidth={2}
                      strokeDasharray="6 5"
                      dot={false}
                      isAnimationActive={false}
                    />
                    <Brush
                      dataKey="tanggal.iso"
                      height={24}
                      stroke={ct.axis}
                      fill={isDark ? 'rgba(15,23,42,0.55)' : 'rgba(255,255,255,0.65)'}
                      travellerWidth={8}
                      tickFormatter={tickTanggal}
                    />
                  </LineChart>
                </ResponsiveContainer>
              ) : (
                <div className="h-full flex items-center justify-center text-xs text-text-muted">
                  Data tren tidak tersedia.
                </div>
              )}
            </div>

            <div className="flex items-start gap-2 rounded-xl bg-amber-500/10 px-3 py-2.5 text-[10px] text-text-secondary leading-relaxed">
              <Info size={13} className="shrink-0 mt-0.5 text-amber-500" />
              <span>
                {eventAktif?.event === 'Perayaan'
                  ? 'Perayaan merupakan campuran 17 Agustusan dan kegiatan organisasi/komunitas; polanya tidak seragam sehingga garis lurus kurang cocok.'
                  : 'Geser brush di bawah grafik untuk zoom per periode. Garis regresi dibaca sebagai arah tren, bukan prediksi harian yang presisi.'}
              </span>
            </div>
          </CardShell>

          {/* =============================== M4 =============================== */}
          <CardShell
            icon={Target}
            title="M4 — Fokus Testing & Prediksi 01/10/2026"
            badge="Walk-forward"
            desc="Bagian testing diperbesar, dengan titik prediksi resmi satu hari berikutnya dan rentang ketidakpastian ±1,96 × RMSE validasi."
            action={(
              <div className="text-right">
                <div className="text-[9px] font-extrabold uppercase tracking-widest text-text-muted">Prediksi resmi</div>
                <div className="text-xl font-black text-amber-500">{fmt(prediksiAngka, 0)} transaksi</div>
              </div>
            )}
          >
            <div className="h-[340px]">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart data={m4Data} margin={{ top: 22, right: 18, left: -14, bottom: 4 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} vertical={false} />
                  <ReferenceArea
                    x1={m4Data[0]?.x}
                    x2={m4TestingRows[m4TestingRows.length - 1]?.hari}
                    fill="rgba(16,185,129,0.08)"
                    label={{ value: 'Testing · 37 hari', position: 'insideTop', fill: ct.tick, fontSize: 9 }}
                  />
                  <XAxis
                    dataKey="x"
                    type="number"
                    domain={['dataMin', 'dataMax']}
                    ticks={m4Ticks}
                    tickFormatter={(v) => m4LabelMap[v] || v}
                    allowDuplicatedCategory={false}
                    {...axis}
                  />
                  <YAxis {...axis} allowDecimals={false} width={42} domain={[0, 'auto']} />
                  <Tooltip
                    contentStyle={tooltip}
                    formatter={(v, name) => (
                      ['errorBar', 'errLow', 'errHigh'].includes(name)
                        ? null
                        : [fmt(v, 2), name]
                    )}
                    labelFormatter={(label) => `Tanggal ${m4LabelMap[label] || label}`}
                  />
                  {tanggalPrediksi && (
                    <ReferenceLine
                      x={prediksiHari}
                      stroke="#f59e0b"
                      strokeDasharray="4 4"
                      label={{ value: `Prediksi ${tanggalPrediksi}`, position: 'top', fill: '#f59e0b', fontSize: 10 }}
                    />
                  )}
                  <Line
                    type="monotone"
                    dataKey="aktual"
                    name="Aktual (testing)"
                    stroke={ct.tickStrong}
                    strokeWidth={1.4}
                    dot={{ r: 2.6, fill: ct.tickStrong, strokeWidth: 0 }}
                    connectNulls={false}
                    isAnimationActive={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="m1"
                    name="M1 (testing)"
                    stroke={ct.palette[0]}
                    strokeWidth={1.8}
                    dot={{ r: 2.6, fill: ct.palette[0], strokeWidth: 0 }}
                    connectNulls={false}
                    isAnimationActive={false}
                  />
                  <Line
                    dataKey="errorBar"
                    name="Rentang error"
                    stroke="#f59e0b"
                    strokeWidth={1.6}
                    dot={false}
                    connectNulls={false}
                    isAnimationActive={false}
                  />
                  <Line
                    dataKey="errLow"
                    name="Batas bawah"
                    stroke="none"
                    dot={{ r: 2.5, fill: '#f59e0b', strokeWidth: 0 }}
                    connectNulls={false}
                    isAnimationActive={false}
                  />
                  <Line
                    dataKey="errHigh"
                    name="Batas atas"
                    stroke="none"
                    dot={{ r: 2.5, fill: '#f59e0b', strokeWidth: 0 }}
                    connectNulls={false}
                    isAnimationActive={false}
                  />
                  <Scatter
                    name="Prediksi resmi"
                    dataKey="prediksi"
                    fill="#f59e0b"
                    shape="star"
                    isAnimationActive={false}
                  />
                </ComposedChart>
              </ResponsiveContainer>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div className="rounded-xl bg-white/30 dark:bg-slate-950/25 p-3">
                <div className="text-[9px] font-extrabold uppercase tracking-widest text-text-muted">RMSE validasi</div>
                <div className="text-sm font-extrabold text-text-primary">{fmt(rmseValidasi)}</div>
              </div>
              <div className="rounded-xl bg-white/30 dark:bg-slate-950/25 p-3">
                <div className="text-[9px] font-extrabold uppercase tracking-widest text-text-muted">Rentang ±1,96 RMSE</div>
                <div className="text-sm font-extrabold text-text-primary">± {fmt(margin)} transaksi</div>
              </div>
              <div className="rounded-xl bg-white/30 dark:bg-slate-950/25 p-3">
                <div className="text-[9px] font-extrabold uppercase tracking-widest text-text-muted">Bawah dibatasi</div>
                <div className="text-sm font-extrabold text-text-primary">0 transaksi</div>
              </div>
            </div>
            <div className="flex flex-wrap gap-2">
              {data.prediksi.filter((p) => p.seri !== 'Semua Event').map((p) => (
                <span key={p.seri} className="badge-soft text-[10px]">
                  {p.seri}: <strong className="text-text-primary ml-1">{p.prediksi_resmi}</strong>
                </span>
              ))}
            </div>
            <div className="flex items-start gap-2 rounded-xl bg-rose-500/10 px-3 py-2.5 text-[10px] text-text-secondary leading-relaxed">
              <Layers size={13} className="shrink-0 mt-0.5 text-rose-500" />
              <span>
                {data.ringkasan?.keterbatasan || 'Model harian lemah: R² testing negatif, data hanya 6 bulan, dan prediksi Perayaan tidak andal.'}
              </span>
            </div>
          </CardShell>
        </>
      )}
    </div>
  );
}
