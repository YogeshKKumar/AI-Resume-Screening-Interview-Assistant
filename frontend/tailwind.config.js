export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#111827",
        cloud: "#f8fafc",
        brand: "#2563eb",
        mint: "#10b981",
        coral: "#f97316"
      },
      boxShadow: { soft: "0 20px 60px rgba(15, 23, 42, .12)" }
    }
  },
  plugins: []
};
