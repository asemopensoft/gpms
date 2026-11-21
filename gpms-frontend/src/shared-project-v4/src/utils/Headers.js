import i18n from "@/plugins/i18n";
import { state } from "@/store/state";

const headers = {
  // العملات
  currency: [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("code"), key: "code" },
    { title: i18n.global.t("description"), key: "description" },
  ],
  // انواع الوثائف
  "document-type": [
    { title: i18n.global.t("documentname"), key: "name_ar" },
    { title: i18n.global.t("documentEname"), key: "name_en" },
    { title: i18n.global.t("code"), key: "code" },
    { title: i18n.global.t("section"), key: "category__display" },
    { title: i18n.global.t("describtion"), key: "description" },
    { title: i18n.global.t("is_active"), key: "is_active", type: "Boolean" },
  ],
  // أنواع الموهلات
  "qualification-type": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
  ],
  "sync-groups": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
  ],
  "results-record": [
    { title: i18n.global.t("name"), key: "name__display" },
    { title: i18n.global.t("code"), key: "code" },
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar" },
  ],
  conditions: [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("note"), key: "description" },
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar" },
  ],
  "grading-patterns": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("note"), key: "description" },
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar" },
  ],
  "study-grouping": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("grouping_type"), key: "fk_grouping_type__name_ar" },
    { title: i18n.global.t("group_number"), key: "group_no" },
    { title: i18n.global.t("capacity"), key: "capacity" },
    { title: i18n.global.t("note"), key: "description" },
    {
      title: i18n.global.t("branch"),
      key: "fk_grouping_type__fk_branch__name",
      sortable: false,
    },
  ],
  "types-of-groups": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar" },
  ],

  action: [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar" },
  ],

  "estimat-type": [
    { title: i18n.global.t("name"), key: "name" },
    { title: i18n.global.t("name_en"), key: "name_en" },
  ],
  notes: [
    { title: i18n.global.t("note"), key: "note" },
    { title: i18n.global.t("first_name"), key: "fk_user__first_name" },
    { title: i18n.global.t("date"), key: "date", show: false },
    { title: i18n.global.t("is_active"), key: "is_active", type: "check" },
  ],
  "accommodation-group": [
    { title: i18n.global.t("group_name_ar"), key: "name_ar" },
    { title: i18n.global.t("group_name_en"), key: "name_en" },
    { title: i18n.global.t("status"), key: "status", type: "check" },
  ],
  attachment: [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("building"), key: "fk_building__name_ar" },
  ],
  "talent-view": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
  ],
  "annual-leave": [
    { title: i18n.global.t("occasion"), key: "occasion" },
    { title: i18n.global.t("date"), key: "date" },
  ],
  "sending-party": [
    { title: i18n.global.t("sending_party"), key: "entity" },
    { title: i18n.global.t("description"), key: "discrption" },
    { title: i18n.global.t("phone_number"), key: "phone_no" },
  ],
  "activity-group": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    {
      title: i18n.global.t("ActiGroFilt"),
      key: "fk_activity_filter_group__filter_name",
    },
  ],
  "activity-type": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    {
      title: i18n.global.t("activityclassification"),
      key: "fk_activity_classification__name_ar",
    },
  ],
  "activity-classification": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
  ],
  "follower-data": [
    { title: i18n.global.t("name"), key: "name" },
    { title: i18n.global.t("adjective"), key: "representative" },
    { title: i18n.global.t("phone_number"), key: "phone_number" },
  ],
  // 1 انواع البدلات
  compensation: [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("describtion"), key: "description" },
  ],
  // 2 دورات التدريبية
  course: [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("start_date"), key: "start_date" },
    { title: i18n.global.t("end_date"), key: "end_date" },
    { title: i18n.global.t("place"), key: "place" },
    { title: i18n.global.t("training_provider"), key: "training_provider" },
    { title: i18n.global.t("describtion"), key: "description" },
  ],
  // 4 انواع التخفيضات
  "discount-type": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("describtion"), key: "description" },
  ],
  // 5 انواع الاعمال
  "job-type": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("describtion"), key: "description" },
  ],
  // 6  انواع الاجازات
  "leave-type": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("describtion"), key: "description" },
    { title: i18n.global.t("annual_qoute"), key: "annual_qoute" },
  ],
  // 7 انواع التقييم
  "rating-type": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("describtion"), key: "description" },
  ],
  // 8 انواع المكافآت
  "reward-type": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("describtion"), key: "description" },
  ],
  // 14 بدلات الموظف
  "employee-compensation": [
    { title: i18n.global.t("employee_name"), key: "employee_name" },
    { title: i18n.global.t("copmensationtype"), key: "copmensation_type" },
    { title: i18n.global.t("amount"), key: "amount" },
  ],
  // 16 قسم الموظف
  "employee-department": [
    { title: i18n.global.t("employee_name"), key: "employee_name" },
    { title: i18n.global.t("employeedepartment"), key: "department_name" },
    { title: i18n.global.t("jobtype"), key: "job_name" },
  ],
  // 19 المكافآت
  reward: [
    { title: i18n.global.t("employee_name"), key: "employee_name" },
    { title: i18n.global.t("rewardtype"), key: "reward_type" },
    { title: i18n.global.t("amount"), key: "amount" },
  ],
  // 20 معدل المبلغ في الساعة
  "salary-orhourly-rate-ordaliy": [
    { title: i18n.global.t("employee_name"), key: "employee_name" },
    { title: i18n.global.t("fk_currency"), key: "currency_name" },
    { title: i18n.global.t("hour_price"), key: "hour_price" },
    { title: i18n.global.t("hours_count"), key: "hour_count" },
    { title: i18n.global.t("is_hours_official"), key: "is_hours_official" },
  ],
  // 22  اسباب ترك العمل
  "departure-reason": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("description"), key: "description" },
  ],
  // 23 العهد للموظف
  covenant: [
    { title: i18n.global.t("employee_name"), key: "employee_name" },
    { title: i18n.global.t("employee_name_office"), key: "employee_name" },
    { title: i18n.global.t("is_received"), key: "is_received" },
    { title: i18n.global.t("is_returned"), key: "is_returned" },
    { title: i18n.global.t("date"), key: "date" },
    { title: i18n.global.t("amount"), key: "amount" },
    { title: i18n.global.t("covenant"), key: "covenant" },
  ],

  // انواع الترقيم الاكاديمي
  "academic-number-type": [
    {
      title: i18n.global.t("numbering_source"),
      key: "numbering_source__display",
      sortable: false,
    },
    { title: i18n.global.t("number_of_cells"), key: "number_of_cells" },
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("start_from"), key: "start_from" },
    { title: i18n.global.t("end_to"), key: "end_to" },
  ],

  "academic-year": [
    {
      title: i18n.global.t("numberingbumper"),
      key: "numbering_source__display",
    },
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("numberofcells"), key: "number_of_cells" },
    { title: i18n.global.t("startingfrom"), key: "start_from" },
    { title: i18n.global.t("endup"), key: "to" },
    { title: i18n.global.t("order"), key: "order" },
  ],
  "base-subject": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("code"), key: "subject_code" },
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar" },
  ],
  "college-view": [
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar" },
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en", show: false },
    { title: i18n.global.t("college_no"), key: "college_no", show: false },
    { title: i18n.global.t("max_failure_years"), key: "max_failure_years" },
    { title: i18n.global.t("highest_level"), key: "highest_level" },
    { title: i18n.global.t("first_year"), key: "first_year", show: false },
    {
      title: i18n.global.t("fk_currency"),
      key: "fk_currency__name_ar",
      show: false,
    },
    { title: i18n.global.t("fee"), key: "fee", show: false },
    {
      title: i18n.global.t("specializations"),
      key: "specialization_name",
      sortable: false,
    },
    {
      title: i18n.global.t("has_general_specialization"),
      key: "has_general_specialization",
    },
    { title: i18n.global.t("active_college"), key: "is_active" },
  ],
  "academic-number-sysytem": [
    {
      title: i18n.global.t("numberingbumper"),
      key: "numbering_source__display",
    },
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("numberofcells"), key: "number_of_cells" },
    { title: i18n.global.t("startingfrom"), key: "start_from" },
    { title: i18n.global.t("endup"), key: "to" },
  ],
  "section-view": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("section_code"), key: "section_code" },
  ],
  "differentiation-schedule": [
    {
      title: i18n.global.t("grouping"),
      key: "differentiation_group",
      sortable: false,
    },
    {
      title: i18n.global.t("fk_program"),
      key: "fk_program_display",
      sortable: false,
    },
    {
      title: i18n.global.t("fk_exam_hall"),
      key: "exam_hall_name",
      sortable: false,
    },
    {
      title: i18n.global.t("fk_period_time"),
      key: "period_time",
      sortable: false,
    },
    { title: i18n.global.t("exam_date"), key: "exam_date" },
  ],

  "specialization-view": [
    { title: i18n.global.t("section"), key: "fk_section__name_ar" },
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("specialization_code"), key: "specialization_code" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    {
      title: i18n.global.t("fk_educational_levels"),
      key: "fk_educational_levels__name_ar",
    },
    {
      title: i18n.global.t("number_of_levels"),
      key: "number_of_levels__display",
      show: false,
    },
    {
      title: i18n.global.t("specialization_no"),
      key: "specialization_no",
      show: false,
    },
    {
      title: i18n.global.t("max_failure_years"),
      key: "max_failure_years",
      show: false,
    },
    {
      title: i18n.global.t("max_failure_subjects"),
      key: "max_failure_subjects",
      show: false,
    },
    {
      title: i18n.global.t("number_of_semester_each_level"),
      key: "number_of_semester_each_level__display",
    },
    {
      title: i18n.global.t("have_mandatory_specialization"),
      key: "have_mandatory_specialization",
      show: false,
    },
    {
      title: i18n.global.t("fk_mandatory_major"),
      key: "fk_mandatory_major__name_ar",
      show: false,
    },
    {
      title: i18n.global.t("is_student_takes_second_round_in_all_years"),
      key: "is_student_takes_second_round_in_all_years",
      show: false,
    },
    { title: i18n.global.t("is_general"), key: "is_general", show: false },
    {
      title: i18n.global.t("start_from_level"),
      key: "start_from_level__display",
    },
    {
      title: i18n.global.t("specialization_no"),
      key: "specialization_no",
      show: false,
    },
    { title: i18n.global.t("capacity"), key: "capacity", show: false },
    {
      title: i18n.global.t("fk_currency"),
      key: "fk_currency__name_ar",
      show: false,
    },
    { title: i18n.global.t("fee"), key: "fee", show: false },
  ],
  building: [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("buildingnumber"), key: "building_no" },
    { title: i18n.global.t("street"), key: "fk_address__street" },
    {
      title: i18n.global.t("region_name"),
      key: "fk_address__fk_region__name_ar",
    },
    { title: i18n.global.t("numberoffloors"), key: "number_of_floors" },
    { title: i18n.global.t("is_active"), key: "is_active" },
  ],
  halls: [
    { title: i18n.global.t("building"), key: "fk_building__name_ar" },
    { title: i18n.global.t("name"), key: "name" },
    {
      title: i18n.global.t("venue_type"),
      key: "venue_type__name",
      sortable: false,
    },
    { title: i18n.global.t("hall_no"), key: "hall_no" },
    { title: i18n.global.t("floor"), key: "floor" },
    { title: i18n.global.t("numberofseats"), key: "number_of_seats" },
    { title: i18n.global.t("is_active"), key: "is_active" },
  ],
  "out-exam-venue": [
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar", show: false },
    { title: i18n.global.t("name"), key: "name" },
    {
      title: i18n.global.t("venue_type"),
      key: "venue_type_display",
      sortable: false,
    },
    { title: i18n.global.t("building"), key: "building" },
    { title: i18n.global.t("floor"), key: "floor" },
    { title: i18n.global.t("code"), key: "code" },
    { title: i18n.global.t("has_projector"), key: "has_projector" },
    {
      title: i18n.global.t("has_air_conditioning"),
      key: "has_air_conditioning",
    },
    { title: i18n.global.t("is_available"), key: "is_available" },
  ],
  TypeOfHighSchool: [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar" },
  ],
  estimate: [
    {
      title: i18n.global.t("estimates_type"),
      key: "fk_grading_system__name_ar",
    },
    { title: i18n.global.t("evalution"), key: "name__display" },
    { title: i18n.global.t("min_value"), key: "gte" },
    { title: i18n.global.t("max_value"), key: "lt" },
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar" },
    { title: i18n.global.t("displacement_degree"), key: "displacement_degree" },
    { title: i18n.global.t("note"), key: "description" },
  ],
  "grading-system": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("grade_total"), key: "grade_total" },
    { title: i18n.global.t("success_grade"), key: "success_grade" },
    {
      title: i18n.global.t("grade_system_type"),
      key: "grade_system_type_name",
      sortable: false,
    },
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar" },
  ],
  "batch-view": [
    {
      title: i18n.global.t("batch_no"),
      key: "batch_no",
    },
    {
      title: i18n.global.t("college"),
      key: "fk_specialization__fk_college__name_ar",
    },
    {
      title: i18n.global.t("specialization"),
      key: "fk_specialization__name_ar",
    },
    {
      title: i18n.global.t("academic_year"),
      key: "fk_academic_year__year_m",
    },

    {
      title: i18n.global.t("student_no"),
      key: "student_batch_count",
      sortable: false,
    },
    {
      title: i18n.global.t("has_automatic_academic_numbering"),
      key: "has_automatic_academic_numbering",
      sortable: false,
    },
    {
      title: i18n.global.t("academic_number_system"),
      key: "fk_academic_number_system__name_ar",
      sortable: false,
    },
    // {
    //   title: i18n.global.t("academic_number_system"),
    //   key: "fk_academic_number_system__name_ar",
    //   sortable: false,
    // },
    {
      title: i18n.global.t("graduates"),
      key: "graduates",
    },
  ],
  "level-view": [
    {
      title: i18n.global.t("batch_year"),
      key: "fk_academic_year__year_m",
    },
    {
      title: i18n.global.t("level"),
      key: "level_display",
      sortable: false,
    },
    {
      title: i18n.global.t("allowed_failure_subjects"),
      key: "allowed_failure_subjects",
    },
    {
      title: i18n.global.t("current_level"),
      key: "is_current",
    },
  ],
  "semester-view": [
    {
      title: i18n.global.t("semester"),
      key: "semester_display",
      sortable: false,
    },
    {
      title: i18n.global.t("is_locked"),
      key: "is_locked",
    },
    {
      title: i18n.global.t("is_last_semester_for_level"),
      key: "is_last_semester_for_level",
    },
    {
      title: i18n.global.t("current_semester"),
      key: "is_current",
    },
  ],
  "curriculum-management": [
    {
      title: i18n.global.t("subject"),
      key: "fk_subject__name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("semester"),
      key: "fk_semester__name_display",
      sortable: false,
    },
    {
      title: i18n.global.t("fk_grading_system_june"),
      key: "fk_grading_system_june__name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("fk_grading_system_october"),
      key: "fk_grading_system_october__name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("fk_grading_system_exempted"),
      key: "fk_grading_system_exempted__name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("fk_grading_system_withdrawn"),
      key: "fk_grading_system_withdrawn__name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("number_of_hours"),
      key: "number_of_hours",
      sortable: false,
    },
    {
      title: i18n.global.t("is_ministry_curriculum"),
      key: "is_ministry_curriculum",
      sortable: false,
      show: false,
    },
    {
      title: i18n.global.t("compatible_with_ministry_plan"),
      key: "compatible_with_ministry_plan",
      sortable: false,
      show: false,
    },
    {
      title: i18n.global.t("fk_semester_in_ministry"),
      key: "fk_semester_in_ministry__name_display",
      sortable: false,
      show: false,
    },
    {
      title: i18n.global.t("fk_level_in_ministry"),
      key: "fk_level_in_ministry__name_display",
      sortable: false,
      show: false,
    },
    {
      title: i18n.global.t("number_of_hours_in_ministry"),
      key: "number_of_hours_in_ministry",
      sortable: false,
      show: false,
    },
    {
      title: i18n.global.t("is_core_subject"),
      key: "is_core_subject",
      sortable: false,
    },
    {
      title: i18n.global.t("is_failed"),
      key: "is_failed",
      sortable: false,
      show: false,
    },
  ],
  "male-female-students": [
    { title: i18n.global.t("academice_no"), key: "academic_no" },
    { title: i18n.global.t("full_name_ar"), key: "fk_student__full_name_ar" },
    {
      title: i18n.global.t("old_academice_no"),
      key: "old_academice_no",
      show: false,
    },
    { title: i18n.global.t("gender"), key: "fk_student__gender" },
    { title: i18n.global.t("gov"), key: "gov", sortable: false },
    {
      title: i18n.global.t("specialization"),
      key: "fk_batch__fk_specialization__name_ar",
    },
    { title: i18n.global.t("study_system"), key: "fk_study_system__name_ar" },
    { title: i18n.global.t("level"), key: "level", sortable: false },
    { title: i18n.global.t("study_year"), key: "fk_batch__batch_no" },

    {
      title: i18n.global.t("personal_photo"),
      key: "image_user",
      type: "img",
      has_url: true,
      sortable: false,
    },
  ],
  "unregistered-student": [
    // {
    //   title: i18n.global.t("unified_national_id"),
    //   key: "fk_user__unified_national_id",
    // },
    { title: i18n.global.t("academice_no"), key: "academice_no" },
    { title: i18n.global.t("full_name_ar"), key: "full_name_ar" },
    { title: i18n.global.t("gender"), key: "gender__display", show: false },
    { title: i18n.global.t("date_of_birth"), key: "date_of_birth" },
    { title: i18n.global.t("mobile_no"), key: "mobile_no" },
    { title: i18n.global.t("graduation_year"), key: "the_year" },
    { title: i18n.global.t("seat_no"), key: "seat_no" },
    { title: i18n.global.t("registation"), key: "regester", sortable: false },
  ],
  "subject-lectures": [
    // {
    //   title: i18n.global.t("semester"),
    //   key: "fk_semester_subject__fk_semester__name_display",
    // },
    // {
    //   title: i18n.global.t("subject"),
    //   key: "fk_semester_subject__fk_subject__name_ar",
    // },
    { title: i18n.global.t("lecture_no"), key: "lecture_name" },
  ],
  // المدرسين
  "employee-view": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
  ],
  "schedule-view": [
    {
      title: i18n.global.t("subject_name_ar"),
      key: "fk_subject__name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("subject_name_en"),
      key: "fk_subject__name_en",
      show: false,
      sortable: false,
    },
    {
      title: i18n.global.t("teacher"),
      key: "fk_teacher__name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("building"),
      key: "fk_hall__fk_building__name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("hall"),
      key: "fk_hall__name",
      sortable: false,
    },
    {
      title: i18n.global.t("lecture_type"),
      key: "fk_group_type__name_ar",
      sortable: false,
    },

    {
      title: i18n.global.t("group"),
      key: "groups_name",
      chips: true,
      sortable: false,
    },
  ],
  country: [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("nationalty_ar"), key: "nationality_name_ar" },
    { title: i18n.global.t("nationalty_en"), key: "nationality_name_en" },
    { title: i18n.global.t("code"), key: "code" },
  ],
  "test-form": [
    {
      title: i18n.global.t("specialization_semester_subject"),
      key: "fk_semester_subject__fk_semester__name__display",
      sortable: false,
    },
    {
      title: i18n.global.t("file"),
      key: "file",
      type: "file",
    },
    { title: i18n.global.t("form_no"), key: "form_no" },
  ],
  "cancel-register": [
    {
      title: i18n.global.t("academic_no"),
      key: "academic_no",
    },
    {
      title: i18n.global.t("student_name"),
      key: "student_name",
    },
    { title: i18n.global.t("college"), key: "college" },
    { title: i18n.global.t("specialization"), key: "specialization" },
    { title: i18n.global.t("batch"), key: "batch" },
  ],
  "chek-document": [
    {
      title: i18n.global.t("specialization"),
      key: "fk_required_document__fk_specialization__name_ar",
    },
    {
      title: i18n.global.t("document"),
      key: "fk_required_document__fk_documnet_type__name_ar",
    },
    {
      title: i18n.global.t("mindatry"),
      key: "fk_required_document__is_mandatory",
    },
    { title: i18n.global.t("curriculum_status"), key: "status", type: "check" },
  ],

  "chek-condition": [
    {
      title: i18n.global.t("specialization"),
      key: "fk_required_condition__fk_specialization__name_ar",
    },
    {
      title: i18n.global.t("the_condition"),
      key: "fk_required_condition__fk_condition__name_ar",
    },
    {
      title: i18n.global.t("mindatry"),
      key: "fk_required_condition__is_mandatory",
    },
    { title: i18n.global.t("curriculum_status"), key: "status", type: "check" },
  ],
  "seat-type": [
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar" },
    { title: i18n.global.t("name"), key: "name" },
    { title: i18n.global.t("sender_entity"), key: "provider" },
    { title: i18n.global.t("coverage_percentage"), key: "coverage_percentage" },
  ],
  "images-student": [
    { title: i18n.global.t("academice_no"), key: "academic_no" },
    { title: i18n.global.t("name"), key: "name", sortable: false },
    {
      title: i18n.global.t("personal_photo"),
      key: "image",
      type: "img",
      has_url: true,
      sortable: false,
    },
  ],

  // المستويات التعليمية
  "educational-levels": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("branch"), key: "fk_branch__name_ar" },
  ],

  "academic-number-system": [
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    { title: i18n.global.t("cells_number"), key: "cells_number" },
  ],

  ///add by abdulkhaliq edit MrAlt ////
  "differentiation-subject": [
    { title: i18n.global.t("fk_branch"), key: "fk_branch__name_ar" },
    { title: i18n.global.t("subject_code"), key: "subject_code" },
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    { title: i18n.global.t("name_en"), key: "name_en" },
    // { title: i18n.global.t("max_score"), key: "max_score" },
    // { title: i18n.global.t("weight_ratio"), key: "weight_ratio" },
  ],
  "differentiation-subject-b": [
    {
      title: i18n.global.t("fk_differentiation_subject"),
      key: "fk_differentiation_subject__name_ar",
    },
    {
      title: i18n.global.t("fk_differentiation_batch"),
      key: "fk_differentiation_batch__name_ar",
    },
    { title: i18n.global.t("ratio"), key: "ratio" },
    { title: i18n.global.t("passing_score"), key: "passing_score" },
    { title: i18n.global.t("exam_duration"), key: "exam_duration" },
    { title: i18n.global.t("exam_order"), key: "exam_order" },
  ],

  "open-academic-year-for-portal-view": [
    {
      title: i18n.global.t("fk_academic_year_h"),
      key: "fk_academic_year__year_h",
    },
    {
      title: i18n.global.t("fk_academic_year_m"),
      key: "fk_academic_year__year_m",
    },
    { title: i18n.global.t("registration_year"), key: "name_ar" },
    // { title: i18n.global.t("batch_code"), key: "batch_code" },
    { title: i18n.global.t("current_year"), key: "state" },
  ],

  "batch-program": [
    {
      title: i18n.global.t("fk_batch_university"),
      key: "fk_batch_university_display",
      sortable: false,
    },
    {
      title: i18n.global.t("fk_college"),
      key: "fk_specialization__fk_college_display",
      show: false,
      sortable: false,
    },
    {
      title: i18n.global.t("fk_specialization"),
      key: "fk_specialization_display",
      sortable: false,
    },

    {
      title: i18n.global.t("fk_study_system"),
      key: "fk_study_system_display",
      sortable: false,
    },
    {
      title: i18n.global.t("min_high_school_estimate"),
      key: "min_gpa",
    },
    {
      title: i18n.global.t("high_school_score_estimate"),
      key: "gpa_ratio",
    },
    { title: i18n.global.t("exam_ratio"), key: "exam_ratio" },
    {
      title: i18n.global.t("is_unified_seats"),
      key: "is_unified_seats",
      show: false,
    },
    {
      title: i18n.global.t("unified_seats_count"),
      key: "unified_seats_count",
      show: false,
    },
    { title: i18n.global.t("seats_male"), key: "seats_male", show: false },
    { title: i18n.global.t("seats_female"), key: "seats_female", show: false },
    { title: i18n.global.t("is_active"), key: "is_active" },
  ],

  "differentiation-group": [
    { title: i18n.global.t("group_name"), key: "group_name" },
    { title: i18n.global.t("group_no"), key: "group_no" },
    { title: i18n.global.t("capacity"), key: "capacity" },
    { title: i18n.global.t("exam_date"), key: "exam_date" },
    { title: i18n.global.t("period"), key: "period_display" },
    { title: i18n.global.t("fk_period_time"), key: "period_time" },
    { title: i18n.global.t("seat_no_from"), key: "seat_no_from" },
    { title: i18n.global.t("seat_no_to"), key: "seat_no_to" },
    { title: i18n.global.t("note"), key: "note", show: false },
  ],

  "differentiation-group-initial": [
    { title: i18n.global.t("group_name"), key: "group_name" },
    { title: i18n.global.t("group_no"), key: "group_no" },
    { title: i18n.global.t("capacity"), key: "capacity" },
    { title: i18n.global.t("seat_no_from"), key: "seat_no_from" },
    { title: i18n.global.t("seat_no_to"), key: "seat_no_to" },
    { title: i18n.global.t("note"), key: "note", show: false },
  ],
  "differentiation-universities": [
    { title: i18n.global.t("fk_university"), key: "fk_university__name_ar" },
    {
      title: i18n.global.t("acceptance_mechanism"),
      key: "acceptance_mechanism_display",
      sortable: false,
    },
    { title: i18n.global.t("batch_no"), key: "batch_no" },
    { title: i18n.global.t("application_fee"), key: "application_fee" },
    { title: i18n.global.t("fk_currency"), key: "fk_currency__name_ar" },
    { title: i18n.global.t("number_of_desires"), key: "number_of_desires" },
    { title: i18n.global.t("gpa_ratio"), key: "gpa_ratio", show: false },
    { title: i18n.global.t("exam_ratio"), key: "exam_ratio", show: false },
    { title: i18n.global.t("start_date"), key: "start_date", show: false },
    { title: i18n.global.t("end_date"), key: "end_date", show: false },
    { title: i18n.global.t("status"), key: "status" },
  ],

  "differentiation-monitor": [
    { title: i18n.global.t("fk_user_monitor"), key: "fk_employee__name_ar" },
    { title: i18n.global.t("role_monitor"), key: "role_display" },
    { title: i18n.global.t("date"), key: "date" },
  ],

  "differentiation-period4-schedule": [
    { title: i18n.global.t("fk_branch"), key: "fk_branch__name_ar" },
    { title: i18n.global.t("time_from"), key: "time_from" },
    { title: i18n.global.t("time_to"), key: "time_to" },
    { title: i18n.global.t("order_no"), key: "order_no" },
  ],

  "admissions-test-group-rooms-view": [
    {
      title: i18n.global.t("fk_exam_center"),
      key: "fk_hall__fk_building__name_ar",
    },
    {
      title: i18n.global.t("fk_hall"),
      key: "fk_hall_display",
      sortable: false,
    },
    { title: i18n.global.t("capacity"), key: "capacity" },
    {
      title: i18n.global.t("assigned_students"),
      key: "assigned_students",
      sortable: false,
    },
    // { title: i18n.global.t("exam_date"), key: "exam_date" },
    // { title: i18n.global.t("fk_period_time"), key: "period_time" },
    { title: i18n.global.t("note"), key: "note" },
    { title: i18n.global.t("is_active"), key: "is_active" },
  ],
  "differentiation-preference": [
    { title: i18n.global.t("fk_application"), key: "fk_application" },
    { title: i18n.global.t("priority"), key: "priority" },
    { title: i18n.global.t("fk_college"), key: "college_name" },
    { title: i18n.global.t("fk_specialization"), key: "specialization_name" },
  ],
  "differentiation-group-student": [
    {
      title: i18n.global.t("student_name"),
      key: "fk_student__full_name",
      sortable: false,
    },
    { title: i18n.global.t("grouping"), key: "group", sortable: false },
    // { title: i18n.global.t("present"), key: "present", type: "check" },
    { title: i18n.global.t("actions"), key: "actions" },
  ],
  "differentiation-exam-student": [
    {
      title: i18n.global.t("student_name"),
      key: "fk_student__full_name",
    },
    { title: i18n.global.t("group"), key: "group" },
    { title: i18n.global.t("hall"), key: "exam_hall" },
    { title: i18n.global.t("seat_no"), key: "seat_no" },
    { title: i18n.global.t("actions"), key: "actions" },
  ],
  "differentiation-application": [
    { title: i18n.global.t("student_name"), key: "fk_student__full_name" },
    {
      title: i18n.global.t("fk_differentiation_batch"),
      key: "fk_batch_university_display",
      show: false,
      sortable: false,
    },
    {
      title: i18n.global.t("fk_college"),
      key: "fk_college_name",
      sortable: false,
    },

    { title: i18n.global.t("applied_date"), key: "applied_date", show: false },
    {
      title: i18n.global.t("application_type"),
      key: "application_type_display",
      show: false,
      sortable: false,
    },
    { title: i18n.global.t("preferences"), key: "preferences" },
    {
      title: i18n.global.t("decision_date"),
      key: "decision_date",
      show: false,
    },
    { title: i18n.global.t("exam_total"), key: "exam_total" },

    { title: i18n.global.t("final_score"), key: "final_score" },
    { title: i18n.global.t("status"), key: "status_display", sortable: false },
    {
      title: i18n.global.t("accepted_program_display"),
      key: "accepted_program_name",
      sortable: false,
    },
  ],
  "differentiation-student": [
    { title: i18n.global.t("external_id"), key: "external_id", show: false },
    { title: i18n.global.t("full_name"), key: "full_name" },
    {
      title: i18n.global.t("gender"),
      key: "gender_display",
      sortable: false,
    },
    { title: i18n.global.t("birth_date"), key: "birth_date" },
    {
      title: i18n.global.t("source_type"),
      key: "source_type_display",
      sortable: false,
    },
    {
      title: i18n.global.t("source_reference_id"),
      key: "source_reference_id",
      show: false,
    },
    { title: i18n.global.t("school_name"), key: "school_name" },
    { title: i18n.global.t("graduation_year"), key: "graduation_year" },
    { title: i18n.global.t("gpa"), key: "gpa" },
    {
      title: i18n.global.t("fk_registered_organization"),
      key: "fk_registered_organization_name",
      show: false,
    },
    { title: i18n.global.t("student_grade"), key: "student_grade" },
    { title: i18n.global.t("final_grade"), key: "final_grade", show: false },
    {
      title: i18n.global.t("register_date"),
      key: "register_date",
      show: false,
    },
    { title: i18n.global.t("status"), key: "status_display" },
  ],
  "differentiation-result": [
    { title: i18n.global.t("fk_application"), key: "fk_application_display" },
    { title: i18n.global.t("fk_subject_b"), key: "fk_subject_b" },
    {
      title: i18n.global.t("score_s"),
      key: "score",
    },
    { title: i18n.global.t("status"), key: "status" },
  ],
  "differentiation-placement": [
    { title: i18n.global.t("fk_application"), key: "fk_application_name" },
    {
      title: i18n.global.t("assigned_institution"),
      key: "assigned_institution_name",
    },
    {
      title: i18n.global.t("final_status"),
      key: "final_status_display",
    },
    { title: i18n.global.t("decision_date"), key: "decision_date" },
  ],
  invigilator: [
    { title: i18n.global.t("invigilator_name"), key: "employee_name" },
    {
      title: i18n.global.t("outer_invigilator"),
      key: "is_outer",
      sortable: false,
    },
    { title: i18n.global.t("employee_id"), key: "employee_id" },
    { title: i18n.global.t("phone_number"), key: "phone_number", show: false },
    { title: i18n.global.t("max_duties_per_day"), key: "max_duties_per_day" },
    { title: i18n.global.t("max_duties_per_week"), key: "max_duties_per_week" },
    { title: i18n.global.t("can_supervise_labs"), key: "can_supervise_labs" },
    {
      title: i18n.global.t("can_handle_special_needs"),
      key: "can_handle_special_needs",
    },
    {
      title: i18n.global.t("notes"),
      key: "notes",
      show: false,
    },
  ],
  "exam-venue-assignment": [
    {
      title: i18n.global.t("fk_exam_schedule"),
      key: "fk_exam_schedule__title",
    },
    { title: i18n.global.t("fk_exam_venue"), key: "fk_exam_venue__full_name" },
    { title: i18n.global.t("capacity_allocated"), key: "capacity_allocated" },
    { title: i18n.global.t("student_count"), key: "student_count" },
  ],
  "exam-venue": [
    { title: i18n.global.t("fk_hall"), key: "current_hall", sortable: false },
    { title: i18n.global.t("capacity"), key: "capacity" },
    { title: i18n.global.t("hall_type"), key: "is_outside" },
    {
      title: i18n.global.t("invigilators"),
      key: "invigilation_duties_invigilator_names",
      sortable: false,
    },
    { title: i18n.global.t("location"), key: "location", sortable: false },
  ],
  "exam-period": [
    { title: i18n.global.t("start_time"), key: "start_time" },
    { title: i18n.global.t("end_time"), key: "end_time" },
    {
      title: i18n.global.t("period_name"),
      key: "order_name_by_index_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("duration_minutes"),
      key: "duration_minutes",
      sortable: false,
    },
  ],
  "exam-schedule": [
    { title: i18n.global.t("address"), key: "title" },
    {
      title: i18n.global.t("subject"),
      key: "fk_semester_subject__name_ar",
    },
    {
      title: i18n.global.t("fk_grade_distribution"),
      key: "grade_distribution",
    },
    { title: i18n.global.t("exam_type"), key: "exam_type_display" },
    { title: i18n.global.t("exam_date"), key: "exam_date" },
    { title: i18n.global.t("description"), key: "description", show: false },
    { title: i18n.global.t("venues"), key: "fk_exam_assignments__venue_names" },
    { title: i18n.global.t("status"), key: "status_display" },
    { title: i18n.global.t("rescheduled_to_date"), key: "rescheduled_to_date" },
    { title: i18n.global.t("is_rescheduled"), key: "is_rescheduled" },
    {
      title: i18n.global.t("original_schedule"),
      key: "original_schedule__display_name",
      show: false,
    },
    { title: i18n.global.t("actions"), key: "action" },
  ],
  "exam-conflict": [
    {
      title: i18n.global.t("fk_exam_schedule") + " 1",
      key: "fk_exam_schedule_1_title",
    },
    {
      title: i18n.global.t("fk_exam_schedule") + " 2",
      key: "fk_exam_schedule_2_title",
    },
    { title: i18n.global.t("conflict_type"), key: "type_display" },
    { title: i18n.global.t("detected_at"), key: "detected_at" },
    { title: i18n.global.t("resolved_at"), key: "resolved_at" },
    { title: i18n.global.t("status"), key: "status_display" },
    { title: i18n.global.t("resolution_notes"), key: "resolution_notes" },
  ],
  "open-close-graduates-files": [
    {
      title: i18n.global.t("academic_no"),
      key: "academic_no",
      sortable: false,
    },
    {
      title: i18n.global.t("student_name"),
      key: "full_name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("student_name_en"),
      key: "full_name_en",
      sortable: false,
      show: false,
    },
    {
      title: i18n.global.t("fk_college"),
      key: "fk_college__name_ar",
      sortable: false,
      show: false,
    },
    {
      title: i18n.global.t("specialization"),
      key: "fk_specialization__name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("fk_batch"),
      key: "fk_batch__batch_no",
      sortable: false,
    },
    {
      title: i18n.global.t("fk_graduate_year"),
      key: "fk_graduation_year__year_m",
      sortable: false,
    },
    {
      title: i18n.global.t("state"),
      key: "graduation_file_status_display",
      sortable: false,
    },
    {
      title: i18n.global.t("check_data"),
      align: "center",
      children: [
        {
          title: i18n.global.t("certificate_data"),
          width: "20",
          sortable: false,
          key: "info_verification",
        },
        {
          title: i18n.global.t("student_marks"),
          sortable: false,
          key: "degrees_verification",
        },
        {
          title: i18n.global.t("clearances"),
          sortable: false,
          key: "clearances",
        },
      ],
    },
    { title: i18n.global.t("close_file"), key: "close", sortable: false },
  ],
  "exam-registration": [
    {
      title: i18n.global.t("academic_no"),
      key: "fk_student_batch__academic_no",
      sortable: false,
    },
    {
      title: i18n.global.t("student"),
      key: "fk_student__name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("level"),
      key: "fk_level__level_display",
      sortable: false,
    },
    {
      title: i18n.global.t("is_registered"),
      key: "is_registered",
      sortable: false,
    },
    {
      title: i18n.global.t("hall"),
      key: "fk_venue__full_name",
      sortable: false,
    },
    {
      title: i18n.global.t("seating_no"),
      key: "seating_no",
      sortable: false,
    },
    {
      title: i18n.global.t("pin"),
      key: "pin",
      sortable: false,
    },
    {
      title: i18n.global.t("action"),
      key: "action",
      sortable: false,
    },
  ],
  "promoting-students": [
    {
      title: i18n.global.t("academice_no"),
      key: "fk_student_batch__academic_no",
      sortable: false,
    },
    {
      title: i18n.global.t("student"),
      key: "fk_student_batch__fk_student__full_name_ar",
      sortable: false,
    },
  ],
  "students-penalty": [
    {
      title: i18n.global.t("academice_no"),
      key: "fk_student_batch__academic_no",
      sortable: false,
    },
    {
      title: i18n.global.t("student_name"),
      key: "fk_student__full_name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("subject_name"),
      key: "fk_subject__name_ar",
      sortable: false,
    },
    {
      title: i18n.global.t("action_type"),
      key: "action_type_display",
      sortable: false,
    },
    {
      title: i18n.global.t("action_notes"),
      key: "action_notes",
    },
    {
      title: i18n.global.t("reason"),
      key: "reason",
    },
    {
      title: i18n.global.t("year_count"),
      key: "year_count",
    },
    {
      title: i18n.global.t("sub_penalty"),
      key: "children_name_ar",
      sortable: false,
    },
  ],
  "monitoring-students-progress-level": [
    {
      title: i18n.global.t("reason"),
      key: "reason",
    },
  ],
  "monitoring-students-progress-branch": [
    {
      title: i18n.global.t("reason"),
      key: "reason",
    },
    {
      title: i18n.global.t("academic_status_before"),
      key: "academic_status_before",
    },
    {
      title: i18n.global.t("academic_status_after"),
      key: "academic_status_after",
    },
  ],
  "graduation-report": [
    { title: i18n.global.t("academic_no"), key: "academic_no" },
    { title: i18n.global.t("student_name"), key: "student_name" },
    // { title: i18n.global.t("fk_college"), key: "fk_college" },
    // { title: i18n.global.t("specialization"), key: "specialization" },
    // { title: i18n.global.t("fk_batch"), key: "fk_batch" },
    { title: i18n.global.t("fk_graduate_year"), key: "fk_graduate_year" },
    { title: i18n.global.t("total_mark"), key: "total_mark" },
    { title: i18n.global.t("gpa"), key: "gpa" },
    { title: i18n.global.t("order"), key: "order" },
  ],
  "grant-source": [
    { title: i18n.global.t("grant_code"), key: "code" },
    { title: i18n.global.t("name_ar"), key: "name_ar" },
    {
      title: i18n.global.t("name_en"),
      key: "name_en",
      show: false,
    },
    { title: i18n.global.t("grant_type"), key: "source_type__display" },
    { title: i18n.global.t("contact_person"), key: "contact_person" },
    { title: i18n.global.t("phone_number"), key: "phone" },
    { title: i18n.global.t("email"), key: "email" },
    {
      title: i18n.global.t("default_grant_percentage"),
      key: "default_grant_percentage",
    },
    { title: i18n.global.t("description"), key: "description" },
  ],
  "preparing-college": [
    {
      title: i18n.global.t("fk_university"),
      key: "fk_branch__name_ar",
    },
    {
      title: i18n.global.t("fk_college"),
      key: "name",
    },
    {
      title: i18n.global.t("study_system_data"),
      key: "study_system_data",
    },
    // {
    //   title: i18n.global.t("fk_specialization"),
    //   key: "fk_specialization__name_ar",
    // },
    // {
    //   title: i18n.global.t("fk_study_system"),
    //   key: "fk_study_system__name_ar",
    // },
    // {
    //   title: i18n.global.t("fk_coordination_currency"),
    //   key: "fk_coordination_currency__name_ar",
    // },
    // { title: i18n.global.t("coordination_fee"), key: "coordination_fee" },
    // {
    //   title: i18n.global.t("fk_study_currency"),
    //   key: "fk_study_currency__name_ar",
    // },
    // { title: i18n.global.t("study_fee"), key: "study_fee" },
    // { title: i18n.global.t("min_gpa"), key: "min_gpa", show: false },
    // { title: i18n.global.t("exam_ratio"), key: "exam_ratio", show: false },
    // { title: i18n.global.t("gpa_ratio"), key: "gpa_ratio", show: false },
  ],
  weekend: [
    { title: i18n.global.t("day"), key: "name" },
    {
      title: i18n.global.t("is_weekend"),
      key: "is_weekend",
      type: "check",
    },
  ],
  vacation: [
    { title: i18n.global.t("occasion"), key: "occasion" },
    {
      title: i18n.global.t("date"),
      key: "date",
    },
  ],

  "differentiation-group": [
    {
      title: i18n.global.t("fk_differentiation_batch"),
      key: "fk_differentiation_batch_name_ar",
      show: false,
    },
    {
      title: i18n.global.t("fk_college"),
      key: "fk_college_name_ar",
      show: false,
    },
    {
      title: i18n.global.t("group_name"),
      key: "group_name",
    },
    { title: i18n.global.t("capacity"), key: "capacity" },
    { title: i18n.global.t("seat_no_from"), key: "seat_no_from" },
    { title: i18n.global.t("seat_no_to"), key: "seat_no_to" },
    { title: i18n.global.t("note"), key: "note" },
  ],
  "college-subject": [
    {
      title: i18n.global.t("fk_differentiation_batch"),
      key: "fk_differentiation_batch_name_ar",
      show: false,
    },
    {
      title: i18n.global.t("fk_college"),
      key: "fk_college_name_ar",
      show: false,
    },
    {
      title: i18n.global.t("fk_differentiation_subject"),
      key: "fk_differentiation_subject_name_ar",
    },
    { title: i18n.global.t("max_score"), key: "max_score" },
    { title: i18n.global.t("passing_score"), key: "passing_score" },
    { title: i18n.global.t("ratio"), key: "ratio", show: false },
    { title: i18n.global.t("weight_ratio"), key: "weight_ratio" },
  ],
  "admission-test-schedule": [
    {
      title: i18n.global.t("fk_differentiation_batch"),
      key: "fk_differentiation_batch_name_ar",
      show: false,
    },
    {
      title: i18n.global.t("title"),
      key: "name",
    },
    {
      title: i18n.global.t("fk_college"),
      key: "fk_college_name_ar",
    },
    {
      title: i18n.global.t("exam_form"),
      key: "exam_forms_name",
    },
    {
      title: i18n.global.t("differentiation_group"),
      key: "groups_name",
    },
    { title: i18n.global.t("action"), key: "action" },
  ],
  "differentiation-exam-hall": [
    {
      title: i18n.global.t("building"),
      key: "fk_building_name_ar",
      sortable: false,
    },
    { title: i18n.global.t("fk_hall"), key: "fk_hall_name", sortable: false },
    { title: i18n.global.t("capacity"), key: "capacity" },
    { title: i18n.global.t("start_seat_no"), key: "start_seat_no" },
    { title: i18n.global.t("end_seat_no"), key: "end_seat_no" },
    // {
    //   title: i18n.global.t("invigilators"),
    //   key: "invigilation_duties_invigilator_names",
    //   sortable: false,
    // },
    { title: i18n.global.t("note"), key: "note", show: false, sortable: false },
  ],

  "external-clearance-process": [
    {
      title: i18n.global.t("academic_no"),
      key: "fk_student_batch__academic_no",
    },
    {
      title: i18n.global.t("fk_student"),
      key: "fk_student_batch__fk_student__full_name_ar",
    },
    {
      title: i18n.global.t("fk_college"),
      key: "fk_batch__fk_specialization__fk_college__name_ar",
    },
    {
      title: i18n.global.t("fk_specialization"),
      key: "fk_batch__fk_specialization__name_ar",
    },
    {
      title: i18n.global.t("level"),
      key: "fk_student_level__fk_level__level_display",
    },
    {
      title: i18n.global.t("fk_batch"),
      key: "fk_batch__batch_no",
    },
  ],

  thesis: [
    {
      title: i18n.global.t("student_program"),
      key: "fk_student_program__fk_student__full_name_ar",
    },
    { title: i18n.global.t("title_ar"), key: "title_ar" },
    { title: i18n.global.t("title_en"), key: "title_en" },
    {
      title: i18n.global.t("plan_approved_date"),
      key: "plan_approved_date",
      show: false,
    },
    { title: i18n.global.t("start_date"), key: "start_date" },
    {
      title: i18n.global.t("submission_date"),
      key: "submission_date",
      show: false,
    },
    { title: i18n.global.t("defense_date"), key: "defense_date", show: false },
    { title: i18n.global.t("final_result"), key: "final_result" },
    {
      title: i18n.global.t("modifications_required"),
      key: "modifications_required",
      show: false,
    },
    { title: i18n.global.t("final_grade"), key: "final_grade" },
    { title: i18n.global.t("status"), key: "status_display" },
    {
      title: i18n.global.t("is_ready_for_defense"),
      key: "is_ready_for_defense",
      show: false,
    },
    {
      title: i18n.global.t("modifications_completed"),
      key: "modifications_completed",
      show: false,
    },
  ],

  "progress-reports": [
    {
      title: i18n.global.t("supervision"),
      key: "fk_supervision__fk_thesis__title_ar",
    },
    { title: i18n.global.t("report_date"), key: "report_date" },
    {
      title: i18n.global.t("progress_rating"),
      key: "progress_rating_display",
      sortable: false,
    },
    { title: i18n.global.t("comments"), key: "comments" },
    { title: i18n.global.t("next_plan"), key: "next_plan" },
    { title: i18n.global.t("is_negligent"), key: "is_negligent" },
  ],
  "faculty-members": [
    { title: i18n.global.t("employee"), key: "fk_employee__name_ar" },
    { title: i18n.global.t("qualification"), key: "qualification" },
    { title: i18n.global.t("qualification_year"), key: "qualification_year" },
    { title: i18n.global.t("is_permanent"), key: "is_permanent" },
    { title: i18n.global.t("max_supervision"), key: "max_supervision" },
    { title: i18n.global.t("years_as_assistant"), key: "years_as_assistant" },
  ],
  "discussion-results": [
    {
      title: i18n.global.t("committee"),
      key: "committee__fk_thesis__title_ar",
    },
    {
      title: i18n.global.t("decision"),
      key: "decision_display",
      sortable: false,
    },
    { title: i18n.global.t("modifications_text"), key: "modifications_text" },
    { title: i18n.global.t("vote_breakdown"), key: "vote_breakdown" },
    {
      title: i18n.global.t("final_approved_date"),
      key: "final_approved_date",
    },
    { title: i18n.global.t("notes"), key: "notes", sortable: false },
  ],
  "discussion-committee": [
    { title: i18n.global.t("thesis"), key: "fk_thesis__title_ar" },
    {
      title: i18n.global.t("member1"),
      key: "fk_member1__fk_employee__name_ar",
    },
    {
      title: i18n.global.t("member2"),
      key: "fk_member2__fk_employee__name_ar",
    },
    {
      title: i18n.global.t("formation_decision_ref"),
      key: "formation_decision_ref",
    },
    {
      title: i18n.global.t("member3"),
      key: "member3_name",
    },
    {
      title: i18n.global.t("meeting_date"),
      key: "meeting_date",
    },
    { title: i18n.global.t("status"), key: "status_display", sortable: false },
  ],
  "comprehensive-exam": [
    {
      title: i18n.global.t("student"),
      key: "fk_student_program__fk_student__full_name_ar",
    },
    { title: i18n.global.t("attempt_number"), key: "attempt_number" },
    { title: i18n.global.t("exam_date"), key: "exam_date" },
    { title: i18n.global.t("result"), key: "result_display", sortable: false },
    // { title: i18n.global.t("status"), key: "status_display" },
  ],
  supervision: [
    { title: i18n.global.t("thesis"), key: "fk_thesis__title_ar" },
    {
      title: i18n.global.t("faculty_members"),
      key: "fk_faculty__fk_employee__name_ar",
    },
    {
      title: i18n.global.t("SupervisionType"),
      key: "supervision_type",
    },
    {
      title: i18n.global.t("assigned_date"),
      key: "assigned_date",
    },
    {
      title: i18n.global.t("is_active"),
      key: "is_active",
      sortable: false,
    },
  ],
  "semester-results": [
    {
      title: i18n.global.t("academice_no"),
      key: "academic_no",
      sortable: false,
    },
    {
      title: i18n.global.t("student_name"),
      key: "student_name",
      sortable: false,
    },
    {
      title: i18n.global.t("semester & estimate"),
      key: "semesters",
      sortable: false,
    },
    // {
    //   title: i18n.global.t("estimate"),
    //   key: "estimate__display",
    // },
  ],
  "tenant-migration-dashboard": [
    {
      title: i18n.global.t("اسم الحزمة"),
      align: "start",
      key: "package_name",
      sortable: true,
    },
    {
      title: i18n.global.t("المستخدم"),
      align: "start",
      key: "user",
      sortable: true,
    },
    {
      title: i18n.global.t("النوع"),
      align: "center",
      key: "migration_type",
      sortable: true,
    },
    {
      title: i18n.global.t("الحالة"),
      align: "center",
      key: "status",
      sortable: true,
    },
    {
      title: i18n.global.t("التقدم"),
      align: "center",
      key: "progress_percentage",
      sortable: true,
    },
    {
      title: i18n.global.t("التاريخ والوقت"),
      align: "center",
      key: "created_at",
      sortable: true,
    },

    {
      title: i18n.global.t("الحجم"),
      align: "center",
      key: "file_size",
      sortable: true,
    },
    {
      title: i18n.global.t("الإجراءات"),
      align: "center",
      key: "action",
      sortable: false,
    },
  ],

  // ══════════════════════════════════════════════════════════════
  // GPMS Headers
  // ══════════════════════════════════════════════════════════════
  "gpms-suggested-projects": [
    { title: "رقم المشروع", key: "number" },
    { title: "عنوان المشروع", key: "title" },
    { title: "نوع المخرج", key: "output_type_name" },
    { title: "المسار الإرشادي", key: "track_name" },
    { title: "الصعوبة", key: "difficulty_name" },
    { title: "الحد الأدنى", key: "min_team_size" },
    { title: "الحد الأقصى", key: "max_team_size" },
    { title: "منشور", key: "is_published", type: "Boolean" },
    { title: "الحالة", key: "status_label" },
  ],
  "gpms-executed-projects": [
    { title: "عنوان المشروع", key: "title" },
    { title: "الفرع", key: "branch_name" },
    { title: "الحالة", key: "status_label" },
    { title: "الدرجة النهائية", key: "final_score" },
    { title: "تاريخ الاكتمال", key: "completed_at" },
  ],
  "gpms-teams": [
    { title: "رقم الفريق", key: "id" },
    { title: "المشروع", key: "project_title" },
    { title: "المشرف الأكاديمي", key: "supervisor_name" },
    { title: "الفرع", key: "branch_name" },
    { title: "حالة الفريق", key: "status_label" },
    { title: "الأعضاء النشطين", key: "active_members_count" },
    { title: "السعة القصوى", key: "capacity_snapshot" },
    { title: "تاريخ الإنشاء", key: "created_at" },
  ],
  "gpms-team-members": [
    { title: "الفريق", key: "team_label" },
    { title: "اسم الطالب", key: "student_name" },
    { title: "ممثل الفريق", key: "is_representative", type: "Boolean" },
    { title: "الحالة", key: "status_label" },
    { title: "تاريخ الانضمام", key: "joined_at" },
  ],
  "gpms-join-requests": [
    { title: "الفريق المطلوب", key: "team_label" },
    { title: "اسم الطالب", key: "student_name" },
    { title: "حالة الطلب", key: "status_label" },
    { title: "تاريخ التقديم", key: "submitted_at" },
    { title: "السبب", key: "decision_reason" },
  ],
  "gpms-withdrawal-requests": [
    { title: "الفريق", key: "team_label" },
    { title: "اسم الطالب", key: "student_name" },
    { title: "سبب الانسحاب", key: "reason" },
    { title: "حالة الطلب", key: "status_label" },
  ],
  "gpms-team-decisions": [
    { title: "الفريق", key: "team_label" },
    { title: "القرار", key: "decision_label" },
    { title: "السبب", key: "reason" },
    { title: "هل هو استثناء؟", key: "is_override", type: "Boolean" },
  ],
  "gpms-student-suggestions": [
    { title: "عنوان الفكرة", key: "title" },
    { title: "اسم الطالب", key: "student_name" },
    { title: "نوع المخرج", key: "output_type_name" },
    { title: "المسار", key: "track_name" },
    { title: "الحالة", key: "status_label" },
    { title: "تاريخ التقديم", key: "created_at" },
  ],
  "gpms-proposals": [
    { title: "عنوان البروبوزل", key: "title" },
    { title: "الفريق", key: "team_label" },
    { title: "الحالة", key: "status_label" },
    { title: "الإصدار الحالي", key: "current_version" },
  ],
  "gpms-proposal-versions": [
    { title: "البروبوزل", key: "proposal_title" },
    { title: "رقم النسخة", key: "version_number" },
    { title: "بيان المشكلة", key: "problem_statement" },
    { title: "تاريخ الإرسال", key: "submitted_at" },
  ],
  "gpms-journey-steps": [
    { title: "الترتيب", key: "order" },
    { title: "عنوان الخطوة", key: "title_ar" },
    { title: "المدة", key: "duration" },
    { title: "منشور", key: "is_published", type: "Boolean" },
  ],
  "gpms-criteria-sets": [
    { title: "اسم المجموعة", key: "name_ar" },
    { title: "نوع المخرج", key: "output_type_name" },
    { title: "الإصدار", key: "version" },
    { title: "منشورة", key: "is_published", type: "Boolean" },
  ],
  "gpms-selection-criteria": [
    { title: "المجموعة", key: "fk_set" },
    { title: "اسم المعيار", key: "name_ar" },
    { title: "الوزن (%)", key: "weight" },
    { title: "الترتيب", key: "order" },
  ],
  "gpms-roadmap-templates": [
    { title: "عنوان القالب", key: "title_ar" },
    { title: "نوع المخرج", key: "output_type_name" },
    { title: "المسار", key: "track_name" },
    { title: "افتراضي", key: "is_default", type: "Boolean" },
  ],
  "gpms-yearly-roadmaps": [
    { title: "القالب", key: "template_name" },
    { title: "السنة الأكاديمية", key: "academic_year_name" },
    { title: "مخصصة", key: "is_customized", type: "Boolean" },
  ],
  "gpms-shared-services": [
    { title: "اسم الخدمة", key: "name_ar" },
    { title: "الاسم بالإنجليزية", key: "name_en" },
    { title: "خدمة مستقبلية؟", key: "is_future", type: "Boolean" },
    { title: "الترتيب", key: "order" },
  ],
  "gpms-output-types": [
    { title: "الترتيب", key: "order" },
    { title: "نوع المخرج", key: "name_ar" },
    { title: "البادئة", key: "code_prefix" },
    { title: "اللون", key: "color" },
  ],
  "gpms-project-tracks": [
    { title: "المسار الإرشادي", key: "name_ar" },
    { title: "الاسم بالإنجليزية", key: "name_en" },
    { title: "اللون", key: "color" },
  ],
  "gpms-difficulty-levels": [
    { title: "الترتيب", key: "order" },
    { title: "مستوى الصعوبة", key: "name_ar" },
    { title: "اللون", key: "color" },
  ],
  "gpms-target-sectors": [
    { title: "القطاع المستهدف", key: "name_ar" },
    { title: "الاسم بالإنجليزية", key: "name_en" },
    { title: "اللون", key: "color" },
  ],
  "gpms-tags": [
    { title: "الوسم", key: "name" },
    { title: "اللون", key: "color" },
    { title: "الوصف", key: "description" },
  ],
  "gpms-faqs": [
    { title: "التصنيف", key: "category_name" },
    { title: "السؤال", key: "question_ar" },
    { title: "منشور", key: "is_published", type: "Boolean" },
    { title: "الترتيب", key: "order" },
  ],
  "gpms-system-settings": [
    { title: "مفتاح الإعداد", key: "key" },
    { title: "الوصف", key: "description" },
    { title: "القيمة", key: "value" },
  ],
  "gpms-audit-logs": [
    { title: "المستخدم", key: "fk_actor_user_id" },
    { title: "الإجراء", key: "action" },
    { title: "نوع الكيان", key: "entity_type" },
    { title: "معرف الكيان", key: "entity_id" },
    { title: "التاريخ", key: "created_at" },
  ],
  // إدارة المستخدمين
  users: [
    { title: "الاسم الأول", key: "first_name" },
    { title: "الاسم الأخير", key: "last_name" },
    { title: "اسم المستخدم", key: "username" },
    { title: "البريد الإلكتروني", key: "email" },
    { title: "نوع المستخدم", key: "fk_user_type__name_ar" },
    { title: "المجموعات", key: "groups_names" },
    { title: "الحالة", key: "is_active", type: "Boolean" },
    { title: "العمليات", key: "operation" },
  ],
  "gpms-users": [
    { title: "الاسم الأول", key: "first_name" },
    { title: "الاسم الأخير", key: "last_name" },
    { title: "اسم المستخدم", key: "username" },
    { title: "البريد الإلكتروني", key: "email" },
    { title: "نوع المستخدم", key: "fk_user_type__name_ar" },
    { title: "المجموعات", key: "groups_names" },
    { title: "الحالة", key: "is_active", type: "Boolean" },
    { title: "العمليات", key: "operation" },
  ],
  "user-type": [
    { title: "النوع الرئيسي", key: "fk_parent_user_type__name_ar" },
    { title: "الاسم بالعربي", key: "name_ar" },
    { title: "الاسم بالإنجليزية", key: "name_en" },
    { title: "الحالة", key: "is_active", type: "Boolean" },
  ],
  "gpms-user-types": [
    { title: "النوع الرئيسي", key: "fk_parent_user_type__name_ar" },
    { title: "الاسم بالعربي", key: "name_ar" },
    { title: "الاسم بالإنجليزية", key: "name_en" },
    { title: "الحالة", key: "is_active", type: "Boolean" },
  ],
  groups: [
    { title: "اسم المجموعة", key: "name" },
    { title: "الوصف", key: "description" },
    { title: "الحالة", key: "is_active", type: "Boolean" },
  ],
};

export default headers;
