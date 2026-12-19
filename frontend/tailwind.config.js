export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: { extend: {
    fontFamily: { sans: ['Inter', 'system-ui', 'sans-serif'] },
    colors: { navy: '#1B2D4B', teal: '#00897B', orange: '#E65100', fat: '#F57C00', ok: '#2E7D32',
      paper: '#F8FAFC', ink: '#0F172A', line: '#E2E8F0', pine: { DEFAULT: '#00897B', dark: '#00695C' }, amber: { warn: '#B45309' } }
  } },
  plugins: []
};
