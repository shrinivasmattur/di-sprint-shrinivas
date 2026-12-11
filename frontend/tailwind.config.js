/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          deep: "#064E3B",
          green: "#14532D",
          emerald: "#059669",
          mint: "#D1FAE5",
          mintSoft: "#ECFDF5",
        },
      },
    },
  },
  plugins: [],
};
