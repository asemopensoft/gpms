/**
 * GPMS Bilingual Localization Helpers
 * اختيار الحقول الثنائية اللغة (*_ar / *_en) وتنسيق التواريخ حسب لغة الواجهة.
 */

export function pickLocalized(item, baseField = "name", locale = "ar") {
  if (!item || typeof item !== "object") return "";
  const arKey = `${baseField}_ar`;
  const enKey = `${baseField}_en`;
  const isEn = locale === "en";
  if (isEn) {
    return item[enKey] || item[arKey] || item[baseField] || "";
  }
  return item[arKey] || item[enKey] || item[baseField] || "";
}

export function formatLocalizedDate(value, locale = "ar", options = { year: "numeric", month: "short", day: "numeric" }) {
  if (!value) return "—";
  try {
    const d = new Date(value);
    if (Number.isNaN(d.getTime())) return String(value);
    return d.toLocaleDateString(locale === "en" ? "en-US" : "ar-EG", options);
  } catch {
    return String(value);
  }
}
