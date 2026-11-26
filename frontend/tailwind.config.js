/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: 'rgb(var(--bg) / <alpha-value>)',
        surface: {
          white: 'rgb(var(--white) / <alpha-value>)',
          ice: 'rgb(var(--ice) / <alpha-value>)',
          powder: 'rgb(var(--powder) / <alpha-value>)',
          lavender: 'rgb(var(--lavender) / <alpha-value>)',
        },
        accent: {
          blue: 'rgb(var(--accent-blue) / <alpha-value>)',
          indigo: '#6366F1',
          violet: '#A855F7',
          cyan: '#22D3EE',
          powder: '#B9D0E8',
          lavender: '#E6E0F2',
          ice: '#E8F1FA',
        },
        text: {
          primary: 'rgb(var(--ink) / <alpha-value>)',
          secondary: 'rgb(var(--ink-soft) / <alpha-value>)',
          muted: 'rgb(var(--ink-muted) / <alpha-value>)',
        },
        line: 'rgb(var(--line) / <alpha-value>)',
        glass: {
          border: 'var(--glass-border)',
          subtle: 'var(--tile-border)',
          surface: 'var(--glass)',
        }
      },
      fontFamily: {
        sans: [
          '"Plus Jakarta Sans"',
          '-apple-system',
          'BlinkMacSystemFont',
          '"SF Pro Display"',
          '"SF Pro Text"',
          'Helvetica Neue',
          'sans-serif'
        ]
      },
      boxShadow: {
        'liquid': 'var(--shadow-glass)',
        'liquid-hover': 'var(--shadow-glass-hover)',
        'liquid-nav': 'var(--shadow-glass)',
        'liquid-pill': 'var(--shadow-pill)',
      },
      keyframes: {
        floatSlow: {
          '0%': { transform: 'translate(0, 0) scale(1)' },
          '50%': { transform: 'translate(25px, -30px) scale(1.04)' },
          '100%': { transform: 'translate(-20px, 20px) scale(0.97)' },
        },
        gradientShift: {
          '0%, 100%': { backgroundPosition: '0% 50%' },
          '50%': { backgroundPosition: '100% 50%' },
        },
        fadeUp: {
          '0%': { opacity: '0', transform: 'translateY(18px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        pulseGlow: {
          '0%, 100%': { opacity: '0.45', transform: 'scale(1)' },
          '50%': { opacity: '0.85', transform: 'scale(1.06)' },
        },
      },
      animation: {
        'float-slow': 'floatSlow 24s ease-in-out infinite alternate',
        'gradient-shift': 'gradientShift 9s ease infinite',
        'fade-up': 'fadeUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) both',
        'pulse-glow': 'pulseGlow 7s ease-in-out infinite',
      }
    },
  },
  plugins: [],
}
