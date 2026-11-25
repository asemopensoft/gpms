// GPMS-specific auto list data for OpenSoft Core AutoList & InitializationView
// يربط الحقول المرجعية (fk_*) وحقول الحالات بقوائمها الديناميكية من الـ Backend

import shared from "external-components";
import i18n from "@/plugins/i18n";

function getActiveLocale() {
  const loc = i18n?.global?.locale;
  if (typeof loc === "string") return loc;
  if (loc && typeof loc.value === "string") return loc.value;
  return "ar";
}

function localizedField(arKey, enKey) {
  return getActiveLocale() === "en" ? enKey : arKey;
}

function gpmsLookup(path, titleField, icon = "mdi-format-list-bulleted") {
  return {
    icon,
    value: "id",
    title: titleField,
    method: () =>
      shared.getData({ path }).then((res) => {
        if (Array.isArray(res)) return res;
        if (Array.isArray(res?.results)) return res.results;
        return [];
      }),
  };
}

export default function DataAutoListGPMS() {
  const nameField = localizedField("name_ar", "name_en");
  const titleField = localizedField("title_ar", "title_en");

  return {
    fk_output_type: gpmsLookup("gpms/output-type/", nameField, "mdi-shape-outline"),
    fk_track: gpmsLookup("gpms/project-track/", nameField, "mdi-routes"),
    fk_difficulty: gpmsLookup("gpms/difficulty-level/", nameField, "mdi-gauge"),
    fk_sector: gpmsLookup("gpms/target-sector/", nameField, "mdi-domain"),
    fk_project: gpmsLookup("gpms/suggested-project/", "title", "mdi-lightbulb-outline"),
    fk_suggested_project: gpmsLookup("gpms/suggested-project/", "title", "mdi-lightbulb-outline"),
    fk_team: gpmsLookup("gpms/team/", "project_title", "mdi-account-group-outline"),
    fk_member: gpmsLookup("gpms/team-member/", "student_name", "mdi-account-outline"),
    fk_proposal: gpmsLookup("gpms/proposal/", "title", "mdi-file-document-outline"),
    fk_set: gpmsLookup("gpms/criteria-set/", nameField, "mdi-format-list-checks"),
    fk_criteria_set: gpmsLookup("gpms/criteria-set/", nameField, "mdi-format-list-checks"),
    fk_template: gpmsLookup("gpms/roadmap-template/", titleField, "mdi-timeline-text-outline"),
    fk_yearly_roadmap: gpmsLookup("gpms/yearly-roadmap/", "template_name", "mdi-calendar-range"),
    fk_yearly_roadmap_phase: gpmsLookup("gpms/yearly-roadmap-phase/", titleField, "mdi-flag-outline"),
    fk_category: gpmsLookup("gpms/faq-category/", nameField, "mdi-folder-outline"),
    publication_status: {
      icon: "mdi-check-decagram-outline",
      value: "id",
      title: "name",
      method: async () => [
        { id: 1, name: i18n.global.t("gpms.status.publication.1") },
        { id: 2, name: i18n.global.t("gpms.status.publication.2") },
        { id: 3, name: i18n.global.t("gpms.status.publication.3") },
        { id: 4, name: i18n.global.t("gpms.status.publication.4") },
        { id: 5, name: i18n.global.t("gpms.status.publication.5") },
        { id: 6, name: i18n.global.t("gpms.status.publication.6") },
        { id: 7, name: i18n.global.t("gpms.status.publication.7") },
      ],
    },
  };
}
