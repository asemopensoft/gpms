// Plugins
import { registerPlugins } from "@/plugins";
import i18n from "./plugins/i18n";
import InstitutionPlugin from "./plugins/Institution-plugin";

import vEsc from "./directives/esc";
// Components
import App from "./App.vue";

//utils
import shared from "external-components";
import piniaPluginPersistedstate from "pinia-plugin-persistedstate";
import { createPinia } from "pinia";
import settings from "../settings";

import router from "./router";
import { makeGlobals } from "@/utils/initGloabals";
// import Datetime from 'vue3-datetime-js';

// Composables
import { createApp } from "vue";

// assets
import "@/styles/style.css";
import"@/styles/index.css"
import headers from "headers";
import dataList from "./utils/DataAutoList";
import {

  fix_branch_field,
  fix_image_url,
  getProfile,
  formatHijriDate,
} from "./utils/Function";
import { state } from "./store/state";

//global variable
export const base_url = settings.url;
export const sidebar_url = settings.url_sidbar;
export const base_url_urlImage = settings?.url_img || "";

let app;
async function bootstarApp() {
  try {
    app = createApp(App);

    app.config.warnHandler = (msg, _instance, trace) => {
      if (!import.meta.env.DEV) return;
      if (
        typeof msg === "string" &&
        msg.includes("Extraneous non-props attributes")
      ) {
        return;
      }
      console.warn(`[Vue warn]: ${msg}`, trace || "");
    };
     // =========================
    // Pinia
    // =========================
    const pinia = createPinia();
    pinia.use(piniaPluginPersistedstate);
    app.use(pinia);

     // =========================
    // i18n
    // =========================
    app.use(i18n);
     // =========================
    // Global plugins
    // =========================
    app.use(shared.ValueValidationPlugin);

    app.use(shared.Globals);

    app.use(InstitutionPlugin);
    registerPlugins(app);


     // =========================
    // Global directives
    // =========================
    app.directive("esc", vEsc);

    // =========================
    // Global properties
    // =========================

    app.config.globalProperties.setting = settings;
    app.config.globalProperties.$shared = shared;
    app.config.globalProperties.$headers = headers;
    app.config.globalProperties.$dataList = dataList;
    app.config.globalProperties.$state = state;
    app.config.globalProperties.$axios = shared.api;
     app.config.globalProperties.$fix_image_url = fix_image_url;
    app.config.globalProperties.$fix_branch_field = fix_branch_field;
    app.config.globalProperties.$formatHijriDate = formatHijriDate;


    makeGlobals(app);

     // =========================
    // BOOTSTRAP AUTH (IMPORTANT)
    // =========================
    const authStore = shared.useAuthStore();

    try {
      // Ask backend to restore session using HttpOnly cookie
      await authStore.initAuth?.();


    } catch (e) {
      console.warn("No active session");
    }

    const components = shared.components;
    await addImport(components);

     // =========================
    // Load dynamic routes AFTER auth check
    // =========================

    // =========================
    // Router
    // =========================



    if (authStore.isAuthenticated) {
      const modules = import.meta.glob("./pages/**/*.vue");


      const allRoute = await shared.dynamicRoutes(modules);

      allRoute.forEach((route) => {
        router.addRoute("home", route);
      });
      await startProject();
    }


    app.use(router);



    // =========================
    // Mount app
    // =========================
    app.mount("#app");
  } catch (error) {
    console.error("BootstarApp Error:", error);
    const errEl = document.getElementById("error-message");
    if (errEl) errEl.style.display = "block";
    const loader = document.getElementById("loading-wrapper") || document.querySelector(".loader-all");
    if (loader) loader.remove();
  }

}


export async function startProject() {
  await getProfile();
    const institution = app.config.globalProperties.$institution;
    await institution.load(shared.api).catch(() => {});



  const pages = import.meta.glob("./pages/**/*.vue");
  const localComponent = import.meta.glob("./components/**/*.vue");


  await addImport(pages);
  await addImport(localComponent);
}
async function addImport(list) {
  try {

    await Promise.all(
    Object.entries(list).map(async ([path, resolver]) => {
      const fileName = path
        .split("/")
        .pop()
        .replace(/\.\w+$/, "");
      const component = await resolver();
      app.component(fileName, component.default);
    }));
  } catch (_) {
    console.error(_);
  }
}


bootstarApp();
