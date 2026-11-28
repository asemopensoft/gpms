/**
 * GPMS Bilingual Localization, Formatting, Access & Notification Helpers
 * اختيار الحقول الثنائية اللغة وتوحيد التواريخ وفحص صلاحيات OpenSoft Core والتنبيهات الموحّدة.
 */
import { useToastStore } from "@/shared-project-v4/chating/store/toastStore";

export function pickLocalized(item, baseField = "name", locale = "ar") {
  if (!item || typeof item !== "object") return "";
  const arKey = `${baseField}_ar`;
  const enKey = `${baseField}_en`;
  const isEn = locale === "en";
  if (isEn) {
    return item[enKey] || item[arKey] || item[baseField] || "";
  }
  // VQA-013: Backend list serializers often return Arabic in `baseField` (e.g. `track_name`)
  // and English in `${baseField}_en` (e.g. `track_name_en`) without `${baseField}_ar`.
  return item[arKey] || item[baseField] || item[enKey] || "";
}

/**
 * Normalize backend dates (ISO, YYYY-MM-DD HH:MM:SS, DD-MM-YYYY, or HH:MM:SS DD-MM-YYYY)
 * into a single consistent ISO calendar date format: YYYY-MM-DD (VQA-023).
 */
export function formatStandardDate(value) {
  if (!value) return "—";
  const raw = String(value).trim();
  if (!raw) return "—";

  // 1. Match YYYY-MM-DD anywhere (ISO 8601 or SQL timestamp)
  const isoMatch = raw.match(/(\d{4})-(\d{2})-(\d{2})/);
  if (isoMatch) {
    return `${isoMatch[1]}-${isoMatch[2]}-${isoMatch[3]}`;
  }

  // 2. Match DD-MM-YYYY or DD/MM/YYYY (e.g. "19-08-2026" or "18:05:56 03-11-2026")
  const dmyMatch = raw.match(/(\d{2})[-/](\d{2})[-/](\d{4})/);
  if (dmyMatch) {
    return `${dmyMatch[3]}-${dmyMatch[2]}-${dmyMatch[1]}`;
  }

  // 3. Fallback via Date parser
  try {
    const d = new Date(raw);
    if (!Number.isNaN(d.getTime())) {
      const y = d.getFullYear();
      const m = String(d.getMonth() + 1).padStart(2, "0");
      const day = String(d.getDate()).padStart(2, "0");
      return `${y}-${m}-${day}`;
    }
  } catch {
    // ignore parse failure
  }
  return raw;
}

/**
 * Extract normalized HH:MM time from any timestamp string.
 */
export function formatStandardTime(value) {
  if (!value) return "";
  const raw = String(value).trim();
  const timeMatch = raw.match(/(\d{2}):(\d{2})(?::\d{2})?/);
  if (timeMatch) {
    return `${timeMatch[1]}:${timeMatch[2]}`;
  }
  return "";
}

/**
 * Format date + optional time consistently as "YYYY-MM-DD HH:MM".
 */
export function formatStandardDateTime(value) {
  const datePart = formatStandardDate(value);
  if (datePart === "—") return "—";
  const timePart = formatStandardTime(value);
  return timePart ? `${datePart} ${timePart}` : datePart;
}

export function formatLocalizedDate(value, locale = "ar", options = { year: "numeric", month: "short", day: "numeric" }) {
  if (!value) return "—";
  try {
    const d = new Date(value);
    if (Number.isNaN(d.getTime())) return formatStandardDate(value);
    return d.toLocaleDateString(locale === "en" ? "en-US" : "ar-EG", options);
  } catch {
    return formatStandardDate(value);
  }
}

/**
 * Unified OpenSoft Core screen access check (UserType route registration + view operation code 1).
 */
export function hasCoreScreenAccess(routerInstance, authStore, stateObj, routeName) {
  if (
    stateObj?.is_super_user === true ||
    stateObj?.is_super_user === "true" ||
    authStore?.isSuperUser
  ) {
    return true;
  }
  if (!routerInstance || !routerInstance.hasRoute(routeName)) {
    return false;
  }
  if (
    typeof authStore?.checkPermission === "function" &&
    authStore.checkPermission("view", routeName)
  ) {
    return true;
  }
  const perms = authStore?.permissions?.[routeName] || stateObj?.permissions?.[routeName];
  return Array.isArray(perms) && perms.some((op) => Number(op) === 1);
}

/**
 * Unified toast notification backed by Core-mounted <GlobalToast /> (Home.vue).
 */
export function notifyToast(text, color = "success", timeout = 3500) {
  if (!text) return;
  try {
    const toastStore = useToastStore();
    toastStore.showToast(String(text), color, timeout);
  } catch {
    // Fallback no-op if Pinia isn't active
  }
}
