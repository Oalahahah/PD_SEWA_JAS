import React from 'react';

export default function MetricTile({ label, value, caption, icon: Icon, trend }) {
  return (
    <div className="liquid-glass liquid-glass-hover p-5 flex flex-col justify-between">
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-semibold tracking-wider uppercase text-text-secondary">
          {label}
        </span>
        {Icon && (
          <div className="w-8 h-8 rounded-xl bg-surface-secondary/80 flex items-center justify-center text-text-secondary border border-white/80">
            <Icon size={16} />
          </div>
        )}
      </div>
      <div>
        <div className="text-2xl md:text-3xl font-bold tracking-tight text-text-primary mb-1">
          {value}
        </div>
        <div className="flex items-center gap-2">
          {caption && (
            <span className="text-xs font-medium text-text-secondary">
              {caption}
            </span>
          )}
          {trend && (
            <span className="text-xs font-semibold text-emerald-700 bg-emerald-50 px-1.5 py-0.5 rounded-full border border-emerald-100">
              {trend}
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
