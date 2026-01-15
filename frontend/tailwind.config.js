/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Primary: Deep navy blue
        primary: {
          50: 'hsl(222 47% 96%)',
          100: 'hsl(222 47% 90%)',
          500: 'hsl(222 47% 20%)',
          600: 'hsl(222 47% 20%)',
          700: 'hsl(222 47% 15%)'
        },
        // Accent: Gold/amber
        accent: {
          500: 'hsl(38 92% 50%)'
        },
        // Background: Light gray-white
        background: 'hsl(210 20% 98%)',
        // Text: Dark slate
        text: 'hsl(222 47% 11%)',
        // Muted: Soft gray
        muted: 'hsl(215 16% 47%)',
        // Darker navy for table headers
        tableHeader: 'hsl(222 47% 15%)',
        dark: { 800: '#1e293b', 900: '#0f172a' }
      }
    }
  },
  plugins: []
}
