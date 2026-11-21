// i18n - GPMS Frontend
import { createI18n } from "vue-i18n";
import arMessages from "@/locales/ar.json";
import arPortals from "@/locales/ar_portals.json";
import arGpms from "@/locales/ar_gpms.json";

import enMessages from "@/locales/en.json";
import enPortals from "@/locales/en_portals.json";
import enGpms from "@/locales/en_gpms.json";

const messages = {
  ar: {
    ...arPortals,
    ...arMessages,
    ...arGpms,
  },
  en: {
    ...enPortals,
    ...enMessages,
    ...enGpms,
  },
};

const savedLang = typeof window !== "undefined" ? localStorage.getItem("lang") : null;
const initialLocale = savedLang === "en" || savedLang === "ar" ? savedLang : "ar";

const i18n = createI18n({
  legacy: false,
  globalInjection: true,
  locale: initialLocale,
  fallbackLocale: "en",
  missingWarn: false,
  fallbackWarn: false,
  messages: messages,
});

export default i18n;
