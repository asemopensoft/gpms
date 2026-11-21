// <!-- added by samer -->
import shared from "external-components";
import LogIn from "@/pages/UserManagment/LogIn/LogIn.vue";
import RegisterStudents from "@/pages/RegisterStudents.vue";

import index from "../pages/index.vue";
import DashBoard from "../pages/DashBoard/DashBoard.vue";
import settings from "../../settings";

const modules = import.meta.glob("../pages/**/*.vue");

const routes = [
  {
    path: settings.multiple_company ? "/:company/login" : "/login",
    name: "Login",
    component: LogIn,
    meta: { quest: true, title: "تسجيل الدخول" },
  },
  {
    path: "/sso-login",
    name: "SSOLogin",
    component: shared.SSOLoginPage,
    meta: { quest: true, title: "تسجيل الدخول - المنصة الموحدة" },
  },
  {
    path: "/register-student",
    name: "registerStudent",
    component: RegisterStudents,
    meta: { quest: true },
  },
  {
    path: "/sso/callback",
    name: "SSOCallback",
    component: shared.SSOCallback,
    meta: { quest: true, title: "جاري المعالجة..." },
  },
  {
    path: "/auth/callback",
    name: "AuthCallback",
    component: shared.AuthCallback,
    meta: { quest: true, title: "جاري التحقق..." },
  },
  {
    path: "/auth/error",
    name: "AuthError",
    component: shared.AuthError,
    meta: { quest: true, title: "خطأ في المصادقة" },
  },
  {
    path: "/logout-success",
    name: "LogoutSuccess",
    component: shared.LogoutSuccess,
    meta: { quest: true, title: "تم تسجيل الخروج" },
  },
  {
    path: "/system-selector",
    name: "SystemSelector",
    component: shared.SystemSelector,
    meta: { requiresAuth: true, title: "اختيار الانظمة", requiresSSO: true },
  },
];

export async function fetchDynamicRoutes() {
  try {
    let dynamicRoutes = [];
    var isLogIn = shared.checkAuth()

    if (isLogIn) {
      dynamicRoutes = await shared.dynamicRoutes(modules);
      try {
        const dr = dynamicRoutes.find((e) => e.name === "screen-view");
        if (dr) {
          dr.component = shared.ScreenView;
        }
      } catch (error) {
        console.log("error", error);
      }
    }

    dynamicRoutes.push({
      path: "instructions",
      name: "instructions",
      component: shared.InstructionsView,
      meta: { requiresAuth: true },
    });

    var routes_paths = {
      path: "/",
      name: "home",
      component: index,
      redirect: { name: "screen" },
      props: {
        name_ar: "الرئيسية",
        name_en: "home",
      },
      children: [
        {
          path: "/",
          name: "dash-board",
          component: DashBoard,
          meta: { requiresAuth: true },
        },
        {
          path: "screen",
          name: "screen",

          component: DashBoard,
          meta: { requiresAuth: true },
        },
        {
          path: "screen-view",
          name: "screen-view",
          component: shared.ScreenView,

          meta: { requiresAuth: true },
        },
        {
          path: "service-details/:id",
          name: "service-details",
          component: () =>
            import(
              "../pages/Services/Service/ServiceDetails.vue"
            ),
          meta: { requiresAuth: true },
          props: true,
        },
        {
          path: "/:pathMatch(.*)*",
          name: "NotFound",
          component: DashBoard,
        },
        ...dynamicRoutes,
      ],
    };

    if (shared.checkAuth()) return [...routes, routes_paths];
    else return routes;
  } catch (error) {
    console.log(error, "errors");

    return [];
  }
}
