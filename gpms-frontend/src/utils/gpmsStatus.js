/**
 * GPMS — سجل الحالات الموحّد (Single source of truth لعرض الحالات)
 *
 * القيم الرقمية مطابقة تمامًا لـ gpms-backend/gpms/choices/choices.py
 * الألوان تعتمد على ألوان ثيم Vuetify الدلالية (success / warning / error / info / primary / secondary)
 * ولكل حالة أيقونة نصية مرافقة كي لا يُعتمد على اللون وحده (WCAG 1.4.1).
 */

export const STATUS_DOMAINS = {
  // TeamStatusChoices
  team: {
    1: { label: "قيد التشكيل", labelKey: "gpms.status.team.1", color: "info", icon: "mdi-account-group-outline" },
    2: { label: "بانتظار تحديد القسم", labelKey: "gpms.status.team.2", color: "warning", icon: "mdi-source-branch" },
    3: { label: "بانتظار الاعتماد", labelKey: "gpms.status.team.3", color: "warning", icon: "mdi-clock-outline" },
    4: { label: "معتمد", labelKey: "gpms.status.team.4", color: "success", icon: "mdi-check-circle-outline" },
    5: { label: "قيد التنفيذ", labelKey: "gpms.status.team.5", color: "primary", icon: "mdi-progress-clock" },
    6: { label: "مكتمل", labelKey: "gpms.status.team.6", color: "success", icon: "mdi-flag-checkered" },
    7: { label: "مؤرشف", labelKey: "gpms.status.team.7", color: "secondary", icon: "mdi-archive-outline" },
    8: { label: "مرفوض", labelKey: "gpms.status.team.8", color: "error", icon: "mdi-close-circle-outline" },
  },
  // ProposalStatusChoices
  proposal: {
    1: { label: "لم يُقدَّم بعد", labelKey: "gpms.status.proposal.1", color: "secondary", icon: "mdi-file-outline" },
    2: { label: "بانتظار اعتماد الفريق", labelKey: "gpms.status.proposal.2", color: "info", icon: "mdi-account-check-outline" },
    3: { label: "بانتظار مراجعة المشرف", labelKey: "gpms.status.proposal.3", color: "warning", icon: "mdi-eye-outline" },
    4: { label: "مطلوب تعديلات", labelKey: "gpms.status.proposal.4", color: "warning", icon: "mdi-pencil-outline" },
    5: { label: "بانتظار قرار رئيس القسم", labelKey: "gpms.status.proposal.5", color: "primary", icon: "mdi-gavel" },
    6: { label: "معتمد نهائياً", labelKey: "gpms.status.proposal.6", color: "success", icon: "mdi-check-decagram-outline" },
    7: { label: "مرفوض نهائياً", labelKey: "gpms.status.proposal.7", color: "error", icon: "mdi-close-circle-outline" },
    8: { label: "موقوف لرفض الفريق", labelKey: "gpms.status.proposal.8", color: "error", icon: "mdi-pause-circle-outline" },
  },
  // PublicationStatusChoices
  publication: {
    1: { label: "مسودة", labelKey: "gpms.status.publication.1", color: "secondary", icon: "mdi-file-edit-outline" },
    2: { label: "بانتظار المراجعة المركزية", labelKey: "gpms.status.publication.2", color: "warning", icon: "mdi-clock-outline" },
    3: { label: "معتمد للنشر", labelKey: "gpms.status.publication.3", color: "info", icon: "mdi-check-outline" },
    4: { label: "منشور رسمياً", labelKey: "gpms.status.publication.4", color: "success", icon: "mdi-earth" },
    5: { label: "مرفوض", labelKey: "gpms.status.publication.5", color: "error", icon: "mdi-close-circle-outline" },
    6: { label: "مؤرشف", labelKey: "gpms.status.publication.6", color: "secondary", icon: "mdi-archive-outline" },
    7: { label: "مطلوب تعديلات", labelKey: "gpms.status.publication.7", color: "warning", icon: "mdi-pencil-outline" },
  },
  // JoinRequestStatusChoices / WithdrawalRequestStatusChoices
  request: {
    1: { label: "بانتظار المراجعة", labelKey: "gpms.status.request.1", color: "warning", icon: "mdi-clock-outline" },
    2: { label: "مقبول", labelKey: "gpms.status.request.2", color: "success", icon: "mdi-check-circle-outline" },
    3: { label: "مرفوض", labelKey: "gpms.status.request.3", color: "error", icon: "mdi-close-circle-outline" },
    4: { label: "ملغى", labelKey: "gpms.status.request.4", color: "secondary", icon: "mdi-cancel" },
    5: { label: "منتهي الصلاحية", labelKey: "gpms.status.request.5", color: "secondary", icon: "mdi-timer-off-outline" },
  },
  // SuggestionStatusChoices
  suggestion: {
    1: { label: "بانتظار المراجعة", labelKey: "gpms.status.suggestion.1", color: "warning", icon: "mdi-clock-outline" },
    2: { label: "قيد الدراسة", labelKey: "gpms.status.suggestion.2", color: "info", icon: "mdi-magnify" },
    3: { label: "مقبولة", labelKey: "gpms.status.suggestion.3", color: "success", icon: "mdi-check-circle-outline" },
    4: { label: "مرفوضة", labelKey: "gpms.status.suggestion.4", color: "error", icon: "mdi-close-circle-outline" },
    5: { label: "تحولت إلى مسودة مشروع", labelKey: "gpms.status.suggestion.5", color: "primary", icon: "mdi-folder-arrow-right-outline" },
    6: { label: "مطلوب تعديلات", labelKey: "gpms.status.suggestion.6", color: "warning", icon: "mdi-pencil-outline" },
  },
  // RoadmapStepStatusChoices
  roadmapStep: {
    1: { label: "لم يبدأ", labelKey: "gpms.status.roadmapStep.1", color: "secondary", icon: "mdi-circle-outline" },
    2: { label: "جارٍ التنفيذ", labelKey: "gpms.status.roadmapStep.2", color: "primary", icon: "mdi-progress-clock" },
    3: { label: "مكتمل", labelKey: "gpms.status.roadmapStep.3", color: "success", icon: "mdi-check-circle-outline" },
    4: { label: "متأخر", labelKey: "gpms.status.roadmapStep.4", color: "error", icon: "mdi-alert-outline" },
    5: { label: "ملغى", labelKey: "gpms.status.roadmapStep.5", color: "secondary", icon: "mdi-cancel" },
  },
  // ProgressUpdateStatusChoices
  progressUpdate: {
    1: { label: "بانتظار مراجعة المشرف", labelKey: "gpms.status.progressUpdate.1", color: "warning", icon: "mdi-clock-outline" },
    2: { label: "معتمد من المشرف", labelKey: "gpms.status.progressUpdate.2", color: "success", icon: "mdi-check-circle-outline" },
    3: { label: "مطلوب استكمال/تعديل", labelKey: "gpms.status.progressUpdate.3", color: "warning", icon: "mdi-pencil-outline" },
    4: { label: "مرفوض", labelKey: "gpms.status.progressUpdate.4", color: "error", icon: "mdi-close-circle-outline" },
  },
  // ExecutedProjectStatusChoices
  executed: {
    1: { label: "نشط", labelKey: "gpms.status.executed.1", color: "primary", icon: "mdi-progress-clock" },
    2: { label: "مكتمل", labelKey: "gpms.status.executed.2", color: "success", icon: "mdi-flag-checkered" },
    3: { label: "موقوف", labelKey: "gpms.status.executed.3", color: "warning", icon: "mdi-pause-circle-outline" },
    4: { label: "ملغى", labelKey: "gpms.status.executed.4", color: "secondary", icon: "mdi-cancel" },
  },
};

const FALLBACK = { label: "غير محدد", labelKey: "gpms.status.unknown", color: "secondary", icon: "mdi-help-circle-outline" };

export function getStatusMeta(domain, value, t = null) {
  const table = STATUS_DOMAINS[domain];
  const entry = (table && table[value]) || FALLBACK;
  if (typeof t === "function" && entry.labelKey) {
    const translated = t(entry.labelKey);
    if (translated && translated !== entry.labelKey) {
      return { ...entry, label: translated };
    }
  }
  return entry;
}

export const WORKFLOWS = {
  team: {
    main: [1, 2, 3, 4, 5, 6, 7],
    off: [8],
  },
  proposal: {
    main: [1, 2, 3, 5, 6],
    off: [4, 7, 8],
  },
  publication: {
    main: [1, 2, 3, 4, 6],
    off: [5, 7],
  },
};
