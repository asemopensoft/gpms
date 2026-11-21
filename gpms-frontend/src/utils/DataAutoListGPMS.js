// GPMS-specific auto list data for InitializationView & Dynamic Forms
// يربط الحقول المرجعية (fk_*) وحقول الحالات بقوائمها الديناميكية من الـ Backend

export default function DataAutoListGPMS(param) {
  return {
    fk_output_type: {
      url: "gpms/output-type/",
      id: "id",
      name: "name_ar",
    },
    fk_track: {
      url: "gpms/project-track/",
      id: "id",
      name: "name_ar",
    },
    fk_difficulty: {
      url: "gpms/difficulty-level/",
      id: "id",
      name: "name_ar",
    },
    fk_sector: {
      url: "gpms/target-sector/",
      id: "id",
      name: "name_ar",
    },
    fk_project: {
      url: "gpms/suggested-project/",
      id: "id",
      name: "title",
    },
    fk_suggested_project: {
      url: "gpms/suggested-project/",
      id: "id",
      name: "title",
    },
    fk_team: {
      url: "gpms/team/",
      id: "id",
      name: "project_title",
    },
    fk_member: {
      url: "gpms/team-member/",
      id: "id",
      name: "student_name",
    },
    fk_proposal: {
      url: "gpms/proposal/",
      id: "id",
      name: "title",
    },
    fk_set: {
      url: "gpms/criteria-set/",
      id: "id",
      name: "name_ar",
    },
    fk_criteria_set: {
      url: "gpms/criteria-set/",
      id: "id",
      name: "name_ar",
    },
    fk_template: {
      url: "gpms/roadmap-template/",
      id: "id",
      name: "title_ar",
    },
    fk_yearly_roadmap: {
      url: "gpms/yearly-roadmap/",
      id: "id",
      name: "template_name",
    },
    fk_yearly_roadmap_phase: {
      url: "gpms/yearly-roadmap-phase/",
      id: "id",
      name: "title_ar",
    },
    fk_category: {
      url: "gpms/faq-category/",
      id: "id",
      name: "name_ar",
    },
    publication_status: {
      id: "id",
      name: "name",
      list: [
        { id: 1, name: "مسودة" },
        { id: 2, name: "بانتظار المراجعة المركزية" },
        { id: 3, name: "معتمد للنشر" },
        { id: 4, name: "منشور" },
        { id: 5, name: "مرفوض" },
        { id: 6, name: "مؤرشف" },
        { id: 7, name: "مطلوب تعديلات" },
      ],
    },
  };
}
