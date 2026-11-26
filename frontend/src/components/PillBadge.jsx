import React from 'react';

export default function PillBadge({ children, variant = 'slate', className = '' }) {
  const styles = {
    slate: 'bg-surface-secondary text-text-primary border-slate-200/80',
    blue: 'bg-blue-50 text-blue-700 border-blue-200/80',
    cyan: 'bg-sky-50 text-sky-800 border-sky-200/80',
    purple: 'bg-purple-50 text-purple-800 border-purple-200/80',
    emerald: 'bg-emerald-50 text-emerald-800 border-emerald-200/80',
    amber: 'bg-amber-50 text-amber-800 border-amber-200/80',
  };

  const selected = styles[variant] || styles.slate;

  return (
    <span
      className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold tracking-wide border ${selected} ${className}`}
    >
      {children}
    </span>
  );
}
