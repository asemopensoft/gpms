<template>
  <GPMSDashboardView v-if="canViewDashboard" />
  <div v-else-if="!isInitialized" class="gpms-page d-flex flex-column align-center justify-center py-12">
    <v-progress-circular indeterminate color="primary" size="42" width="3" class="mb-4" />
    <p class="text-body-2 text-medium-emphasis mb-0">
      {{ $t("gpms.common.loadingData") }}
    </p>
  </div>
  <div v-else class="gpms-page">
    <GPMSPageHeader
      :title="$t('gpms.dashboard.fallbackTitle')"
      :description="$t('gpms.dashboard.fallbackSubtitle')"
      icon="mdi-view-dashboard-outline"
    />
    <v-card class="gpms-card pa-6 text-center mx-auto" max-width="580" elevation="0">
      <v-avatar color="primary" variant="tonal" size="64" rounded="xl" class="mb-4">
        <v-icon size="32" color="primary">mdi-school-outline</v-icon>
      </v-avatar>
      <h2 class="text-h6 font-weight-bold mb-2">
        {{ $t("gpms.dashboard.fallbackHeading") }}
      </h2>
      <p class="text-body-2 text-medium-emphasis mb-6">
        {{ $t("gpms.dashboard.fallbackMessage") }}
      </p>
      <div class="d-flex flex-wrap justify-center ga-3">
        <v-btn
          v-if="canViewStudentPortal"
          color="primary"
          variant="flat"
          rounded="lg"
          prepend-icon="mdi-account-school-outline"
          @click="router.push({ name: 'gpms-student-portal' })"
        >
          {{ $t("gpms.dashboard.studentPortalBtn") }}
        </v-btn>
        <v-btn
          v-if="canViewSuggestedProjects"
          color="primary"
          variant="tonal"
          rounded="lg"
          prepend-icon="mdi-lightbulb-on-outline"
          @click="router.push({ name: 'gpms-suggested-projects' })"
        >
          {{ $t("gpms.dashboard.browseProjectsBtn") }}
        </v-btn>
      </div>
    </v-card>
  </div>
</template>

<script setup>
import { computed, onMounted, watchEffect } from "vue";
import { useRouter } from "vue-router";
import shared from "external-components";
import GPMSDashboardView from "@/pages/GPMS/GPMSDashboardView.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import { state } from "@/store/state";
import { getProfile } from "@/utils/Function";

const router = useRouter();
const authStore = shared.useAuthStore();

const isSuperUser = computed(() => {
  return (
    state.is_super_user === true ||
    state.is_super_user === "true" ||
    authStore.isSuperUser
  );
});

const isInitialized = computed(() => {
  return isSuperUser.value || Boolean(state.profile);
});

function hasCoreScreenAccess(routeName) {
  if (isSuperUser.value) return true;
  if (!router.hasRoute(routeName)) return false;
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

const canViewDashboard = computed(() => {
  if (!authStore.isAuthenticated || !isInitialized.value) return false;
  return hasCoreScreenAccess("gpms-dashboard");
});

const canViewStudentPortal = computed(() =>
  hasCoreScreenAccess("gpms-student-portal")
);

const canViewSuggestedProjects = computed(() =>
  hasCoreScreenAccess("gpms-suggested-projects")
);

onMounted(async () => {
  if (authStore.isAuthenticated && !state.profile) {
    await getProfile().catch(() => {});
  }
});

watchEffect(() => {
  if (!authStore.isAuthenticated || !isInitialized.value) return;
  if (
    !canViewDashboard.value &&
    canViewStudentPortal.value &&
    router.currentRoute.value.name !== "gpms-student-portal"
  ) {
    router.replace({ name: "gpms-student-portal" });
  }
});
</script>
