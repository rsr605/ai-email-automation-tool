import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Build output goes to /workspace/frontend/dist — served by the FastAPI backend
// (StaticFiles mount at "/"). Single port: 8000.
export default defineConfig({
  plugins: [react()],
  build: {
    outDir: "dist",
    sourcemap: false,
  },
  server: {
    port: 5173,
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
});
