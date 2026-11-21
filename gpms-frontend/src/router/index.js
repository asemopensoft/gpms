// <!-- added by samer -->


import { createRouter, createWebHistory } from "vue-router/auto";
 
import shared from "external-components";
import LogIn from "@/pages/UserManagment/LogIn/LogIn.vue";
import index from "../pages/index.vue";
import DashBoard from "../pages/DashBoard/DashBoard.vue";
import settings from "../../settings";
import { state } from "@/store/state";
 
  const routes = [
    {
      path: settings.multiple_company ? "/:company/login" : "/login",
      name: "Login",
      component: LogIn,
      meta: {quest: true  ,title: "تسجيل الدخول" },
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
      meta: { requiresAuth: true, title: "اختيار الانظمة" ,requiresSSO:true},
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
        path: "instructions",
        name: "instructions",
        component: shared.InstructionsView,
        meta: { requiresAuth: true },
      },
      {
        path: "/:pathMatch(.*)*",
        name:"NotFound",
        component: DashBoard,
      },
 
    ],
  };

  const router = createRouter({
    history: createWebHistory(),
    routes:[...routes,routes_paths],
  });
 
shared.routers(router);
if (typeof window !== "undefined") {
  window.appRouter = router;
}

// حماية إضافية على مستوى البورتال: التحقق من اختيار المؤسسة
router.afterEach(() => {});

// Guard يتحقق من اختيار المؤسسة بعد الـ guard الأساسي في المكتبة المشتركة
router.beforeResolve((to, from, next) => {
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

  // تخطي الفحص إذا كان المستخدم مسؤول نظام (Super Admin)
  if (state.is_super_user || authStore.isSuperUser) {
    next();
    return;
  }

  // التحقق من وجود مؤسسة محددة
  const cachedOrg = localStorage.getItem("current_org");
  if (!cachedOrg) {
    next({ name: "SelectOrganization" });
    return;
  }

  next();
});

export default router
