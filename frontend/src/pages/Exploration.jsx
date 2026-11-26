import React, { useEffect, useMemo, useState } from 'react';
import {
  BarChart,
  Bar,
  Cell,
  LabelList,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import {
  Database,
  CalendarDays,
  TrendingUp,
  BarChart3,
  Info,
  MousePointerClick,
} from 'lucide-react';
import PageHeader from '../components/PageHeader';
import { useTheme } from '../context/ThemeContext';
import { getChartTheme, tooltipStyle } from '../utils/chartTheme';
import { getEdaRegresi, getEventHarian } from '../services/api';

const NAMA_BULAN = [
  'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
  'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember',
];
const URUTAN_HARI = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu'];

function hitungRingkasan(rows, fallback) {
  if (!rows.length) {
    return {
      monthly: fallback?.monthly ?? [],
      weekday: fallback?.weekday ?? [],
      distribution: fallback?.distribution ?? [],
      stats: fallback?.stats ?? {},
    };
  }

  const bulan = {};
  const hari = {};
  const hariPerWeekday = {};
  const distribusi = {};
  let total = 0;

  rows.forEach((r) => {
    const iso = r.tanggal?.iso || '';
    const namaBulan = NAMA_BULAN[Number(iso.slice(5, 7)) - 1] || iso;
    bulan[namaBulan] = (bulan[namaBulan] || 0) + r.aktual;
    const namaHari = r.nama_hari || URUTAN_HARI[0];
    hari[namaHari] = (hari[namaHari] || 0) + r.aktual;
    hariPerWeekday[namaHari] = (hariPerWeekday[namaHari] || 0) + 1;
    const kunci = String(r.aktual);
    distribusi[kunci] = (distribusi[kunci] || 0) + 1;
    total += r.aktual;
  });

  const urutanBulan = ['April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September'];
  const monthly = urutanBulan
    .filter((b) => bulan[b] !== undefined)
    .map((b) => ({ month: b, transactions: bulan[b] }));

  const weekday = URUTAN_HARI
    .filter((h) => hari[h] !== undefined)
    .map((day) => ({
      day,
      transactions: hari[day],
      hari: hariPerWeekday[day] || 0,
      rata_rata: hariPerWeekday[day]
        ? Number((hari[day] / hariPerWeekday[day]).toFixed(2))
        : 0,
    }));

  const distribution = Object.entries(distribusi)
    .map(([count, hariCount]) => ({ count: Number(count), hari: hariCount }))
    .sort((a, b) => a.count - b.count);

  const adaTransaksi = rows.filter((r) => r.aktual > 0);
  const teramai = weekday.reduce(
    (best, item) => (item.transactions > best.transactions ? item : best),
    { day: '—', transactions: -1 },
  );

  return {
    monthly,
    weekday,
    distribution,
    stats: {
      total_transaksi: total,
      jumlah_hari: rows.length,
      rata_rata_harian: rows.length ? Number((total / rows.length).toFixed(2)) : 0,
      rata_rata_hari_ada_transaksi: adaTransaksi.length
        ? Number((total / adaTransaksi.length).toFixed(2))
        : 0,
      hari_terbanyak: teramai.day,
    },
  };
}

export default function Exploration() {
  const [eda, setEda] = useState(null);
  const [harianEvent, setHarianEvent] = useState([]);
  const [selectedEvent, setSelectedEvent] = useState('Semua Event');
  const [focus, setFocus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { isDark } = useTheme();
  const ct = getChartTheme(isDark);

  useEffect(() => {
    let alive = true;
    Promise.allSettled([getEdaRegresi(), getEventHarian()]).then((results) => {
      if (!alive) return;
      const edaResult = results[0];
      const eventResult = results[1];
      setEda(edaResult.status === 'fulfilled' ? edaResult.value : null);
      setHarianEvent(eventResult.status === 'fulfilled' ? eventResult.value || [] : []);
      if (results.some((r) => r.status === 'rejected')) {
        setError('Sebagian data EDA tidak dapat dimuat. Grafik yang tersedia tetap ditampilkan.');
      }
    }).finally(() => {
      if (alive) setLoading(false);
    });
    return () => { alive = false; };
  }, []);

  const pilihEvent = (event) => {
    if (!event) return;
    setSelectedEvent(event);
    setFocus(null);
  };

  const eventTotals = useMemo(() => {
    if (harianEvent.length) {
      const map = new Map();
      harianEvent.forEach((r) => {
        if (r.event && r.event !== 'Semua Event') {
          map.set(r.event, (map.get(r.event) || 0) + r.aktual);
        }
      });
      return [...map.entries()].map(([event, total]) => ({ event, total }));
    }
    return (eda?.events || [])
      .filter((e) => e.event !== 'Semua Event')
      .map((e) => ({ event: e.event, total: e.total }));
  }, [harianEvent, eda]);

  const eventLabels = useMemo(
    () => (eda?.event_labels?.length
      ? eda.event_labels
      : eventTotals.filter((e) => e.event !== 'Semua Event').map((e) => e.event)),
    [eda, eventTotals],
  );

  const monthlyEvent = useMemo(() => {
    if (harianEvent.length) {
      const map = new Map();
      harianEvent.forEach((r) => {
        if (!r.event || r.event === 'Semua Event') return;
        const iso = r.tanggal?.iso || '';
        const namaBulan = NAMA_BULAN[Number(iso.slice(5, 7)) - 1] || iso;
        if (!map.has(namaBulan)) map.set(namaBulan, { month: namaBulan });
        const baris = map.get(namaBulan);
        baris[r.event] = (baris[r.event] || 0) + r.aktual;
      });
      const urutan = ['April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September'];
      return urutan.filter((b) => map.has(b)).map((b) => map.get(b));
    }
    return eda?.monthly_event || [];
  }, [harianEvent, eda]);

  const eventSeries = useMemo(
    () => (selectedEvent === 'Semua Event'
      ? eventLabels
      : eventLabels.filter((e) => e === selectedEvent)),
    [eventLabels, selectedEvent],
  );

  const infoBarang = eda?.barang || {};
  const barangMentah = selectedEvent === 'Semua Event'
    ? infoBarang.semua
    : infoBarang.per_event?.[selectedEvent];
  const barangData = useMemo(
    () => (barangMentah || []).map((b) => ({
      ...b,
      label: `${b.unit} (${b.persentase}%)`,
    })),
    [barangMentah],
  );

  const barangUnit = barangMentah?.reduce((a, b) => a + (b.unit || 0), 0) || 0;
  const barangTransaksi = selectedEvent === 'Semua Event'
    ? (infoBarang.total_transaksi || 0)
    : (eventTotals.find((e) => e.event === selectedEvent)?.total || 0);
  const barangTeratas = barangData[0];

  const ringkasan = useMemo(
    () => hitungRingkasan(
      harianEvent.length
        ? harianEvent.filter((r) => r.event === selectedEvent)
        : [],
      eda,
    ),
    [harianEvent, selectedEvent, eda],
  );

  const stats = ringkasan.stats || {};
  const monthly = ringkasan.monthly || [];
  const weekday = ringkasan.weekday || [];
  const distribusi = ringkasan.distribution || [];

  const cards = [
    {
      label: 'Total Transaksi',
      value: stats.total_transaksi ?? 0,
      caption: `${selectedEvent} · ${stats.jumlah_hari ?? 183} hari`,
      icon: Database,
      color: 'text-indigo-600 dark:text-indigo-400',
    },
    {
      label: 'Rata-rata Harian',
      value: stats.rata_rata_harian ?? 0,
      caption: `${selectedEvent} · termasuk hari kosong`,
      icon: BarChart3,
      color: 'text-violet-600 dark:text-violet-400',
    },
    {
      label: 'Rata-rata saat Ada Sewa',
      value: stats.rata_rata_hari_ada_transaksi ?? 0,
      caption: `${selectedEvent} · hari dengan transaksi`,
      icon: CalendarDays,
      color: 'text-cyan-600 dark:text-cyan-400',
    },
    {
      label: 'Hari Teramai',
      value: stats.hari_terbanyak ?? '—',
      caption: `${selectedEvent} · akumulasi tertinggi`,
      icon: TrendingUp,
      color: 'text-amber-600 dark:text-amber-400',
    },
  ];

  const axisProps = {
    stroke: ct.axis,
    tick: { fill: ct.tick, fontSize: 10 },
    tickLine: false,
  };

  const focusLabel = focus
    ? `${focus.label}: ${focus.value} transaksi${focus.hari ? ` (${focus.hari} hari)` : ''}`
    : 'Klik batang pada grafik untuk menyorot kategori.';

  const klikBar = (entry, labelKey, valueKey, hariKey) => {
    const payload = entry?.payload || entry;
    if (!payload) return;
    setFocus({
      label: payload[labelKey],
      value: payload[valueKey],
      hari: hariKey ? payload[hariKey] : null,
    });
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-32 gap-3">
        <div className="w-8 h-8 rounded-full border-2 border-accent-blue/25 border-t-accent-blue animate-spin" />
        <span className="text-xs font-medium text-text-secondary">Memuat eksplorasi data harian...</span>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <PageHeader
        chapter="Bab III · Eksplorasi Data"
        kicker="Exploratory Data Analysis · Interactive"
        title="Eksplorasi Data Harian"
        description="Agregasi 183 hari transaksi dari 1 April sampai 30 September 2026. Semua visual dirender langsung dari data dan bisa diklik untuk memfilter."
      />

      {error && (
        <div className="liquid-glass px-5 py-3 text-[11px] text-amber-600 dark:text-amber-300">
          {error}
        </div>
      )}

      {/* FILTER EVENT — SEMUA GRAFIK IKUT BERUBAH */}
      <section className="liquid-glass p-4 sm:p-5 space-y-3">
        <div className="flex items-center gap-2 text-[10px] font-extrabold uppercase tracking-[0.16em] text-text-muted">
          <MousePointerClick size={13} className="text-accent-blue" />
          Filter event · klik tombol atau batang grafik
        </div>
        <div className="flex flex-wrap gap-2">
          {['Semua Event', ...eventTotals.map((e) => e.event)].map((event) => {
            const aktif = selectedEvent === event;
            return (
              <button
                key={event}
                onClick={() => pilihEvent(event)}
                className={`px-3 py-1.5 rounded-xl text-[11px] font-bold border transition-all ${
                  aktif
                    ? 'bg-accent-blue text-white border-transparent shadow-md'
                    : 'border-line/20 text-text-secondary hover:text-text-primary hover:border-accent-blue/40'
                }`}
              >
                {event}
              </button>
            );
          })}
        </div>
        <div className="flex items-center gap-2 text-[10px] text-text-secondary">
          <Info size={12} className="shrink-0" />
          <span>
            Sedang menampilkan <strong className="text-text-primary">{selectedEvent}</strong>. {focusLabel}
          </span>
        </div>
      </section>

      <section className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        {cards.map((c) => {
          const Icon = c.icon;
          return (
            <div key={c.label} className="liquid-glass p-4 sm:p-5 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-[9px] sm:text-[10px] font-extrabold uppercase tracking-wider text-text-muted">
                  {c.label}
                </span>
                <Icon size={16} className={c.color} />
              </div>
              <div className={`metric-number text-2xl sm:text-3xl font-extrabold ${c.color}`}>{c.value}</div>
              <div className="text-[10px] text-text-secondary">{c.caption}</div>
            </div>
          );
        })}
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="liquid-glass p-5 sm:p-6 space-y-4">
          <div className="flex items-center gap-2.5">
            <span className="w-2 h-2 rounded-full bg-accent-blue" />
            <h2 className="text-sm font-extrabold text-text-primary">Transaksi per Bulan</h2>
            {focus?.label && monthly.some((m) => m.month === focus.label) && (
              <span className="badge-soft badge-indigo text-[9px]">{focus.label}</span>
            )}
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={monthly} margin={{ top: 18, right: 8, left: -18, bottom: 4 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} vertical={false} />
                <XAxis dataKey="month" {...axisProps} />
                <YAxis {...axisProps} allowDecimals={false} />
                <Tooltip
                  contentStyle={tooltipStyle(ct)}
                  cursor={{ fill: 'rgba(99,102,241,0.06)' }}
                  formatter={(v) => [v, 'Transaksi']}
                />
                <Bar
                  dataKey="transactions"
                  name="Transaksi"
                  radius={[8, 8, 0, 0]}
                  maxBarSize={44}
                  onClick={(entry) => klikBar(entry, 'month', 'transactions')}
                  style={{ cursor: 'pointer' }}
                >
                  {monthly.map((m, i) => (
                    <Cell
                      key={m.month}
                      fill={ct.palette[i % ct.palette.length]}
                      fillOpacity={!focus || focus.label === m.month ? 1 : 0.4}
                    />
                  ))}
                  <LabelList dataKey="transactions" position="top" fontSize={9} fill={ct.tick} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="text-[10px] text-text-secondary leading-relaxed">
            {selectedEvent === 'Semua Event'
              ? 'Jumlah transaksi cenderung meningkat memasuki Agustus–September, seiring kegiatan wisuda dan periode ramai.'
              : `Pola bulanan untuk ${selectedEvent}. Klik batang untuk menyorot bulan tertentu.`}
          </p>
        </div>

        <div className="liquid-glass p-5 sm:p-6 space-y-4">
          <div className="flex items-center gap-2.5">
            <span className="w-2 h-2 rounded-full bg-violet-500" />
            <h2 className="text-sm font-extrabold text-text-primary">Akumulasi per Hari Minggu</h2>
            {focus?.label && weekday.some((w) => w.day === focus.label) && (
              <span className="badge-soft badge-indigo text-[9px]">{focus.label}</span>
            )}
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={weekday} margin={{ top: 18, right: 8, left: -18, bottom: 4 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} vertical={false} />
                <XAxis dataKey="day" {...axisProps} />
                <YAxis {...axisProps} allowDecimals={false} />
                <Tooltip
                  contentStyle={tooltipStyle(ct)}
                  cursor={{ fill: 'rgba(168,85,247,0.06)' }}
                  formatter={(v) => [v, 'Transaksi']}
                />
                <Bar
                  dataKey="transactions"
                  name="Transaksi"
                  fill="#a855f7"
                  radius={[8, 8, 0, 0]}
                  maxBarSize={44}
                  onClick={(entry) => klikBar(entry, 'day', 'transactions')}
                  style={{ cursor: 'pointer' }}
                >
                  {weekday.map((w) => (
                    <Cell
                      key={w.day}
                      fill="#a855f7"
                      fillOpacity={!focus || focus.label === w.day ? 1 : 0.4}
                    />
                  ))}
                  <LabelList dataKey="transactions" position="top" fontSize={9} fill={ct.tick} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="text-[10px] text-text-secondary leading-relaxed">
            Akhir pekan, terutama Sabtu, menyumbang transaksi lebih banyak. Pola ini menjadi catatan dalam
            menafsirkan p-value tren harian.
          </p>
        </div>
      </section>

      {/* TAMBAHAN REVISI EDA — GRAFIK LAMA DIATAS TETAP DIPERTAHANKAN */}
      <section className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="liquid-glass p-5 sm:p-6 space-y-4">
          <div className="flex items-center gap-2.5">
            <span className="w-2 h-2 rounded-full bg-accent-blue" />
            <div>
              <h2 className="text-sm font-extrabold text-text-primary">Transaksi per Bulan menurut Event</h2>
              <p className="text-[9px] text-text-secondary mt-0.5">Tambahan revisi EDA · tumpukan per kategori</p>
            </div>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={monthlyEvent} margin={{ top: 18, right: 8, left: -18, bottom: 4 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} vertical={false} />
                <XAxis dataKey="month" {...axisProps} />
                <YAxis {...axisProps} allowDecimals={false} />
                <Tooltip
                  contentStyle={tooltipStyle(ct)}
                  cursor={{ fill: 'rgba(99,102,241,0.06)' }}
                  formatter={(v, name) => [v, name]}
                />
                <Legend wrapperStyle={{ fontSize: 9 }} iconSize={8} />
                {eventSeries.map((event, i) => (
                  <Bar
                    key={event}
                    dataKey={event}
                    name={event}
                    stackId="event"
                    fill={ct.palette[i % ct.palette.length]}
                    maxBarSize={44}
                    onClick={(entry) => klikBar(entry, 'month', event)}
                    style={{ cursor: 'pointer' }}
                  />
                ))}
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="text-[10px] text-text-secondary leading-relaxed">
            April–September 2026. Klik bagian batang untuk menyorot bulan; filter event di atas tetap berlaku.
          </p>
        </div>

        <div className="liquid-glass p-5 sm:p-6 space-y-4">
          <div className="flex items-center gap-2.5">
            <span className="w-2 h-2 rounded-full bg-violet-500" />
            <div>
              <h2 className="text-sm font-extrabold text-text-primary">Rata-rata Transaksi per Hari Minggu</h2>
              <p className="text-[9px] text-text-secondary mt-0.5">Tambahan revisi EDA · rata-rata 183 hari</p>
            </div>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={weekday} margin={{ top: 18, right: 8, left: -18, bottom: 4 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} vertical={false} />
                <XAxis dataKey="day" {...axisProps} />
                <YAxis {...axisProps} domain={[0, 'auto']} tickFormatter={(v) => Number(v).toFixed(1)} />
                <Tooltip
                  contentStyle={tooltipStyle(ct)}
                  cursor={{ fill: 'rgba(168,85,247,0.06)' }}
                  formatter={(v) => [Number(v).toFixed(1), 'Rata-rata transaksi']}
                />
                <Bar
                  dataKey="rata_rata"
                  name="Rata-rata transaksi"
                  fill="#a855f7"
                  radius={[8, 8, 0, 0]}
                  maxBarSize={44}
                  onClick={(entry) => klikBar(entry, 'day', 'rata_rata', 'hari')}
                  style={{ cursor: 'pointer' }}
                >
                  {weekday.map((w) => (
                    <Cell
                      key={w.day}
                      fill="#a855f7"
                      fillOpacity={!focus || focus.label === w.day ? 1 : 0.4}
                    />
                  ))}
                  <LabelList
                    dataKey="rata_rata"
                    position="top"
                    fontSize={9}
                    fill={ct.tick}
                    formatter={(v) => Number(v).toFixed(1)}
                  />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="text-[10px] text-text-secondary leading-relaxed">
            Senin 2,4 · Selasa 2,5 · Rabu 3,5 · Kamis 3,4 · Jumat 3,5 · Sabtu 6,3 · Minggu 5,5 transaksi.
          </p>
        </div>
      </section>

      {/* BARANG PALING SERING DISEWA — REVISI EDA BARU */}
      <section className="liquid-glass p-5 sm:p-6 space-y-4">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <span className="w-2 h-2 rounded-full bg-emerald-500" />
            <div>
              <h2 className="text-sm font-extrabold text-text-primary">Barang Paling Sering Disewa</h2>
              <p className="text-[9px] text-text-secondary mt-0.5">
                {selectedEvent} · {barangUnit.toLocaleString('id-ID')} unit dari{' '}
                {barangTransaksi.toLocaleString('id-ID')} transaksi
              </p>
            </div>
          </div>
          <span className="badge-soft badge-emerald text-[9px] shrink-0">10 teratas</span>
        </div>
        <div className="h-80">
          {barangData.length ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={barangData}
                layout="vertical"
                margin={{ top: 4, right: 62, left: 8, bottom: 4 }}
                barCategoryGap={8}
              >
                <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} horizontal={false} />
                <XAxis type="number" {...axisProps} />
                <YAxis type="category" dataKey="barang" {...axisProps} width={108} />
                <Tooltip
                  contentStyle={tooltipStyle(ct)}
                  cursor={{ fill: 'rgba(16,185,129,0.06)' }}
                  formatter={(v, name, item) => [
                    v,
                    `${item?.payload?.barang || ''} · ${item?.payload?.persentase ?? ''}%`,
                  ]}
                />
                <Bar
                  dataKey="unit"
                  name="Unit disewa"
                  radius={[0, 8, 8, 0]}
                  maxBarSize={22}
                  onClick={(entry) => klikBar(entry, 'barang', 'unit', 'unit')}
                  style={{ cursor: 'pointer' }}
                >
                  {barangData.map((b, i) => (
                    <Cell
                      key={b.barang}
                      fill={ct.palette[i % ct.palette.length]}
                      fillOpacity={!focus || focus.label === b.barang ? 1 : 0.4}
                    />
                  ))}
                  <LabelList dataKey="label" position="right" fontSize={9} fill={ct.tick} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-full flex items-center justify-center text-xs text-text-muted">
              Data barang tidak tersedia.
            </div>
          )}
        </div>
        <p className="text-[10px] text-text-secondary leading-relaxed">
          {barangTeratas
            ? `${barangTeratas.barang} mendominasi ${barangTeratas.persentase}% dari ${barangUnit.toLocaleString('id-ID')} unit yang disewa pada ${selectedEvent}.`
            : 'Data barang tidak tersedia.'}{' '}
          Klik batang untuk menyorot jenis barang.
        </p>
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 liquid-glass p-5 sm:p-6 space-y-4">
          <div className="flex items-center gap-2.5">
            <span className="w-2 h-2 rounded-full bg-cyan-500" />
            <h2 className="text-sm font-extrabold text-text-primary">Distribusi Transaksi Harian</h2>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={distribusi} margin={{ top: 18, right: 8, left: -18, bottom: 4 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} vertical={false} />
                <XAxis dataKey="count" {...axisProps} />
                <YAxis {...axisProps} allowDecimals={false} />
                <Tooltip
                  contentStyle={tooltipStyle(ct)}
                  cursor={{ fill: 'rgba(8,145,178,0.06)' }}
                  formatter={(v) => [v, 'Jumlah hari']}
                />
                <Bar
                  dataKey="hari"
                  name="Jumlah hari"
                  fill="#0891b2"
                  radius={[8, 8, 0, 0]}
                  maxBarSize={40}
                  onClick={(entry) => klikBar(entry, 'count', 'hari', 'hari')}
                  style={{ cursor: 'pointer' }}
                >
                  {distribusi.map((d) => (
                    <Cell
                      key={d.count}
                      fill="#0891b2"
                      fillOpacity={!focus || String(focus.label) === String(d.count) ? 1 : 0.4}
                    />
                  ))}
                  <LabelList dataKey="hari" position="top" fontSize={9} fill={ct.tick} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="text-[10px] text-text-secondary leading-relaxed">
            Klik batang untuk melihat berapa hari memiliki jumlah transaksi tertentu. Variasi harian yang
            besar membuat model linear harian memiliki keterbatasan.
          </p>
        </div>

        <div className="lg:col-span-7 liquid-glass p-5 sm:p-6 space-y-4">
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <span className="w-2 h-2 rounded-full bg-amber-500" />
              <div>
                <h2 className="text-sm font-extrabold text-text-primary">Total Transaksi per Event</h2>
                <p className="text-[9px] text-text-secondary mt-0.5">
                  Klik batang untuk memfilter seluruh grafik di halaman ini.
                </p>
              </div>
            </div>
            <span className="badge-soft badge-indigo text-[9px] shrink-0">{eventTotals.length} event</span>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={eventTotals}
                layout="vertical"
                margin={{ top: 4, right: 44, left: 8, bottom: 4 }}
                barCategoryGap={10}
              >
                <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} horizontal={false} />
                <XAxis type="number" {...axisProps} allowDecimals={false} />
                <YAxis type="category" dataKey="event" {...axisProps} width={86} />
                <Tooltip
                  contentStyle={tooltipStyle(ct)}
                  cursor={{ fill: 'rgba(245,158,11,0.06)' }}
                  formatter={(v) => [v, 'Transaksi']}
                />
                <Bar
                  dataKey="total"
                  name="Transaksi"
                  radius={[0, 8, 8, 0]}
                  maxBarSize={26}
                  onClick={(entry) => pilihEvent(entry?.event || entry?.payload?.event)}
                  style={{ cursor: 'pointer' }}
                >
                  {eventTotals.map((e, i) => (
                    <Cell
                      key={e.event}
                      fill={selectedEvent === e.event ? '#f59e0b' : ct.palette[i % ct.palette.length]}
                      fillOpacity={selectedEvent === 'Semua Event' || selectedEvent === e.event ? 1 : 0.45}
                    />
                  ))}
                  <LabelList dataKey="total" position="right" fontSize={10} fill={ct.tick} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="flex gap-2.5 p-3 rounded-xl bg-indigo-500/10 border border-indigo-500/15">
            <Info size={15} className="text-accent-blue shrink-0 mt-0.5" />
            <p className="text-[10px] text-text-secondary leading-relaxed">
              Event <strong className="text-text-primary">Pendidikan</strong> mendominasi transaksi. Event{' '}
              <strong className="text-text-primary">Perayaan</strong> merupakan campuran 17 Agustusan dan
              kegiatan komunitas, sehingga polanya tidak seragam.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
