/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#f6f1e8",
        ink: "#1c1a18",
        accent: "#124e66",
        signal: "#b75d2d",
        mist: "#d8e2dc"
      },
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        body: ["'DM Sans'", "sans-serif"]
      },
      boxShadow: {
        panel: "0 18px 50px rgba(25, 37, 46, 0.12)"
      }
    }
  },
  plugins: []
};
