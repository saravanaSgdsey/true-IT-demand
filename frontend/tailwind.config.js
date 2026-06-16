/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        ey: {
          yellow: '#E50019',        // True Red — primary brand accent
          'yellow-dark': '#C4000F', // True Red Dark — hover state
          gray: '#1B1E3D',          // True Dark Navy — sidebar & dark surfaces
          'gray-mid': '#6B7280',    // Neutral mid-tone text
          'gray-light': '#D1D5DB',  // Border / divider
          'gray-bg': '#F5F7FA',     // Page background
          white: '#FFFFFF',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
