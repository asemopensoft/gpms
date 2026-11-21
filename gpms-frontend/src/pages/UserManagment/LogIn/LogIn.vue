<template>
  <login :back-ground="bg" :logo="logo" @after-login="afterLogin" :loadingBtn="loading"  :ripple="false" :hasSSO="true">
    <template v-slot:top>
      <h1 class="university-title">
        {{ $t("systemName") }}
      </h1>
      <p class="university-subtitle">
        {{ $t("welcometo") }} {{ $t("systemName") }}
      </p>
    </template>
    <template v-slot:bootom>
      <p class="copyright-text">
        <span v-if="localeLang">
          جميع الحقوق محفوظة - {{ $t("systemName") }}
          {{ new Date().getFullYear() }}
        </span>
        <span v-else>
          All Rights Reserved - University Management System
          {{ new Date().getFullYear() }}
        </span>
      </p>
    </template>
  </login>
</template>
<script setup>
import { ref, computed, getCurrentInstance } from "vue";

import logo from "@/assets/logoUds.png";
import bg from "@/assets/bgUds.jpg";
import { useI18n } from "vue-i18n";
import shared from "external-components";
import { startProject } from "@/main";
import { useRouter, useRoute } from "vue-router";
import router from "@/router";
import { state } from "@/store/state";


const route = useRoute();
const instance = getCurrentInstance();

const { locale } = useI18n();

const login = shared.LogIn;

const systemName = "نظام المنصة الموحد";

const loading = ref(false);

const localeLang = computed(() => {
  const isArabic = locale.value === "ar";
  return isArabic;
});

const afterLogin = async () => {
  try{

  loading.value = true;
  await startProject();
  const modules = import.meta.glob("@/pages/**/*.vue");
  const allRoute = await shared.dynamicRoutes(modules);
  allRoute.forEach((route) => {
    router.addRoute("home", route);
  });

  const authStore = shared.useAuthStore();
  const isSuperUser = state.is_super_user || authStore?.isSuperUser;

  // إذا كان مسؤول نظام (Super Admin)، يدخل مباشرة
  if (isSuperUser) {
    const redirectPath = router?.currentRoute?.value?.query?.redirect || '/';
    router.push({ path: redirectPath });
    return;
  }

  // التحقق من المؤسسات للمستخدمين الآخرين
  const institution = instance.appContext.config.globalProperties.$institution;
  const orgs = institution.states.institutions || [];

  if (orgs.length === 1) {
    // مؤسسة واحدة → اختيار تلقائي والانتقال للنظام
    institution.selectInstitution(orgs[0]);
    const redirectPath = router?.currentRoute?.value?.query?.redirect || '/';
    router.push({ path: redirectPath });
  } else {
    // عدة مؤسسات أو لا توجد → شاشة الاختيار
    router.push({ name: "SelectOrganization" });
  }
  }catch{

    loading.value = false;
    }finally{
    loading.value = false;

  }
};
</script>
