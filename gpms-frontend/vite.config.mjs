// Plugins
import Components from "unplugin-vue-components/vite";
import Vue from "@vitejs/plugin-vue";
import Vuetify, { transformAssetUrls } from "vite-plugin-vuetify";
import ViteFonts from "unplugin-fonts/vite";
import VueRouter from "unplugin-vue-router/vite";
import path from "path";

// Utilities
import { defineConfig } from "vite";
import { fileURLToPath, URL } from "node:url";
import settings from "./settings";

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [
    VueRouter(),
    Vue({
      template: { transformAssetUrls },
    }),
    // https://github.com/vuetifyjs/vuetify-loader/tree/master/packages/vite-plugin#readme
    Vuetify({
      autoImport: true,
      styles: {
        configFile: "src/styles/settings.scss",
      },
    }),
    Components(),
    ViteFonts({
      google: {
        families: [
          {
            name: "Roboto",
            styles: "wght@100;300;400;500;700;900",
          },
        ],
      },
    }),
  ],
  assetsInclude: ["**/*.xlsx"],
  define: { "process.env": {} },
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src", import.meta.url)),
      "external-components": path.resolve(
        __dirname,
        "./src/shared-project-v4/index.js"
      ),
      "data-list": path.resolve("./src/utils/DataAutoList.js"),
      headers: path.resolve("./src/utils/Headers.js"),
      "moment-hijri": "moment",
      "@vueup/vue-quill/dist/vue-quill.snow.css": path.resolve(
        __dirname,
        "./src/utils/vue-quill.snow.css"
      ),
      "@vueup/vue-quill": path.resolve(
        __dirname,
        "./src/utils/quill-adapter.js"
      ),
    },
    extensions: [".js", ".json", ".jsx", ".mjs", ".ts", ".tsx", ".vue"],
  },
  build: {
    chunkSizeWarningLimit: 900,
    rollupOptions: {
      output: {
        manualChunks(id) {
          const normalized = id.replace(/\\/g, "/");
          if (!normalized.includes("/node_modules/")) return;
          if (normalized.includes("/node_modules/vuetify/")) {
            return "vuetify";
          }
          if (
            normalized.includes("/node_modules/exceljs/") ||
            normalized.includes("/node_modules/xlsx/") ||
            normalized.includes("/node_modules/file-saver/")
          ) {
            return "vendor-excel";
          }
          if (
            normalized.includes("/node_modules/apexcharts/") ||
            normalized.includes("/node_modules/vue3-apexcharts/")
          ) {
            return "vendor-charts";
          }
          if (
            normalized.includes("/node_modules/html2pdf.js/") ||
            normalized.includes("/node_modules/jspdf/") ||
            normalized.includes("/node_modules/html2canvas/")
          ) {
            return "vendor-pdf";
          }
          if (
            normalized.includes("/node_modules/tui-image-editor/") ||
            normalized.includes("/node_modules/fabric/")
          ) {
            return "vendor-tui";
          }
          if (normalized.includes("/node_modules/quill/")) {
            return "vendor-quill";
          }
          if (
            normalized.includes("/node_modules/highlight.js/") ||
            normalized.includes("/node_modules/markdown-it/")
          ) {
            return "vendor-markdown";
          }
          if (
            normalized.includes("/node_modules/vue/") ||
            normalized.includes("/node_modules/@vue/") ||
            normalized.includes("/node_modules/vue-router/") ||
            normalized.includes("/node_modules/pinia/") ||
            normalized.includes("/node_modules/vue-i18n/")
          ) {
            return "vendor-vue";
          }
        },
      },
    },
  },
  server: {
    port: settings.port,
    strictPort: true,
  },
});
