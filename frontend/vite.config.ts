import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Dev server proxies the API, the frame WebSocket and the figures to the FastAPI backend.
const backend = "http://127.0.0.1:8000";
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": backend,
      "/figures": backend,
      "/ws": { target: backend.replace("http", "ws"), ws: true },
    },
  },
});
