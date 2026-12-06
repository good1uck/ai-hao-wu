/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./site/**/*.{html,js}", "./src/**/*.{html,js}"],
  theme: {
    extend: {
      colors: {
        page: "#FAFAFA",
        ink: "#09090B",
        mute: "#71717A",
        line: "#E4E4E7",
        soft: "#F4F4F5",
        hoverb: "#A1A1AA",
        mid: "#52525B",
        btn: "#18181B",
      },
      fontFamily: {
        sans: [
          "Inter",
          "system-ui",
          "-apple-system",
          "PingFang SC",
          "Microsoft YaHei",
          "Noto Sans SC",
          "sans-serif",
        ],
        mono: [
          "ui-monospace",
          "SFMono-Regular",
          "Menlo",
          "Monaco",
          "Consolas",
          "Liberation Mono",
          "Courier New",
          "monospace",
        ],
      },
      maxWidth: {
        shell: "1120px",
      },
      borderRadius: {
        card: "8px",
        pill: "9999px",
      },
      boxShadow: {
        none: "none",
      },
    },
  },
  plugins: [],
  corePlugins: {
    // keep defaults; we simply avoid using shadow utilities in templates
  },
};
