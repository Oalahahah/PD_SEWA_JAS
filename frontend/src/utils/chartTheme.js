export function getChartTheme(isDark) {
  return {
    tick: isDark ? '#94a3b8' : '#64748b',
    tickStrong: isDark ? '#cbd5e1' : '#334155',
    grid: isDark ? 'rgba(148, 163, 184, 0.14)' : 'rgba(100, 116, 139, 0.16)',
    axis: isDark ? 'rgba(148, 163, 184, 0.3)' : 'rgba(100, 116, 139, 0.3)',
    tooltipBg: isDark ? 'rgba(10, 16, 29, 0.96)' : 'rgba(255, 255, 255, 0.97)',
    tooltipBorder: isDark ? 'rgba(148, 163, 184, 0.22)' : 'rgba(15, 23, 42, 0.08)',
    tooltipText: isDark ? '#e2e8f0' : '#0f172a',
    tooltipShadow: isDark ? '0 24px 50px -20px rgba(0,0,0,0.85)' : '0 24px 50px -24px rgba(15,23,42,0.3)',
    legend: isDark ? '#a8b5ca' : '#475569',
    palette: isDark
      ? ['#818cf8', '#c084fc', '#22d3ee', '#fbbf24', '#fb7185', '#34d399']
      : ['#5b6cff', '#a855f7', '#0891b2', '#f59e0b', '#e11d48', '#059669'],
    period: {
      biasa: isDark ? '#818cf8' : '#5b6cff',
      naik: isDark ? '#fbbf24' : '#e07b39',
      ramai: isDark ? '#fb7185' : '#d9534f',
    },
  };
}

export function tooltipStyle(ct) {
  return {
    backgroundColor: ct.tooltipBg,
    borderRadius: '1rem',
    border: `1px solid ${ct.tooltipBorder}`,
    boxShadow: ct.tooltipShadow,
    backdropFilter: 'blur(18px)',
    WebkitBackdropFilter: 'blur(18px)',
    fontSize: '12px',
    color: ct.tooltipText,
    padding: '10px 12px',
  };
}
