import React from 'react';

export default function PageHeader({ chapter, kicker, title, description, children }) {
  return (
    <div className="flex flex-col lg:flex-row lg:items-end lg:justify-between gap-6">
      <div className="space-y-3 max-w-3xl">
        {(chapter || kicker) && (
          <div className="flex flex-wrap items-center gap-2 text-[10px] font-extrabold uppercase tracking-[0.2em]">
            {chapter && <span className="chapter-accent">{chapter}</span>}
            {chapter && kicker && <span className="h-1 w-1 rounded-full bg-text-muted/60" />}
            {kicker && <span className="text-text-muted">{kicker}</span>}
          </div>
        )}
        <h1 className="text-2xl sm:text-3xl lg:text-4xl font-extrabold tracking-tight text-text-primary leading-[1.1]">
          {title}
        </h1>
        {description && (
          <p className="text-xs sm:text-sm text-text-secondary leading-relaxed max-w-2xl">
            {description}
          </p>
        )}
      </div>
      {children && <div className="shrink-0">{children}</div>}
    </div>
  );
}
