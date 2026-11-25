// <!-- added by samer -->


import { createRouter, createWebHistory } from "vue-router/auto";

import shared from "external-components";
import LogIn from "@/pages/UserManagment/LogIn/LogIn.vue";
import index from "../pages/index.vue";
import DashBoard from "../pages/DashBoard/DashBoard.vue";
import NotFoundView from "@/pages/GPMS/NotFoundView.vue";
import settings from "../../settings";
import { state } from "@/store/state";
import { getProfile } from "@/utils/Function";

function hasCoreScreenAccess(routerInstance, authStore, routeName) {
  if (
    state.is_super_user === true ||
    state.is_super_user === "true" ||
    authStore.isSuperUser
  ) {
    return true;
  }
  // OpenSoft Core enforces BOTH GroupScreenPermission (operation_type = 1 view)
  // AND UserType/Organization screen eligibility (registered dynamically via /screens/screen/list/).
  if (!routerInstance.hasRoute(routeName)) {
    return false;
  }
  if (
    typeof authStore.checkPermission === "function" &&
    authStore.checkPermission("view", routeName)
  ) {
    return true;
  }
  const perms =
    authStore.permissions?.[routeName] || state.permissions?.[routeName];
  return Array.isArray(perms) && perms.some((op) => Number(op) === 1);
}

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
  {
    path: "/select-organization",
    name: "SelectOrganization",
    component: () => import("@/pages/Organization/SelectOrganization.vue"),
    meta: { requiresAuth: true, skipOrgCheck: true, title: "اختيار المؤسسة" },
  },
];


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
      props: {
        name_ar: "لوحة المتابعة",
        name_en: "Dashboard",
      },
      meta: { requiresAuth: true },
    },
    {
      path: "screen",
      name: "screen",
      component: DashBoard,
      props: {
        name_ar: "لوحة المتابعة",
        name_en: "Dashboard",
      },
      meta: { requiresAuth: true },
    },
    {
      path: "user-profile",
      name: "user-profile",
      component: shared.ProfilePage,
      props: {
        name_ar: "الملف الشخصي",
        name_en: "Profile",
      },
      meta: { requiresAuth: true, title: "الملف الشخصي", title_en: "Profile" },
    },
    {
      path: "screen-view",
      name: "screen-view",
      component: shared.ScreenView,
      props: {
        name_ar: "إدارة الشاشات",
        name_en: "Screens Management",
      },
      meta: { requiresAuth: true },
    },
    {
      path: "instructions",
      name: "instructions",
      component: shared.InstructionsView,
      props: {
        name_ar: "التعليمات",
        name_en: "Instructions",
      },
      meta: { requiresAuth: true },
    },
    {
      path: "/:pathMatch(.*)*",
      name: "NotFound",
      component: NotFoundView,
      props: {
        name_ar: "الصفحة غير موجودة",
        name_en: "Page Not Found",
      },
      meta: { requiresAuth: true },
    },
  ],
};

const router = createRouter({
  history: createWebHistory(),
  routes: [...routes, routes_paths],
});

shared.routers(router);
if (typeof window !== "undefined") {
  window.appRouter = router;
}

// حماية إضافية على مستوى البورتال: التحقق من اختيار المؤسسة
router.afterEach(() => { });

// Guard يتحقق من اختيار المؤسسة وصلاحية شاشة البداية بعد الـ guard الأساسي في المكتبة المشتركة
router.beforeResolve(async (to, from, next) => {
  // تخطي صفحات الضيوف وصفحة اختيار المؤسسة
  if (to.meta?.quest || to.meta?.skipOrgCheck || to.name === "Login" || to.name === "SelectOrganization") {
    next();
    return;
  }

  // التحقق من أن المستخدم مسجل الدخول
  const authStore = shared.useAuthStore();
  if (!authStore.isAuthenticated) {
    next();
    return;
  }

  // انتظار تهيئة ملف المستخدم وصلاحيات OpenSoft Core قبل فحص صلاحية الشاشة الافتراضية
  if (!state.profile) {
    await getProfile().catch(() => { });
  }

  const isSuperUser =
    state.is_super_user === true ||
    state.is_super_user === "true" ||
    authStore.isSuperUser;

  // التحقق من وجود مؤسسة محددة لغير مسؤولي النظام (Super Admin)
  if (!isSuperUser) {
    const cachedOrg = localStorage.getItem("current_org");
    if (!cachedOrg) {
      next({ name: "SelectOrganization" });
      return;
    }

    // VQA-001: توجيه المستخدمين الذين لا يملكون صلاحية عرض لوحة المتابعة في OpenSoft Core
    // (شاشة مسجلة لنوع المستخدم + صلاحية العرض operation_type=1) إلى بوابة الطالب المصرح لهم بها
    const normalizedPath = (to.path || "").replace(/\/+$/, "") || "/";
    const isDashboardTarget =
      to.name === "dash-board" ||
      to.name === "screen" ||
      to.name === "gpms-dashboard" ||
      normalizedPath === "/gpms/dashboard";

    if (
      isDashboardTarget &&
      state.profile &&
      !hasCoreScreenAccess(router, authStore, "gpms-dashboard") &&
      hasCoreScreenAccess(router, authStore, "gpms-student-portal") &&
      to.name !== "gpms-student-portal"
    ) {
      next({ name: "gpms-student-portal", replace: true });
      return;
    }
  }

  next();
});

export default router
