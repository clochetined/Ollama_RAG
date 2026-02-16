import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        rakuten: {
          crimson: "#BF0000",
          dark: "#8B0000",
        },
      },
      fontFamily: {
        sans: ["Inter", "Noto Sans JP", "sans-serif"],
      },
      fontSize: {
        base: "14px",
      },
    },
  },
  plugins: [],
};

export default config;
