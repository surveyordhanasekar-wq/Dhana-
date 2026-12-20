import { defineConfig } from "vite";

export default defineConfig({
  server: {
    host: true, // அதே Wi-Fi-ல் உள்ள மொபைலிலிருந்தும் திறக்கலாம்
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
});
