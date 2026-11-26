import React from 'react';
import TopNavigation from '../components/TopNavigation';

export default function MainLayout({ activeTab, setActiveTab, children }) {
  return (
    <div className="min-h-screen flex flex-col relative selection:bg-accent-blue/20">
      {/* Ambient Lighting Background */}
      <div className="ambient-lighting">
        <div className="ambient-blob-1" />
        <div className="ambient-blob-2" />
        <div className="ambient-blob-3" />
      </div>

      {/* Floating Top Navigation */}
      <TopNavigation activeTab={activeTab} setActiveTab={setActiveTab} />

      {/* Main Content Viewport */}
      <main className="flex-1 w-full max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 pt-24 sm:pt-28 pb-20 relative z-10">
        {children}
      </main>

      {/* Footer */}
      <footer className="relative z-10 border-t border-line/10 py-8 mt-4">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2.5 font-semibold text-xs text-text-secondary">
            <span className="w-7 h-7 rounded-full overflow-hidden ring-1 ring-line/20">
              <img src="/logo.png" alt="" className="w-full h-full object-cover" />
            </span>
            <span>Sewa Jas Tanjungpinang</span>
            <span className="text-text-muted/50">•</span>
            <span className="text-text-muted font-medium">Regresi Linear & Prediksi</span>
          </div>
          <div className="text-[10px] font-medium text-text-muted tracking-wide text-center sm:text-right">
            Teknik Informatika • Universitas Maritim Raja Ali Haji • 2026
          </div>
        </div>
      </footer>
    </div>
  );
}
