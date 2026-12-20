/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        memora: {
          ink: "#23312d",
          muted: "#687771",
          canvas: "#f7f8f5",
          green: "#2f6b57",
          pale: "#e7efe9",
          line: "#e3e8e2"
        }
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"]
      },
      boxShadow: {
        soft: "0 12px 36px rgba(35, 49, 45, 0.07)"
      }
    }
  },
  plugins: []
};