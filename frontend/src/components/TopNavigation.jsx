import React, { useState } from 'react';
import {
  Layers,
  BarChart2,
  Sigma,
  LineChart,
  Image as ImageIcon,
  Target,
  Store,
  Menu,
  X,
  Sun,
  Moon,
  CalendarDays,
} from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

const NAV_LINKS = [
  { id: 'overview', label: 'Ringkasan', icon: Layers },
  { id: 'exploration', label: 'Eksplorasi', icon: BarChart2 },
  { id: 'model', label: 'Model Regresi', icon: Sigma },
  { id: 'evaluation', label: 'Evaluasi', icon: LineChart },
  { id: 'grafik', label: 'Grafik', icon: ImageIcon },
  { id: 'prediksi', label: 'Prediksi', icon: Target },
  { id: 'project-info', label: 'Profil Mitra', icon: Store },
];

export default function TopNavigation({ activeTab, setActiveTab }) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [logoFailed, setLogoFailed] = useState(false);
  const { isDark, toggleTheme } = useTheme();

  const goTo = (id) => {
    setActiveTab(id);
    setMobileMenuOpen(false);
  };

  return (
    <nav className="fixed top-3 sm:top-4 left-0 right-0 z-50 flex justify-center px-3 sm:px-6">
      <div className="liquid-glass-nav w-full max-w-6xl px-3 sm:px-5 py-2.5 flex items-center gap-4">
        {/* Brand + Logo */}
        <button
          onClick={() => goTo('overview')}
          className="flex items-center gap-2.5 sm:gap-3 shrink-0 text-left group"
        >
          <span className="logo-ring inline-flex shrink-0">
            {logoFailed ? (
              <span className="w-9 h-9 sm:w-10 sm:h-10 rounded-full bg-[#0f172a] text-white flex items-center justify-center text-[11px] font-extrabold tracking-tight">
                SJ
              </span>
            ) : (
              <img
                src="/logo.png"
                alt="Logo Sewa Jas Tanjungpinang"
                onError={() => setLogoFailed(true)}
                className="w-9 h-9 sm:w-10 sm:h-10 rounded-full object-cover bg-white"
              />
            )}
          </span>
          <span className="hidden sm:block leading-tight">
            <span className="block text-[13px] font-extrabold tracking-tight text-text-primary group-hover:text-accent-blue transition-colors">
              Sewa Jas Tanjungpinang
            </span>
            <span className="block text-[10px] font-semibold text-text-muted tracking-wide mt-0.5">
              Regresi Linear & Tren Penyewaan
            </span>
          </span>
        </button>

        {/* Desktop text navigation */}
        <div className="hidden lg:flex flex-1 items-center justify-center gap-6 xl:gap-7">
          {NAV_LINKS.map((link) => {
            const isActive = activeTab === link.id;
            return (
              <button
                key={link.id}
                onClick={() => goTo(link.id)}
                className={`nav-link ${isActive ? 'nav-link-active' : ''}`}
              >
                {link.label}
              </button>
            );
          })}
        </div>

        {/* Right utilities */}
        <div className="ml-auto flex items-center gap-2 sm:gap-3">
          <div className="hidden xl:flex items-center gap-2 text-[10px] font-semibold text-text-muted">
            <CalendarDays size={13} className="text-accent-blue" />
            <span>April sampai September 2026</span>
          </div>

          <span className="hidden xl:block h-5 w-px bg-line/20" />

          <button
            onClick={toggleTheme}
            className="icon-button"
            aria-label={isDark ? 'Aktifkan mode terang' : 'Aktifkan mode gelap'}
            title={isDark ? 'Mode terang' : 'Mode gelap'}
          >
            {isDark ? <Sun size={16} /> : <Moon size={16} />}
          </button>

          {/* Mobile toggle */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="icon-button lg:hidden"
            aria-label="Buka menu navigasi"
          >
            {mobileMenuOpen ? <X size={18} /> : <Menu size={18} />}
          </button>
        </div>
      </div>

      {/* Mobile panel */}
      {mobileMenuOpen && (
        <div className="lg:hidden fixed top-[4.7rem] inset-x-3 sm:inset-x-6 liquid-glass p-3 shadow-xl z-50">
          <div className="flex flex-col">
            {NAV_LINKS.map((link) => {
              const Icon = link.icon;
              const isActive = activeTab === link.id;
              return (
                <button
                  key={link.id}
                  onClick={() => goTo(link.id)}
                  className={`flex items-center gap-3 px-4 py-3 rounded-xl text-xs font-semibold text-left transition-all ${
                    isActive
                      ? 'bg-accent-blue/10 text-accent-blue'
                      : 'text-text-secondary hover:text-text-primary hover:bg-surface-white/40'
                  }`}
                >
                  <Icon size={16} />
                  <span>{link.label}</span>
                  {isActive && <span className="ml-auto w-1.5 h-1.5 rounded-full bg-accent-blue" />}
                </button>
              );
            })}
          </div>
          <div className="mt-2 pt-3 border-t border-line/10 flex items-center justify-between px-3">
            <span className="text-[10px] font-semibold text-text-muted">April sampai September 2026</span>
            <button
              onClick={toggleTheme}
              className="flex items-center gap-2 text-[11px] font-bold text-text-primary"
            >
              {isDark ? <Sun size={14} /> : <Moon size={14} />}
              <span>{isDark ? 'Mode Terang' : 'Mode Gelap'}</span>
            </button>
          </div>
        </div>
      )}
    </nav>
  );
}
