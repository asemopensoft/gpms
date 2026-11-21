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
    rollupOptions: {
      external: (id) =>
        /^(tui-image-editor|vue3-emoji-picker|markdown-it|highlight\.js|exceljs|file-saver|date-fns|crypto-js|quill)/.test(
          id
        ),
    },
  },
  server: {
    port: settings.port,
    strictPort: true,
  },
});
