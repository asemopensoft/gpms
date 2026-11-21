import shared from "external-components";

export default function (param) {
  return {
    SyncModel: {
      label: "",
      icon: "table",
      method: () =>
        shared.getData({
          path: "sync/sync/models/",
        }),
    },
    SyncGroup: {
      label: "sync_group",
      icon: "format-list-group",
      method: () =>
        shared.getData({
          path: "sync/groups/all/",
        }),
      title: "name_ar",
    },

    // ##################### Choices ###################################
    ScreenStatusChoices: {
      label: "",
      icon: "sync",
      method: () =>
        shared.getData({
          path: "choices/ScreenStatusChoices/",
        }),
    },
    ScreenTypeChoices: {
      label: "نوع الشاشة",
      icon: "list",
      method: () =>
        shared.getData({
          path: "choices/ScreenTypeChoices/",
        }),
    },
    CompanyLevelFilterChoices: {
      label: "level",
      icon: "layers",
      method: () =>
        shared.getData({ path: "choices/CompanyLevelChoices/" }).then((e) => {
          return e.filter((f) => f.id >= param && f.id != 1);
        }),
    },
    ActionFlagChoices: {
      label: "operation",
      icon: "fraction-one-half",
      method: () =>
        shared.getData({
          path: "choices/ActionFlagChoices/",
        }),
    },
    Country: {
      label: "country",
      icon: "flag-outline",
      method: () =>
        shared.getData({
          path: "common/country/all/",
        }),
      title: "name_ar",
      screen: "CountryView",
    },
    Governorate: {
      label: "governoratename",
      icon: "city",
      method: (re_path) =>
        param || re_path
          ? shared.getData({
              path: "common/governorate/filter/",
              filters: [
                {
                  field: "fk_country",
                  value: param,
                },
              ],
              re_path,
            })
          : [],
      screen: "AddGovernorate",
      title: "name",
    },
    Directorate: {
      label: "directoratename",
      icon: "map-outline",
      method: (re_path) =>
        param || re_path
          ? shared.getData({
              path: "common/directorate/filter/",
              filters: [
                {
                  field: "fk_governorate",
                  value: param,
                },
              ],
              re_path,
            })
          : [],
      screen: "AddDirectorate",
      title: "name_ar",
    },
    Region: {
      label: "region",
      icon: "map-marker-outline",
      method: (re_path) =>
        param || re_path
          ? shared.getData({
              path: "common/region/filter/",
              filters: [
                {
                  field: "fk_directorate",
                  value: param,
                },
              ],
              re_path,
            })
          : [],
      title: "name_ar",
      screen: "addRegion",
    },
    BranchByCompanyLevel: {
      label: "branch",
      icon: "sitemap",
      method: () =>
        param
          ? shared.getData({
              path: "common/branch/filter/",
              filters: [
                {
                  field: "company_level",
                  value: param,
                },
              ],
            })
          : [],
      title: "name_ar",
    },
    ContactTypeChoices: {
      label: "",
      icon: "account-box",
      method: () =>
        shared.getData({
          path: "choices/ContactTypeChoices/",
        }),
    },
    BranchTypeChoice: {
      label: "branch_type",
      icon: "office-building",
      method: () =>
        shared.getData({
          path: "choices/BranchTypeChoice/",
        }),
    },
    screen_by_system: {
      label: "parent_screen",
      icon: "account-box",
      method: () =>
        param
          ? shared.getData({
              path: "screens/screen/filter/",
              filters: [
                {
                  field: "fk_default_system",
                  value: param,
                },
              ],
            })
          : [],
    },
    System: {
      label: "system",
      icon: "account-box",
      method: () => {},
      title: "name_ar",
    },
    GroupsUser: {
      label: "group",
      icon: "account-group",
      method: () =>
        shared.getData({
          path: "user-manager/groups/all/",
        }),
      screen: "AddGroup",
    },
    UserType: {
      label: "user_type",
      icon: "account-circle",
      method: () =>
        shared.getData({
          path: "user-manager/user-type/all/",
        }),
      title: "name_ar",
    },
    UserTypeForManager: {
      label: "user_type",
      icon: "account-circle",
      method: () =>
        shared.getData({
          path: "user-manager/user-type/for-manager/",
        }),
      title: "name_ar",
    },
    permissionsByScreen: {
      label: "screen_permissions",
      icon: "account-group",
      method: () =>
        param
          ? shared.getData({
              path: "screens/screen-permission/filter/",
              filters: [
                {
                  field: "fk_screen",
                  value: param,
                },
              ],
            })
          : [],
      title: "operation_type__display",
    },

    parent_screen: {
      label: "parent_screen",
      icon: "account-box",
      method: () =>
        shared.getData({
          path: "screens/screen/all/",
        }),
    },
    screen_by_system: {
      label: "parent_screen",
      icon: "account-box",
      method: () =>
        param
          ? shared.getData({
              path: "screens/screen/filter/",
              filters: [
                {
                  field: "fk_default_system",
                  value: param,
                },
              ],
            })
          : [],
    },
    system: {
      label: "system",
      icon: "application-cog-outline",
      method: () =>
        shared.getData({
          path: "screens/systems/all/",
        }),

      title: "name_ar",
    },
    CompanyLevelChoices: {
      label: "level",
      icon: "layers",
      method: () =>
        shared.getData({
          path: "choices/CompanyLevelChoices/",
        }),
    },

    CompanyLevelFilterChoices: {
      label: "level",
      icon: "layers",
      method: () =>
        shared.getData({ path: "choices/CompanyLevelChoices/" }).then((e) => {
          return e.filter((f) => f.id >= param && f.id != 1);
        }),
    },
    add_to_level: {
      label: "branch",
      icon: "sitemap",
      method: (re_path) =>
        param || re_path
          ? shared.getData({
              path: "common/branch/filter/",
              filters: [
                {
                  field: "company_level",
                  value: param,
                },
              ],
              re_path,
            })
          : [],

      title: "name_ar",
    },
    Groupes: {
      label: "group",
      icon: "account-group",
      method: () =>
        shared.getData({
          path: "user-manager/groups/all/",
        }),
      title: "name",
    },
    GroupesForManager: {
      label: "group",
      icon: "account-group",
      method: () =>
        param
          ? shared.getData({
              path: `user-manager/groups/for-manager/?company_level=${param.company_level}&fk_user_type=${param.fk_user_type}`,
            })
          : [],
      title: "name",
    },
    parent_screen: {
      label: "parent_screen",
      icon: "account-box",
      method: () => shared.getData({ path: "screens/screen/all/" }),
    },
    TypeOfDisplayChoices: {
      label: "service_status",
      icon: "numerc",
      method: () =>
        shared.getData({
          path: "choices/TypeOfDisplayChoices/",
        }),
    },
    SubmissionTypeChoice: {
      label: "courses.submission_type",
      icon: "file-document-outline",
      method: () =>
        shared.getData({
          path: "choices/SubmissionTypeChoice/",
        }),
    },
    DutyRoleChoices: {
      label: "duty_role",
      icon: "",
      method: () =>
        shared.getData({
          path: "choices/DutyRoleChoices/",
        }),
    },
    LessonsInstructor: {
      label: "lesson.lesson",
      icon: "",
      method: () =>
        param
          ? shared.getData({
              path: `api/v1/courses/courses-content-instructor/lessons/?org=${param.org}&fk_course=${param.fk_course}`,
            })
          : [],
      value: "id",
      title: "name",
    },
    AssignmentsCourse: {
      label: "assignment.assignment",
      icon: "",
      method: () =>
        param
          ? shared.getData({
              path: `api/v1/lessons/assignments-course/?org=${param.org}&fk_course=${param.fk_course}`,
              data: ["results"],
            })
          : [],
      value: "assignment",
      title: "name",
    },
    LessonType: {
      label: "lesson.lesson_type",
      icon: "",
      method: () =>
        shared.getData({
          path: "choices/LessonType/",
        }),
    },
    ContentType: {
      label: "content_type",
      icon: "",
      method: () =>
        shared.getData({
          path: "choices/ContentType/",
        }),
    },
    StatusAssignment: {
      label: "StatusAssignment",
      icon: "",
      method: () =>
        shared.getData({
          path: "choices/StatusAssignment/",
        }),
    },
    PrepareChoice: {
      label: "assignment.status",
      icon: "certificate-outline",
      method: () =>
        shared.getData({
          path: "choices/PrepareChoice/",
        }),
    },
    periodForBatch: {
      label: "period",
      icon: "clock",
      method: () =>
        param
          ? shared.getData({
              path: `api/v1/lessons/periods/all?org=${param}`,
            })
          : [],
      title: "full_period",
    },
    DailySchedule: {
      label: "daily_schedule",
      icon: "calendar",
      method: () =>
        param.org
          ? shared.getData({
              path: `api/v1/lessons/study-schedule/data-for-add/?org=${
                param.org
              }&${param.date ? "&date=" + param.date : ""}&${
                param.fk_period ? "&period=" + param.fk_period : ""
              }`,
            })
          : [],
      title: "name",
    },
    LessonsBySchedule: {
      label: "lesson_select",
      icon: "calendar",
      method: () =>
        param.schedule_id
          ? shared.getData({
              path: `api/v1/lessons/lesson/lessons-by-schedule?org=${param.org}&schedule_id=${param.schedule_id}`,
            })
          : shared.getData({
              path: `api/v1/lessons/lesson/all/?org=${param.org}`,
            }),
      title: "name",
    },
    LessonsByCourse: {
      label: "lesson_select",
      icon: "calendar",
      method: () =>
        param.course_id
          ? shared.getData({
              path: `api/v1/lessons/lesson/all/?org=${param.org}&fk_course=${param.course_id}`,
            })
          : shared.getData({
              path: `api/v1/lessons/lesson/all/?org=${param.org}`,
            }),
      title: "name",
    },
    AscendingDescending: {
      label: "AscendingDescending",
      icon: "",
      method: () => {},
    },
    Program: {
      label: "Program",
      icon: "",
      method: () =>
        param
          ? shared.getData({
              path: "api/v1/courses/programs/all/",
              params: { org: param },
            })
          : [],
    },
    Lesson: {
      label: "lesson_select",
      icon: "",
      method: () =>
        param
          ? shared.getData({
              path: "api/v1/lessons/lesson/all/",
              params: { org: param },
            })
          : [],
    },
    Students: {
      label: "the_student",
      icon: "",
      method: () => {
        return param.fk_lesson && param.org
          ? shared.getData({
              path: `api/v1/student/students/all/?org=${param.org}&fk_lesson=${param.fk_lesson}`,
            })
          : [];
      },
    },
    CourseByProgram: {
      label: "Course",
      icon: "",
      method: () =>
        param.course_id
          ? shared.getData({
              path: `api/v1/courses/courses/?org=${param.org}&${
                param.course_id ? "&course_id=" + param.course_id : ""
              }`,
              params: { ...param },
              data: ["results"],
            })
          : [],
      title: "name_ar",
    },
    Courses: {
      label: "Course",
      icon: "",
      method: () =>
        param
          ? shared.getData({
              path: `api/v1/courses/courses/?org=${param}`,
              params: { ...param },
              data: ["results"],
            })
          : [],
      title: "name_ar",
    },
    TeacherCourses: {
      label: "Course",
      icon: "",
      method: () =>
        shared.getData({
          path: `api/v1/courses/course-instructors/`,
          data: ["results"],
        }),
      title: "fk_course__name_ar",
      value: "fk_course",
    },

    EstimateGrades: {
      label: "Estimate",
      icon: "",
      method: () =>
        param
          ? shared.getData({
              path: "api/v1/grades/estimates/",
              params: { org: param },
              data: ["results"],
            })
          : [],
    },

    Organizations: {
      label: "dashboard_student.organizations",
      icon: "",
      method: () =>
        shared.getData({
          path: "api/v1/admins/dashboard-institutions/select/",
        }),
      value: "fk_branch",
      title: "name_org",
    },

    /////////////////////////////////////// services /////////////////////////////////////////

    User: {
      label: "user",
      icon: "account-circle",
      method: () =>
        shared.getData({
          path: "user-manager/users/all/",
        }),
      title: "first_name",
    },
    OutputTemplateTypeChoice: {
      label: "output_template_type",
      icon: "file-document-outline",
      method: () =>
        shared.getData({
          path: "choices/OutputTemplateTypeChoice/",
        }),
    },
    OutputFunctionsChoice: {
      label: "function",
      icon: "check-outline",
      method: () =>
        shared.getData({
          path: "d-services/available-functions/",
          params: {
            type: "output_data",
          },
        }),
      value: "name",
      title: "description",
    },
    InputTemplateTypeChoice: {
      label: "input_template_type",
      icon: "file-edit-outline",
      method: () =>
        shared.getData({
          path: "choices/InputTemplateTypeChoice/",
        }),
    },
    InputFunctionsChoice: {
      label: "function",
      icon: "check-outline",
      method: () =>
        shared.getData({
          path: "d-services/available-functions/",
          params: {
            type: "input_data",
          },
        }),
      value: "name",
      title: "description",
    },
    RequesterFunctionsChoice: {
      label: "function",
      icon: "check-outline",
      method: () =>
        shared.getData({
          path: "d-services/available-functions/",
          params: {
            type: "requester",
          },
        }),
      value: "name",
      title: "description",
    },
    ServiceCategoryChoice: {
      label: "service_category",
      icon: "shape-outline",
      method: () =>
        shared.getData({
          path: "choices/ServiceCategoryChoice/",
        }),
    },
    PrerequisiteStatusChoice: {
      label: "prerequisite_status",
      icon: "check-outline",
      method: () =>
        shared.getData({
          path: "choices/PrerequisiteStatusChoice/",
        }),
    },
    ComponentTypeChoice: {
      label: "component_type",
      icon: "form-select",
      method: () =>
        shared.getData({
          path: "choices/ComponentTypeChoice/",
        }),
    },
    ServiceVersions: {
      label: "version",
      icon: "source-branch",
      method: () =>
        param
          ? shared.getData({
              path: "d-services/service-versions/filter/",
              filters: [
                {
                  field: "fk_service",
                  value: param,
                },
              ],
            })
          : [],
      title: "version_name",
    },
    WorkflowStages: {
      label: "",
      icon: "",
      method: () =>
        shared.getData({
          path: "d-services/workflow-stages/select/",
        }),
    },
    AvailableServiceWorkflowStages: {
      label: "",
      icon: "",
      method: () =>
        param
          ? shared.getData({
              path: `d-services/workflow/services/${param}/available-stages/`,
            })
          : [],
    },
    ExecutionFunctionsChoice: {
      label: "function",
      icon: "check-outline",
      method: () =>
        shared.getData({
          path: "d-services/available-functions/",
          params: {
            type: "execution",
          },
        }),
      value: "name",
      title: "description",
    },
    ValidatorFunctionsChoice: {
      label: "function",
      icon: "check-outline",
      method: () =>
        shared.getData({
          path: "d-services/available-functions/",
          params: {
            type: "validator",
          },
        }),
      value: "name",
      title: "description",
    },
    Groupes: {
      label: "group",
      icon: "account-group",
      method: () =>
        shared.getData({
          path: "user-manager/groups/all/",
        }),
      title: "name",
    },
    ServiceStatusChoices: {
      label: "",
      icon: "",
      method: () =>
        shared.getData({
          path: "choices/ServiceStatusChoices/",
        }),
    },
    PriorityChoices: {
      label: "",
      icon: "",
      method: () =>
        shared.getData({
          path: "choices/PriorityChoices/",
        }),
    },
    ServiceWorkflowSteps: {
      label: "service_workflow_steps",
      icon: "ballot-outline",
      method: () =>
        param
          ? shared.getData({
              path: "d-services/service-workflow-steps/filter/",
              filters: [
                {
                  field: "fk_service",
                  value: param,
                },
              ],
            })
          : [],
      title: "fk_stage__name_ar",
    },
    WorkflowStageTypeChoice: {
      label: "stage_type",
      icon: "layers-outline",
      method: () =>
        shared.getData({
          path: "choices/WorkflowStageTypeChoice/",
        }),
    },
    GrantSourceTypeChoice: {
      label: "source_type",
      icon: "shape-outline",
      method: () =>
        shared.getData({
          path: "choices/GrantSourceTypeChoice/",
        }),
    },
    TargetAudienceComponentChoice: {
      label: "base_audience_component",
      icon: "account-group-outline",
      method: () =>
        shared.getData({
          path: "choices/TargetAudienceComponentChoice/",
        }),
    },
    BaseComponentChoice: {
      label: "base_audience_component",
      icon: "puzzle-outline",
      method: () =>
        shared.getData({
          path: "choices/BaseComponentChoice/",
        }),
    },
    ErpDataFunctionsChoice: {
      label: "function",
      icon: "check-outline",
      method: () =>
        shared.getData({
          path: "d-services/available-functions/",
          params: {
            type: "erp_data",
          },
        }),
      value: "name",
      title: "description",
    },
    ServiceStatusChoice: {
      label: "",
      icon: "",
      method: () =>
        shared.getData({
          path: "choices/ServiceStatusChoice/",
        }),
    },
    PriorityChoice: {
      label: "",
      icon: "",
      method: () =>
        shared.getData({
          path: "choices/PriorityChoice/",
        }),
    },
    PaymentStatusChoice: {
      label: "payment_status",
      icon: "check-outline",
      method: () =>
        shared.getData({
          path: "choices/PaymentStatusChoice/",
        }),
    },
    GrantStatusChoice: {
      label: "grant_status",
      icon: "check-outline",
      method: () =>
        shared.getData({
          path: "choices/GrantStatusChoice/",
        }),
    },
    DiscountStatusChoice: {
      label: "discount_status",
      icon: "check-outline",
      method: () =>
        shared.getData({
          path: "choices/DiscountStatusChoice/",
        }),
    },
  };
}
