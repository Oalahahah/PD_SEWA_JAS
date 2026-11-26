import React from 'react';
import { Calendar, Database, CheckCircle2 } from 'lucide-react';

export default function Navbar({ activeTabTitle }) {
  return (
    <header className="h-16 liquid-glass-header sticky top-0 z-10 px-8 flex items-center justify-between">
      <div className="flex items-center gap-3">
        <span className="text-xs font-semibold text-text-secondary uppercase tracking-wider">
          Sistem Penambangan Data
        </span>
        <span className="text-slate-300">/</span>
        <span className="text-xs font-bold text-text-primary">
          {activeTabTitle}
        </span>
      </div>

      <div className="flex items-center gap-3">
        <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-full bg-white/60 border border-white/80 text-[11px] font-medium text-text-secondary backdrop-blur-sm shadow-sm">
          <Calendar size={13} className="text-text-secondary" />
          <span>Periode Data: Apr – Sep 2026</span>
        </div>

        <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-emerald-50/80 border border-emerald-200/60 text-[11px] font-semibold text-emerald-700 backdrop-blur-sm">
          <CheckCircle2 size={13} className="text-emerald-600" />
          <span>FastAPI Engine Ready</span>
        </div>
      </div>
    </header>
  );
}
