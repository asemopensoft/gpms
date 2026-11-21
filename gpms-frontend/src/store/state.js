import { reactive } from "vue";
// import dataList from "@/utils/DataAutoListPortal";
const storedTheme = JSON.parse(localStorage.getItem("theme")) || {
  id: 1,
  name_en: "lightTheme",
  name_ar: "فاتح",
};

export const state = reactive({
  url: "",
  theme: storedTheme,

  // alert
  alert_details: {},
  alert: false,
  snack: false,
  alert_icon_color: "",
  alert_icon: "",
  alert_title: "",
  alert_message: "",
  alert_sub_message: null,
  protected_records: false,

  page: {},
  tyt: {},

  message_protected_records: [],

  print: false,

  // notifications
  unread_generalization: [],
  unread_regulations: [],
  notifications_count: null,

  current_system:
    typeof localStorage !== "undefined" && localStorage.getItem("current_system")
      ? parseInt(localStorage.getItem("current_system"), 10)
      : 1,
  // user
  isAuthenticated: false,

  // profile
  profile: undefined,
  user_id: null,
  permissions: {},
  current_year: {},
  is_super_user: false,
  organization_id: undefined,
  organization_ex_id: undefined,
  organization_system_type: undefined,
  get isSchool() {
    return this.organization_system_type === "access-login-role-school";
  },
  get isUniversity() {
    return this.organization_system_type === "access-login-role-uds";
  },
  header_footer: null,
  variables: {},

  autolist_data: {},
  isPlatFormSys: true,
  isSSO: null,
  fk_user_type: undefined,
  fk_child_student: undefined,
  selectedCourse: null,
});

// export const autolist = dataList;
