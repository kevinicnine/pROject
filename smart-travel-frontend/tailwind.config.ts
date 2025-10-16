import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: { DEFAULT: "#3B82F6", 600: "#2563EB" },
        bg: "#F8FAFC",
        card: "#FFFFFF",
        border: "#E2E8F0",
        text: { primary: "#0F172A", secondary: "#475569" }
      },
      boxShadow: { card: "0 8px 24px rgba(0,0,0,.08)" },
      borderRadius: { xl: "16px", "2xl": "20px" },
      fontFamily: { brand: ['"Noto Sans TC"', "ui-sans-serif", "system-ui"] }
    }
  },
  plugins: []
};

export default config;
