import React from 'react';

export default function LiquidGlassCard({ children, className = '', title, subtitle, action }) {
  return (
    <div className={`liquid-glass p-6 ${className}`}>
      {(title || subtitle || action) && (
        <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 mb-4 border-b border-slate-100/80 gap-2">
          <div>
            {title && (
              <h3 className="text-base font-bold text-text-primary tracking-tight">
                {title}
              </h3>
            )}
            {subtitle && (
              <p className="text-xs text-text-secondary mt-0.5">
                {subtitle}
              </p>
            )}
          </div>
          {action && <div>{action}</div>}
        </div>
      )}
      {children}
    </div>
  );
}
