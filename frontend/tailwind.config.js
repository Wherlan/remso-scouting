/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        bebas: ['"Bebas Neue"', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'monospace'],
        sora: ['Sora', 'sans-serif'],
      },
      colors: {
        bg: { primary: '#080B12', surface: '#111827', elevated: '#1A2236', overlay: '#243048' },
        border: { subtle: '#1F2D45', default: '#2D3F5C' },
        txt: { primary: '#E2EAF4', secondary: '#7A90B0', tertiary: '#4A607A' },
        hunters: '#EF4444',
        dominators: '#3B82F6',
        counters: '#F59E0B',
        fortress: '#6B7280',
        warriors: '#10B981',
        chameleons: '#8B5CF6',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'fade-in': 'fadeIn 0.4s ease-out',
      },
      keyframes: {
        fadeIn: { from: { opacity: 0, transform: 'translateY(8px)' }, to: { opacity: 1, transform: 'translateY(0)' } }
      }
    },
  },
  plugins: [],
}
