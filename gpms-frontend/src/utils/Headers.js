import i18n from "@/plugins/i18n";

const userHeaders = [
  { title_ar: "الاسم الأول", title_en: "First Name", key: "first_name" },
  { title_ar: "الاسم الأخير", title_en: "Last Name", key: "last_name" },
  { title_ar: "اسم المستخدم", title_en: "Username", key: "username" },
  { title_ar: "البريد الإلكتروني", title_en: "Email", key: "email" },
  { title_ar: "نوع المستخدم", title_en: "User Type", key: "fk_user_type__name_ar" },
  { title_ar: "المجموعات", title_en: "Groups", key: "groups_names" },
  { title_ar: "الحالة", title_en: "Status", key: "is_active", type: "Boolean" },
  { title_ar: "العمليات", title_en: "Actions", key: "operation" },
];

const userTypeHeaders = [
  { title_ar: "النوع الرئيسي", title_en: "Parent Type", key: "fk_parent_user_type__name_ar" },
  { title_ar: "الاسم بالعربي", title_en: "Arabic Name", key: "name_ar" },
  { title_ar: "الاسم بالإنجليزية", title_en: "English Name", key: "name_en" },
  { title_ar: "الحالة", title_en: "Status", key: "is_active", type: "Boolean" },
];

const groupHeaders = [
  { title_ar: "اسم المجموعة", title_en: "Group Name", key: "name" },
  { title_ar: "الوصف", title_en: "Description", key: "description" },
  { title_ar: "الحالة", title_en: "Status", key: "is_active", type: "Boolean" },
];

const headerDefinitions = {
  // ══════════════════════════════════════════════════════════════
  // OpenSoft Core System & User Management Screens
  // ══════════════════════════════════════════════════════════════
  "tenant-migration-dashboard": [
    { title_ar: "اسم الحزمة", title_en: "Package Name", align: "start", key: "package_name", sortable: true },
    { title_ar: "المستخدم", title_en: "User", align: "start", key: "user", sortable: true },
    { title_ar: "النوع", title_en: "Type", align: "center", key: "migration_type", sortable: true },
    { title_ar: "الحالة", title_en: "Status", align: "center", key: "status", sortable: true },
    { title_ar: "التقدم", title_en: "Progress", align: "center", key: "progress_percentage", sortable: true },
    { title_ar: "التاريخ والوقت", title_en: "Date & Time", align: "center", key: "created_at", sortable: true },
    { title_ar: "الحجم", title_en: "Size", align: "center", key: "file_size", sortable: true },
    { title_ar: "الإجراءات", title_en: "Actions", align: "center", key: "action", sortable: false },
  ],
  country: [
    { title_ar: "الاسم بالعربية", title_en: "Arabic Name", key: "name_ar" },
    { title_ar: "الاسم بالإنجليزية", title_en: "English Name", key: "name_en" },
    { title_ar: "الجنسية بالعربية", title_en: "Nationality (AR)", key: "nationality_name_ar" },
    { title_ar: "الجنسية بالإنجليزية", title_en: "Nationality (EN)", key: "nationality_name_en" },
    { title_ar: "الرمز", title_en: "Code", key: "code" },
  ],
  users: userHeaders,
  "gpms-users": userHeaders,
  "user-type": userTypeHeaders,
  "gpms-user-types": userTypeHeaders,
  groups: groupHeaders,
  "gpms-groups": groupHeaders,

  // ══════════════════════════════════════════════════════════════
  // GPMS Bilingual Table Headers
  // ══════════════════════════════════════════════════════════════
  "gpms-suggested-projects": [
    { title_ar: "رقم المشروع", title_en: "Project No.", key: "number" },
    { title_ar: "عنوان المشروع", title_en: "Project Title", key: "title" },
    { title_ar: "نوع المخرج", title_en: "Output Type", key: "output_type_name" },
    { title_ar: "المسار الإرشادي", title_en: "Technical Track", key: "track_name" },
    { title_ar: "الصعوبة", title_en: "Difficulty", key: "difficulty_name" },
    { title_ar: "الحد الأدنى", title_en: "Min Size", key: "min_team_size" },
    { title_ar: "الحد الأقصى", title_en: "Max Size", key: "max_team_size" },
    { title_ar: "منشور", title_en: "Published", key: "is_published", type: "Boolean" },
    { title_ar: "الحالة", title_en: "Status", key: "status_label" },
  ],
  "gpms-executed-projects": [
    { title_ar: "عنوان المشروع", title_en: "Project Title", key: "title" },
    { title_ar: "الفرع", title_en: "Branch", key: "branch_name" },
    { title_ar: "الحالة", title_en: "Status", key: "status_label" },
    { title_ar: "الدرجة النهائية", title_en: "Final Score", key: "final_score" },
    { title_ar: "تاريخ الاكتمال", title_en: "Completed At", key: "completed_at" },
  ],
  "gpms-teams": [
    { title_ar: "رقم الفريق", title_en: "Team ID", key: "id" },
    { title_ar: "المشروع", title_en: "Project", key: "project_title" },
    { title_ar: "المشرف الأكاديمي", title_en: "Academic Supervisor", key: "supervisor_name" },
    { title_ar: "الفرع", title_en: "Branch", key: "branch_name" },
    { title_ar: "حالة الفريق", title_en: "Team Status", key: "status_label" },
    { title_ar: "الأعضاء النشطين", title_en: "Active Members", key: "active_members_count" },
    { title_ar: "السعة القصوى", title_en: "Max Capacity", key: "capacity_snapshot" },
    { title_ar: "تاريخ الإنشاء", title_en: "Created At", key: "created_at" },
  ],
  "gpms-team-members": [
    { title_ar: "الفريق", title_en: "Team", key: "team_label" },
    { title_ar: "اسم الطالب", title_en: "Student Name", key: "student_name" },
    { title_ar: "ممثل الفريق", title_en: "Representative", key: "is_representative", type: "Boolean" },
    { title_ar: "الحالة", title_en: "Status", key: "status_label" },
    { title_ar: "تاريخ الانضمام", title_en: "Joined At", key: "joined_at" },
  ],
  "gpms-join-requests": [
    { title_ar: "الفريق المطلوب", title_en: "Target Team", key: "team_label" },
    { title_ar: "اسم الطالب", title_en: "Student Name", key: "student_name" },
    { title_ar: "حالة الطلب", title_en: "Request Status", key: "status_label" },
    { title_ar: "تاريخ التقديم", title_en: "Submitted At", key: "submitted_at" },
    { title_ar: "السبب", title_en: "Reason", key: "decision_reason" },
  ],
  "gpms-withdrawal-requests": [
    { title_ar: "الفريق", title_en: "Team", key: "team_label" },
    { title_ar: "اسم الطالب", title_en: "Student Name", key: "student_name" },
    { title_ar: "سبب الانسحاب", title_en: "Withdrawal Reason", key: "reason" },
    { title_ar: "حالة الطلب", title_en: "Request Status", key: "status_label" },
  ],
  "gpms-team-decisions": [
    { title_ar: "الفريق", title_en: "Team", key: "team_label" },
    { title_ar: "القرار", title_en: "Decision", key: "decision_label" },
    { title_ar: "السبب", title_en: "Reason", key: "reason" },
    { title_ar: "هل هو استثناء؟", title_en: "Override?", key: "is_override", type: "Boolean" },
  ],
  "gpms-student-suggestions": [
    { title_ar: "عنوان الفكرة", title_en: "Idea Title", key: "title" },
    { title_ar: "اسم الطالب", title_en: "Student Name", key: "student_name" },
    { title_ar: "نوع المخرج", title_en: "Output Type", key: "output_type_name" },
    { title_ar: "المسار", title_en: "Track", key: "track_name" },
    { title_ar: "الحالة", title_en: "Status", key: "status_label" },
    { title_ar: "تاريخ التقديم", title_en: "Submitted At", key: "created_at" },
  ],
  "gpms-proposals": [
    { title_ar: "عنوان خطة المشروع", title_en: "Proposal Title", key: "title" },
    { title_ar: "الفريق", title_en: "Team", key: "team_label" },
    { title_ar: "الحالة", title_en: "Status", key: "status_label" },
    { title_ar: "الإصدار الحالي", title_en: "Current Version", key: "current_version" },
  ],
  "gpms-proposal-versions": [
    { title_ar: "خطة المشروع", title_en: "Proposal", key: "proposal_title" },
    { title_ar: "رقم النسخة", title_en: "Version No.", key: "version_number" },
    { title_ar: "بيان المشكلة", title_en: "Problem Statement", key: "problem_statement" },
    { title_ar: "تاريخ الإرسال", title_en: "Submitted At", key: "submitted_at" },
  ],
  "gpms-proposal-reviews": [
    { title_ar: "خطة المشروع", title_en: "Proposal", key: "proposal_title" },
    { title_ar: "القرار", title_en: "Decision", key: "decision_label" },
    { title_ar: "الدرجة", title_en: "Score", key: "score" },
    { title_ar: "الملاحظات", title_en: "Notes", key: "review_notes" },
  ],
  "gpms-journey-steps": [
    { title_ar: "الترتيب", title_en: "Order", key: "order" },
    { title_ar: "عنوان الخطوة", title_en: "Step Title", key: "title_ar" },
    { title_ar: "المدة", title_en: "Duration", key: "duration" },
    { title_ar: "منشور", title_en: "Published", key: "is_published", type: "Boolean" },
  ],
  "gpms-criteria-sets": [
    { title_ar: "اسم المجموعة", title_en: "Set Name", key: "name_ar" },
    { title_ar: "نوع المخرج", title_en: "Output Type", key: "output_type_name" },
    { title_ar: "الإصدار", title_en: "Version", key: "version" },
    { title_ar: "منشورة", title_en: "Published", key: "is_published", type: "Boolean" },
  ],
  "gpms-selection-criteria": [
    { title_ar: "المجموعة", title_en: "Criteria Set", key: "fk_set" },
    { title_ar: "اسم المعيار", title_en: "Criterion Name", key: "name_ar" },
    { title_ar: "الوزن (%)", title_en: "Weight (%)", key: "weight" },
    { title_ar: "الترتيب", title_en: "Order", key: "order" },
  ],
  "gpms-roadmap-templates": [
    { title_ar: "عنوان القالب", title_en: "Template Title", key: "title_ar" },
    { title_ar: "نوع المخرج", title_en: "Output Type", key: "output_type_name" },
    { title_ar: "المسار", title_en: "Track", key: "track_name" },
    { title_ar: "افتراضي", title_en: "Default", key: "is_default", type: "Boolean" },
  ],
  "gpms-master-roadmap-phases": [
    { title_ar: "الترتيب", title_en: "Order", key: "order" },
    { title_ar: "عنوان المرحلة", title_en: "Phase Title", key: "title_ar" },
    { title_ar: "المدة بالأيام", title_en: "Duration (Days)", key: "duration_days" },
  ],
  "gpms-yearly-roadmaps": [
    { title_ar: "القالب", title_en: "Template", key: "template_name" },
    { title_ar: "السنة الأكاديمية", title_en: "Academic Year", key: "academic_year_name" },
    { title_ar: "مخصصة", title_en: "Customized", key: "is_customized", type: "Boolean" },
  ],
  "gpms-yearly-roadmap-phases": [
    { title_ar: "الترتيب", title_en: "Order", key: "order" },
    { title_ar: "عنوان المرحلة", title_en: "Phase Title", key: "title_ar" },
    { title_ar: "تاريخ البداية", title_en: "Start Date", key: "start_date" },
    { title_ar: "تاريخ النهاية", title_en: "End Date", key: "end_date" },
  ],
  "gpms-team-progress-updates": [
    { title_ar: "الفريق", title_en: "Team", key: "team_label" },
    { title_ar: "المرحلة", title_en: "Phase", key: "phase_title" },
    { title_ar: "نسبة الإنجاز", title_en: "Progress (%)", key: "progress_percent" },
    { title_ar: "الحالة", title_en: "Status", key: "status_label" },
  ],
  "gpms-shared-services": [
    { title_ar: "اسم الخدمة", title_en: "Service Name", key: "name_ar" },
    { title_ar: "الاسم بالإنجليزية", title_en: "English Name", key: "name_en" },
    { title_ar: "خدمة مستقبلية؟", title_en: "Future Service?", key: "is_future", type: "Boolean" },
    { title_ar: "الترتيب", title_en: "Order", key: "order" },
  ],
  "gpms-output-types": [
    { title_ar: "الترتيب", title_en: "Order", key: "order" },
    { title_ar: "نوع المخرج", title_en: "Output Type", key: "name_ar" },
    { title_ar: "البادئة", title_en: "Code Prefix", key: "code_prefix" },
    { title_ar: "اللون", title_en: "Color", key: "color" },
  ],
  "gpms-project-tracks": [
    { title_ar: "المسار الإرشادي", title_en: "Technical Track", key: "name_ar" },
    { title_ar: "الاسم بالإنجليزية", title_en: "English Name", key: "name_en" },
    { title_ar: "اللون", title_en: "Color", key: "color" },
  ],
  "gpms-track-specializations": [
    { title_ar: "المسار", title_en: "Track", key: "track_name" },
    { title_ar: "معرف التخصص", title_en: "Specialization ID", key: "fk_specialization_id" },
  ],
  "gpms-difficulty-levels": [
    { title_ar: "الترتيب", title_en: "Order", key: "order" },
    { title_ar: "مستوى الصعوبة", title_en: "Difficulty Level", key: "name_ar" },
    { title_ar: "اللون", title_en: "Color", key: "color" },
  ],
  "gpms-target-sectors": [
    { title_ar: "القطاع المستهدف", title_en: "Target Sector", key: "name_ar" },
    { title_ar: "الاسم بالإنجليزية", title_en: "English Name", key: "name_en" },
    { title_ar: "اللون", title_en: "Color", key: "color" },
  ],
  "gpms-tags": [
    { title_ar: "الوسم", title_en: "Tag", key: "name" },
    { title_ar: "اللون", title_en: "Color", key: "color" },
    { title_ar: "الوصف", title_en: "Description", key: "description" },
  ],
  "gpms-faqs": [
    { title_ar: "التصنيف", title_en: "Category", key: "category_name" },
    { title_ar: "السؤال", title_en: "Question", key: "question_ar" },
    { title_ar: "منشور", title_en: "Published", key: "is_published", type: "Boolean" },
    { title_ar: "الترتيب", title_en: "Order", key: "order" },
  ],
  "gpms-faq-categories": [
    { title_ar: "الاسم بالعربية", title_en: "Arabic Name", key: "name_ar" },
    { title_ar: "الاسم بالإنجليزية", title_en: "English Name", key: "name_en" },
    { title_ar: "الترتيب", title_en: "Order", key: "order" },
  ],
  "gpms-content-pages": [
    { title_ar: "العنوان", title_en: "Title", key: "title_ar" },
    { title_ar: "المعرف", title_en: "Slug", key: "slug" },
    { title_ar: "منشور", title_en: "Published", key: "is_published", type: "Boolean" },
  ],
  "gpms-announcements": [
    { title_ar: "العنوان", title_en: "Title", key: "title_ar" },
    { title_ar: "منشور", title_en: "Published", key: "is_published", type: "Boolean" },
    { title_ar: "تاريخ الإنشاء", title_en: "Created At", key: "created_at" },
  ],
  "gpms-contact-inquiries": [
    { title_ar: "المرسل", title_en: "Sender", key: "sender_name" },
    { title_ar: "الموضوع", title_en: "Subject", key: "subject" },
    { title_ar: "الحالة", title_en: "Status", key: "status_label" },
    { title_ar: "تاريخ الإرسال", title_en: "Created At", key: "created_at" },
  ],
  "gpms-ecosystem-nodes": [
    { title_ar: "الاسم بالعربية", title_en: "Arabic Name", key: "name_ar" },
    { title_ar: "الاسم بالإنجليزية", title_en: "English Name", key: "name_en" },
    { title_ar: "الترتيب", title_en: "Order", key: "order" },
  ],
  "gpms-user-role-assignments": [
    { title_ar: "معرف المستخدم", title_en: "User ID", key: "ums_user_id" },
    { title_ar: "الدور", title_en: "Role", key: "role" },
    { title_ar: "الفرع", title_en: "Branch", key: "fk_branch" },
    { title_ar: "نشط", title_en: "Active", key: "is_active", type: "Boolean" },
  ],
  "gpms-system-settings": [
    { title_ar: "مفتاح الإعداد", title_en: "Setting Key", key: "key" },
    { title_ar: "الوصف", title_en: "Description", key: "description" },
    { title_ar: "القيمة", title_en: "Value", key: "value" },
  ],
  "gpms-audit-logs": [
    { title_ar: "المستخدم", title_en: "Actor", key: "fk_actor_user_id" },
    { title_ar: "الإجراء", title_en: "Action", key: "action" },
    { title_ar: "نوع الكيان", title_en: "Entity Type", key: "entity_type" },
    { title_ar: "معرف الكيان", title_en: "Entity ID", key: "entity_id" },
    { title_ar: "التاريخ", title_en: "Date", key: "created_at" },
  ],
  "gpms-supervision-meetings": [
    { title_ar: "رقم الاجتماع", title_en: "Meeting #", key: "meeting_number" },
    { title_ar: "الفريق", title_en: "Team", key: "team_label" },
    { title_ar: "التاريخ", title_en: "Date", key: "meeting_date" },
    { title_ar: "الموضوع", title_en: "Topic", key: "topic" },
    { title_ar: "تعثر", title_en: "At Risk", key: "is_at_risk", type: "Boolean" },
  ],
  "gpms-defense": [
    { title_ar: "الفريق", title_en: "Team", key: "team_label" },
    { title_ar: "اللجنة", title_en: "Committee", key: "committee_name" },
    { title_ar: "التاريخ", title_en: "Date", key: "scheduled_date" },
    { title_ar: "القاعة", title_en: "Location", key: "location" },
    { title_ar: "الحالة", title_en: "Status", key: "status_label" },
  ],
  "gpms-defense-committees": [
    { title_ar: "الفريق", title_en: "Team", key: "team_label" },
    { title_ar: "اسم اللجنة", title_en: "Committee Name", key: "name" },
    { title_ar: "عدد الأعضاء", title_en: "Members", key: "members_count" },
    { title_ar: "معتمدة", title_en: "Confirmed", key: "is_confirmed", type: "Boolean" },
  ],
  "gpms-grading": [
    { title_ar: "الفريق", title_en: "Team", key: "team_label" },
    { title_ar: "المخطط", title_en: "Scheme", key: "scheme_name" },
    { title_ar: "المجموع الموزون", title_en: "Weighted Total", key: "weighted_total" },
    { title_ar: "الحالة", title_en: "Status", key: "status_label" },
  ],
  "gpms-grade-schemes": [
    { title_ar: "الاسم بالعربية", title_en: "Arabic Name", key: "name_ar" },
    { title_ar: "وزن المشرف", title_en: "Supervisor %", key: "supervisor_weight" },
    { title_ar: "وزن النصفي", title_en: "Midterm %", key: "midterm_weight" },
    { title_ar: "وزن المناقشة", title_en: "Defense %", key: "defense_weight" },
    { title_ar: "نشط", title_en: "Active", key: "is_active", type: "Boolean" },
  ],
  "gpms-student-grades": [
    { title_ar: "الطالب", title_en: "Student", key: "student_name" },
    { title_ar: "المشروع", title_en: "Project", key: "project_title" },
    { title_ar: "الدرجة النهائية", title_en: "Final Score", key: "final_score" },
    { title_ar: "التقدير", title_en: "Letter Grade", key: "letter_grade" },
  ],
  "gpms-notifications": [
    { title_ar: "العنوان", title_en: "Title", key: "title_ar" },
    { title_ar: "التصنيف", title_en: "Category", key: "category_label" },
    { title_ar: "مقروء", title_en: "Read", key: "is_read", type: "Boolean" },
    { title_ar: "التاريخ", title_en: "Date", key: "created_at" },
  ],
  "gpms-team-invitations": [
    { title_ar: "الفريق", title_en: "Team", key: "team_label" },
    { title_ar: "الطالب المدعو", title_en: "Invited Student", key: "invited_student_name" },
    { title_ar: "الحالة", title_en: "Status", key: "status_label" },
  ],
};

function localizeColumn(col, isEn) {
  const title = isEn
    ? col.title_en || col.title_ar || col.title || ""
    : col.title_ar || col.title || col.title_en || "";
  const out = { ...col, title };
  delete out.title_ar;
  delete out.title_en;
  return out;
}

function getActiveLocale() {
  const loc = i18n?.global?.locale;
  if (typeof loc === "string") return loc;
  if (loc && typeof loc.value === "string") return loc.value;
  return "ar";
}

const headers = new Proxy(headerDefinitions, {
  get(target, prop, receiver) {
    if (
      typeof prop === "string" &&
      Object.prototype.hasOwnProperty.call(target, prop)
    ) {
      const isEn = getActiveLocale() === "en";
      return target[prop].map((col) => localizeColumn(col, isEn));
    }
    return Reflect.get(target, prop, receiver);
  },
});

export default headers;
