
import shared from "external-components";
import { state } from "@/store/state";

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
    OperationTypeChoices: {
      label: "",
      icon: "layers",
      method: () =>
        shared.getData({
          path: "choices/OperationTypeChoices/",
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
    // CompanyLevelFilterChoices: {
    //   label: "level",
    //   icon: "layers",
    //   method: () =>
    //     shared.getData({ path: "choices/CompanyLevelChoices/" }).then((e) => {
    //       return e.filter((f) => f.id >= param && f.id != 1);
    //     }),
    // },
    CompanyLevelFilterChoices: {
      label: "level",
      icon: "layers",
      method: () =>
        shared.getData({
          path: "choices/CompanyLevelChoices/",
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
    GenderChoice: {
      label: "operation",
      icon: "fraction-one-half",
      method: () =>
        shared.getData({
          path: "choices/GenderChoice/",
        }),
    },
    BloodTypeChoice: {
      label: "operation",
      icon: "fraction-one-half",
      method: () =>
        shared.getData({
          path: "choices/BloodTypeChoice/",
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
      method: () => { },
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

    // CompanyLevelFilterChoices: {
    //   label: "level",
    //   icon: "layers",
    //   method: () =>
    //     shared.getData({ path: "choices/CompanyLevelChoices/" }).then((e) => {
    //       return e.filter((f) => f.id >= param && f.id != 1);
    //     }),
    // },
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
            path: `api/v1/lessons/assignments-course/select/?org=${param.org}&fk_course=${param.fk_course}`,
          })
          : [],
      value: "id",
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
    halls: {
      label: "hall",
      icon: "office-building",
      method: () =>
        param
          ? shared.getData({
            path: `api/v1/courses/programs/halls/`,
            params: { fk_program: param },
          })
          : [],
      title: "name",
    },
    DailySchedule: {
      label: "daily_schedule",
      icon: "calendar",
      method: () =>
        param.org
          ? shared.getData({
            path: `api/v1/lessons/study-schedule/data-for-add/`,
            params: {
              org: param.org,
              date: param.date,
              period: param.fk_period,
              program: param.program,
            },
          })
          : [],
      title: "name",
    },
    LessonsBySchedule: {
      label: "lesson_select",
      icon: "calendar",
      method: () =>
        param
          ? shared.getData({
            path: `api/v1/lessons/lesson/lessons-by-schedule/`,
            params: { ...param },
          })
          : [],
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
      method: () => { },
    },
    Program: {
      label: "Program",
      icon: "google-classroom",
      method: () => shared.getData({
        path: "api/v1/courses/programs/all/",
      })
    },
    ProgramForPortal: {
      label: "Program",
      icon: "google-classroom",
      method: () => shared.getData({
        path: "api/v1/portal/student-filters/programs/",
      })
    },
    SubjectForPortal: {
      label: "Subject",
      icon: "google-classroom",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/portal/student-filters/subjects/",
            params: { program_id: param },
          })
          : [],
    },
    TeacherForPortal: {
      label: "Teacher",
      icon: "google-classroom",
      method: () => shared.getData({
        path: "api/v1/portal/student-filters/teachers/",
      })
    },
    DaysForPortal: {
      label: "Day",
      icon: "google-classroom",
      method: () => shared.getData({
        path: "api/v1/portal/student-filters/days/",
      })
    },
    StudentProgram: {
      label: "Program",
      icon: "",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/courses/student-program/select/",
            params: { org: param },
          })
          : [],
    },
    coordinationLevel: {
      label: "المستوى",
      icon: "",
      method: () =>
        shared.getData({
          path: "api/v1/coordination-acceptance/levels/select/",
        }),
      title: "level"
    },


    StudentSemsterFilter: {
      label: "semester",
      icon: "flag",
      method: () =>
        param
          ? shared
            .getData({
              path: `api/v1/student/semesters/${param === "all" ? 'all' : 'filter'}/`,
              filters: param === "all" ? undefined : [
                {
                  field: "fk_level",
                  value: param,
                },
              ],
            })
          : [],
    },

    AcademicYear: {
      label: "academic_year",
      icon: "",
      method: () =>
        shared.getData({
          path: "api/v1/student/academic-years/select",
        }),
      title: "year_m"
    },
    currentyear: {
      label: "currentyear",
      icon: "",
      method: () =>
        shared.getData({
          path: "api/v1/student/academic-years/current-year/",
        }),
      title: "name"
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
        param.fk_program
          ? shared.getData({
            path: `api/v1/courses/courses/all/`,
            params: { ...param },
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
        param
          ? shared.getData({
            path: `api/v1/courses/course-instructors/select/`,
            params: { org: param },
          })
          : [],
      title: "fk_course__name_ar",
      value: "fk_course",
    },
    TeacherCourses: {
      label: "Course",
      icon: "",
      method: () =>
        param
          ? shared.getData({
            path: `api/v1/courses/course-instructors/select/`,
            params: { org: param },
          })
          : [],
      title: "fk_course__name_ar",
      value: "fk_course",
    },
    // StudentProgram: {
    //   label: "Course",
    //   icon: "",
    //   method: () =>
    //     param
    //       ? shared.getData({
    //           path: `api/v1/courses/course-instructors/student-program/`,
    //           params: { org: param },
    //         })
    //       : [],
    //   title: "fk_course__name_ar",
    //   value: "fk_course",
    // },

    EstimateGrades: {
      label: "Estimate",
      icon: "",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/grades/estimates/select/",
            params: { org: param },
          })
          : [],
      title: "name_ar",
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
    ParentStudents: {
      label: "students",
      icon: "ballot-outline",
      method: () =>
        shared.getData({
          path: "api/v1/student/overview-of-sons/student-list/",
        }),
      title: "name",
    },

    StudentsCourses: {
      label: "course",
      icon: "",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/lessons/follow-up/student-courses-folow-up/",
            params: { ...param },
          })
          : [],
    },
    StudentsCoursesForServices: {
      label: "course",
      icon: "",
      method: () =>
        shared.getData({
          path: "api/v1/lessons/follow-up/student-courses-for-services/",
          params: { fk_org: state.organization_id },
        }),
      value: "external_id",
      title: "name",
    },
    StudentsCoursesByStudent: {
      label: "course",
      icon: "",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/courses/courses/guardian-student-courses",
            params: { ...param },
          })
          : [],
    },
    LessonsByCourses: {
      label: "lessons",
      icon: "",
      method: () =>
        param["fk_course"]
          ? shared.getData({
            path: "api/v1/lessons/follow-up/student-lesson/",
            params: {
              fk_course: param["fk_course"],
            },
          })
          : [],
    },
    PLessonsByCourses: {
      label: "lessons",
      icon: "",
      method: () =>
        param["fk_course"] && param["fk_student"]
          ? shared.getData({
            path: "api/v1/lessons/guardian-follow-up/student-lesson/",
            params: param,
          })
          : [],
    },
    College: {
      label: "lessons",
      icon: "",
      method: () =>
        shared.getData({
          path: "api/v1/coordination-acceptance/college/select/",
        }),

      value: "external_id",
    },

    TypeOfHighSchool: {
      label: "",
      icon: "map-book-education",
      method: () =>
        shared.getData({
          path: "api/v1/coordination-acceptance/type-of-high-school/all/",
        }),

      value: "external_id",
    },
    SpecializationForCollege: {
      label: "lessons",
      icon: "",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/coordination-acceptance/major/filter/",
            filters: [
              {
                field: "fk_college__external_id",
                value: param,
              },
            ],
          })
          : [],
      value: "external_id",
    },
    AllDocumentType: {
      label: "documnet_type",
      icon: "file-document-alert-outline",
      method: () =>
        shared.getData({
          path: "common/document-type/filter/",
          filters: [
            {
              field: "is_active",
              value: true,
            },
          ],
        }),
      title: "name_ar",
      path: "document-type",
    },
    AssignmentByLessons: {
      label: "assignments",
      icon: "",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/lessons/follow-up/student-assignment/",
            params: {
              fk_lesson: param,
            },
          })
          : [],
    },
    PAssignmentByLessons: {
      label: "assignments",
      icon: "",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/lessons/guardian-follow-up/student-assignment/",
            params: {
              fk_lesson: param,
            },
          })
          : [],
    },
    MyStudentAcademic: {
      label: "account",
      icon: "",
      method: () =>
        shared.getData({
          path: "api/v1/student/student-academics/my-academic/",
        }),
      value: "external_id",
      title: "name",
    },
    SemesterList: {
      label: "semester",
      icon: "",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/courses/e-books/semester-list/",
            params: {
              ...param,
            },
          })
          : [],
      title: "name",
      value: "id",
    },
    Semester: {
      label: "semester",
      icon: "",
      method: () =>
        shared.getData({
          path: "api/v1/courses/enrollments/semester-list/",
        }),
      title: "name",
    },
    SemesterListForGuardian: {
      label: "semester",
      icon: "",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/courses/guardian-ebooks/semester-list/",
            params: {
              ...param,
            },
          })
          : [],
      title: "name",
      value: "id",
    },

    StudentCourses: {
      label: "courses",
      icon: "",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/courses/courses/student-courses/",
            params: { org: param },
          })
          : [],
    },
    StudentCoursesByStudent: {
      label: "courses",
      icon: "",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/courses/courses/guardian-student-courses/",
            params: { ...param },
          })
          : [],
    },
    Months: {
      label: "month",
      icon: "calendar-month-outline",
      method: () => {
        const months = [];

        for (let month = 1; month <= 12; month++) {
          months.push(month);
        }
        return months;
      },
    },
    PurposeChoice: {
      label: "purpose",
      icon: "puzzle-outline",
      method: () =>
        shared.getData({
          path: "choices/PurposeChoice/",
        }),
    },

    LanguageChoice: {
      label: "language",
      icon: "puzzle-outline",
      method: () =>
        shared.getData({
          path: "choices/LanguageChoice/",
        }),
    },

    Period4Schedule: {
      label: "period",
      icon: "clock",
      method: () =>
        shared.getData({
          path: "api/v1/lessons/periods/all/",
          params: {
            org: state.organization_id,
          },
        }),
      value: "external_id",
      title: "full_period",
    },
    //------------------------the emad adds for services and others screen
    Section: {
      label: "section",
      icon: "chart-pie",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/coordination-acceptance/section/filter/",
            filters: [
              {
                field: "fk_college__external_id",
                value: param,
              },
            ],
          })
          : [],
      title: "name_ar",
      screen: "AddSection",
      value: "external_id",
    },
    SpecializationForSection: {
      label: "specialization_name",
      icon: "book",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/coordination-acceptance/major/filter/",
            filters: [
              {
                field: "fk_section__external_id",
                value: param,
              },
            ],
          })
          : [],
      title: "name_ar",
      screen: "AddSpecialization",
      value: "external_id",
    },

    DifferentiationBatchUniversityForService: {
      label: "college",
      icon: "school",
      method: () =>
        shared.getData({
          path: "d-services/meta-data/filter/",
          // params: { org: state.organization_id },
          filters: [
            {
              field: "name_table",
              value: "DifferentiationBatchUniversityForService",
            },
          ],
        }),
      title: "title",
      value: "fk_institution",
    },
    CollegeByBranch: {
      label: "college",
      icon: "school",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/coordination-acceptance/college/filter/",
            filters: [
              {
                field: "fk_institution",
                value: param,
              },
            ],
          })
          : [],
      value: "external_id",
    },
    StudySystemByBranch: {
      label: "college",
      icon: "school",
      method: () =>
        param
          ? shared.getData({
            path: "d-services/meta-data/filter/",
            filters: [
              {
                field: "name_table",
                value: "StudySystemByBranch",
              },
              {
                field: "fk_institution",
                value: param,
              },
            ],
          })
          : [],
      title: "title",
      value: "external_id",
    },
    SeatType: {
      label: "college",
      icon: "school",
      method: () =>
        shared.getData({
          path: "d-services/meta-data/filter/",
          filters: [
            {
              field: "name_table",
              value: "SeatType",
            },
          ],
        }),
      title: "title",
      value: "external_id",
    },
    TypeOfHighSchool: {
      label: "college",
      icon: "school",
      method: () =>
        shared.getData({
          path: "d-services/meta-data/filter/",
          filters: [
            {
              field: "name_table",
              value: "TypeOfHighSchool",
            },
          ],
        }),
      title: "title",
      value: "external_id",
    },
    NoPermissionUniversities: {
      label: "Uni",
      icon: "school",
      method: () =>
        shared.getData({
          path: "d-services/general/organizations/",
        }),
      title: "fk_branch__name_ar",
      value: "fk_branch__id",
    },
    NoPermissionCollegeByUni: {
      label: "college",
      icon: "school",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/coordination-acceptance/college/filter/",
            filters: [
              {
                field: "fk_institution__fk_branch",
                value: param,
              },
            ],
          })
          : [],
      title: "name_ar",
      value: "external_id",
    },
    NoPermissionSectionByCollege: {
      label: "section",
      icon: "school",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/coordination-acceptance/section/filter/",
            filters: [
              {
                field: "fk_college__external_id",
                value: param,
              },
            ],
          })
          : [],
      title: "name_ar",
      value: "external_id",
    },
    NoPermissionSpecializationBySection: {
      label: "specialization",
      icon: "school",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/coordination-acceptance/major/filter/",
            filters: [
              {
                field: "fk_section__external_id",
                value: param,
              },
            ],
          })
          : [],
      title: "name_ar",
      value: "external_id",
    },
    GrantSource: {
      label: "grant_source",
      icon: "",
      method: () =>
        shared
          .getData({
            path: "d-services/grant-sources/select/",
          })
          .then((res) => {
            return res.map((item, i) => ({
              ...item,
              full_name: `${item?.name_ar} - ${item?.source_type__display}`,
            }));
          }),
      title: "full_name",
      value: "external_id",
    },
    portal_days: {
      label: "day",
      icon: "calendar-today",
      method: () => shared.getData({ path: "api/v1/portal/student-filters/days/" })
    },
    portal_academic_years: {
      label: "academic_year",
      icon: "calendar-month",
      method: () => shared.getData({ path: "api/v1/portal/student-filters/academic-years/" })
    },
    portal_terms: {
      label: "term",
      icon: "school",
      method: () => shared.getData({ path: "api/v1/portal/student-filters/terms/" })
    },
    instructor_portal_academic_years: {
      label: "academic_year",
      icon: "calendar-month",
      method: () => shared.getData({ path: "api/v1/portal/instructor-filters/academic-years/" })
    },
    instructor_portal_days: {
      label: "day",
      icon: "calendar-today",
      method: () => shared.getData({ path: "api/v1/portal/instructor-filters/days/" })
    },
    instructor_portal_terms: {
      label: "term",
      icon: "school",
      method: () => shared.getData({ path: "api/v1/portal/instructor-filters/terms/" })
    },
    instructor_portal_shifts: {
      label: "shift",
      icon: "clock-outline",
      method: () => shared.getData({ path: "api/v1/portal/instructor-filters/shifts/" })
    },
    instructor_portal_subjects: {
      label: "subject",
      icon: "book-open-variant",
      method: () => shared.getData({ path: "api/v1/portal/instructor-filters/subjects/" })
    },
    instructor_portal_programs: {
      label: "Program",
      icon: "google-classroom",
      method: () => shared.getData({ path: "api/v1/portal/instructor-filters/programs/" })
    },
    instructor_portal_groups: {
      label: "group",
      icon: "account-group",
      method: () => shared.getData({ path: "api/v1/portal/instructor-filters/groups/" })
    },
    instructor_portal_daily_schedules: {
      label: "daily_schedule",
      icon: "calendar-today",
      method: () => shared.getData({ path: "api/v1/portal/instructor-filters/daily-schedules/" })
    },
    instructor_portal_attendance_status: {
      label: "attendance_status",
      icon: "check-circle",
      method: () => shared.getData({ path: "api/v1/portal/instructor-filters/attendance-status/" })
    },
    program_for_portal: {
      label: "Program",
      icon: "google-classroom",
      method: () => shared.getData({
        path: "api/v1/portal/student-filters/programs/",
      })
    },
    subject_for_portal: {
      label: "Subject",
      icon: "google-classroom",
      method: () =>
        param
          ? shared.getData({
            path: "api/v1/portal/student-filters/subjects/",
            params: { program_id: param },
          })
          : [],
    },
    portal_attendance_status: {
      label: "attendance_status",
      icon: "check-circle",
      method: () => shared.getData({
        path: "api/v1/portal/student-filters/attendance-status/"
      })
    },
    permission_type: {
      label: "permission_type",
      icon: "file-document-outline",
      method: () => shared.getData({
        path: "api/v1/portal/student-filters/permission-types/"
      })
    },
  };
}
