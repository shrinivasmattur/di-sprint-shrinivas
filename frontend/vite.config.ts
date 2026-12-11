import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig(({ mode }) => {
  if (mode === "production") {
    const apiBaseUrl = loadEnv(mode, process.cwd(), "").VITE_API_BASE_URL?.trim();
    if (!apiBaseUrl) {
      throw new Error("Set VITE_API_BASE_URL to the deployed backend origin before building.");
    }

    const apiUrl = new URL(apiBaseUrl);
    if (
      apiUrl.protocol !== "https:" ||
      ["localhost", "127.0.0.1", "::1"].includes(apiUrl.hostname) ||
      apiUrl.pathname !== "/" ||
      apiUrl.search ||
      apiUrl.hash
    ) {
      throw new Error(
        "VITE_API_BASE_URL must be the public HTTPS backend origin, without an /api path."
      );
    }
  }

  return {
    plugins: [react()],
    server: {
      port: 5173,
    },
  };
});
