/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        bmwBlue: '#2E9AFE',
        bmwDark: '#1B1464',
        bmwRed: '#FE2E2E',
        bmwGray: '#F2F2F2',
      },
    },
  },
  plugins: [],

}
