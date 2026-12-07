/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        ampay: {
          50: '#eef7f1',
          100: '#d5ecdd',
          600: '#2e7d52',
          700: '#1b5e3a',
          800: '#154b2e',
          900: '#0f3622',
        },
        terracota: {
          50: '#fdf3ef',
          100: '#fae3da',
          500: '#c76944',
          600: '#b85d3b',
          700: '#98472b',
        },
        ocre: {
          100: '#fbf1d7',
          400: '#e8b349',
          500: '#d99b26',
          700: '#9e6c11',
        },
        piedra: {
          50: '#faf7f2',
          100: '#f2ece1',
          200: '#e4dac9',
          800: '#2d3732',
          900: '#1c2420',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'sans-serif'],
        display: ['Plus Jakarta Sans', 'Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
