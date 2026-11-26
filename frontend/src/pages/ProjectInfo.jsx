import React from 'react';
import {
  Store,
  MapPin,
  UserRound,
  Scissors,
  Database,
  Clock3,
  Target,
  TrendingUp,
  Sigma,
  BarChart3,
  BookOpen,
} from 'lucide-react';
import PageHeader from '../components/PageHeader';

export default function ProjectInfo() {
  const dataset = [
    { label: 'Hari Data', value: '183', caption: '1 April – 30 September 2026' },
    { label: 'Pembagian', value: '110/36/37', caption: 'Training · validasi · testing' },
    { label: 'Model', value: 'M1', caption: 'Hari ke · regresi linear OLS' },
    { label: 'Prediksi', value: '5', caption: 'Transaksi · 1 Oktober 2026' },
  ];

  return (
    <div className="space-y-8">
      <PageHeader
        kicker="Mitra Studi Kasus"
        title="Sewa Jas Tanjungpinang"
        description="Usaha penyewaan pakaian formal yang menjadi objek studi kasus penerapan regresi linear untuk analisis tren dan prediksi di Tanjungpinang, Kepulauan Riau."
      />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8">
        {/* Partner profile */}
        <div className="lg:col-span-7 liquid-glass p-6 sm:p-8 space-y-6">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-indigo-500 via-violet-500 to-cyan-500 text-white flex items-center justify-center shadow-lg shadow-indigo-500/25">
              <Store size={20} />
            </div>
            <div>
              <h2 className="text-lg font-extrabold text-text-primary tracking-tight">Profil Mitra</h2>
              <p className="text-[11px] text-text-secondary">Penyedia layanan sewa busana formal</p>
            </div>
          </div>

          <p className="text-xs sm:text-sm text-text-secondary leading-relaxed">
            Sewa Jas Tanjungpinang melayani penyewaan jas, kemeja, celana, rok, vest, dasi, pantofel,
            dan aksesori formal lainnya — baik satuan maupun paket lengkap <i>One Set</i>. Pelanggan
            utama berasal dari kalangan mahasiswa, pekerja, dan masyarakat umum untuk acara akademik,
            profesional, maupun keluarga.
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="glass-tile p-4 space-y-1.5">
              <div className="flex items-center gap-1.5 text-[9px] font-extrabold uppercase tracking-[0.14em] text-text-muted">
                <MapPin size={12} className="text-accent-blue" />
                Alamat Gerai
              </div>
              <p className="text-xs font-semibold text-text-primary leading-relaxed">
                KM 9, Jl. Handjoyo Putro, Perumahan Rajawali B04, Tanjungpinang
              </p>
            </div>

            <div className="glass-tile p-4 space-y-1.5">
              <div className="flex items-center gap-1.5 text-[9px] font-extrabold uppercase tracking-[0.14em] text-text-muted">
                <UserRound size={12} className="text-accent-violet" />
                Admin Usaha
              </div>
              <p className="text-xs font-semibold text-text-primary">Aliva Jesika</p>
              <p className="text-[10.5px] text-text-secondary">Narasumber mitra</p>
            </div>

            <div className="glass-tile p-4 space-y-1.5">
              <div className="flex items-center gap-1.5 text-[9px] font-extrabold uppercase tracking-[0.14em] text-text-muted">
                <Scissors size={12} className="text-accent-cyan" />
                Layanan
              </div>
              <p className="text-xs font-semibold text-text-primary">Sewa busana formal satuan & paket</p>
              <p className="text-[10.5px] text-text-secondary">Jas, kemeja, celana, vest, dasi, pantofel</p>
            </div>

            <div className="glass-tile p-4 space-y-1.5">
              <div className="flex items-center gap-1.5 text-[9px] font-extrabold uppercase tracking-[0.14em] text-text-muted">
                <Clock3 size={12} className="text-amber-500" />
                Periode Data
              </div>
              <p className="text-xs font-semibold text-text-primary">April – September 2026</p>
              <p className="text-[10.5px] text-text-secondary">183 hari berturut-turut</p>
            </div>
          </div>

          <div className="rounded-2xl p-4 sm:p-5 bg-gradient-to-br from-indigo-500/[0.08] via-violet-500/[0.06] to-cyan-500/[0.08] border border-indigo-500/20">
            <div className="flex items-center gap-2 text-[10px] font-extrabold uppercase tracking-[0.16em] text-accent-blue mb-2">
              <Target size={13} />
              Tujuan Penerapan
            </div>
            <p className="text-[11.5px] text-text-secondary leading-relaxed">
              Mengubah pencatatan transaksi manual menjadi basis keputusan yang terukur: membaca arah tren
              harian, memprediksi jumlah penyewaan satu hari ke depan, dan memberikan gambaran awal
              kebutuhan stok bagi mitra.
            </p>
          </div>
        </div>

        {/* Dataset summary */}
        <div className="lg:col-span-5 liquid-glass p-6 sm:p-8 space-y-5">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-cyan-500 to-teal-500 text-white flex items-center justify-center shadow-lg shadow-cyan-500/25">
              <Database size={20} />
            </div>
            <div>
              <h2 className="text-lg font-extrabold text-text-primary tracking-tight">Ringkasan Dataset</h2>
              <p className="text-[11px] text-text-secondary">Cakupan data yang dianalisis</p>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            {dataset.map((item) => (
              <div key={item.label} className="glass-tile p-4">
                <div className="text-[9px] font-extrabold uppercase tracking-[0.1em] text-text-muted mb-1.5">
                  {item.label}
                </div>
                <div className="metric-number text-base sm:text-xl font-extrabold text-text-primary">{item.value}</div>
                <div className="text-[10px] text-text-secondary mt-1 leading-snug">{item.caption}</div>
              </div>
            ))}
          </div>

          <div className="pt-4 border-t border-line/10 space-y-3">
            <div className="text-[9px] font-extrabold uppercase tracking-[0.16em] text-text-muted">
              Fokus Analisis
            </div>
            {[
              { icon: Sigma, title: 'Regresi Linear', desc: 'Jumlah transaksi ~ urutan hari (OLS).' },
              { icon: TrendingUp, title: 'Tren per Event', desc: 'Kemiringan garis sebagai arah tren.' },
              { icon: BarChart3, title: 'Grafik Hasil', desc: 'Visualisasi M1–M4 dan prediksi resmi.' },
              { icon: BookOpen, title: 'Keterbatasan', desc: 'R² negatif dan data hanya 6 bulan.' },
            ].map((f) => {
              const Icon = f.icon;
              return (
                <div key={f.title} className="flex items-start gap-3">
                  <div className="w-8 h-8 rounded-lg glass-tile flex items-center justify-center text-accent-blue shrink-0">
                    <Icon size={15} />
                  </div>
                  <div>
                    <div className="text-[11px] font-bold text-text-primary">{f.title}</div>
                    <div className="text-[10.5px] text-text-secondary leading-snug">{f.desc}</div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
