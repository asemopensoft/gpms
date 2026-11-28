<template>
  <div class="gpms-page">
    <GPMSPageHeader
      :title="$t('gpms.notFound.title')"
      :description="$t('gpms.notFound.subtitle')"
      icon="mdi-compass-off-outline"
      icon-color="warning"
    />

    <v-card class="gpms-card pa-6 pa-md-8 text-center mx-auto" max-width="560" elevation="0">
      <v-avatar color="warning" variant="tonal" size="72" rounded="xl" class="mb-4">
        <v-icon size="38" color="warning">mdi-map-marker-question-outline</v-icon>
      </v-avatar>

      <p class="gpms-kpi-value text-primary mb-2">404</p>

      <h2 class="text-h6 font-weight-bold mb-2">
        {{ $t("gpms.notFound.heading") }}
      </h2>

      <p class="text-body-2 text-medium-emphasis mb-6">
        {{ $t("gpms.notFound.message") }}
      </p>

      <div class="d-flex flex-wrap justify-center ga-3">
        <v-btn
          color="primary"
          variant="flat"
          rounded="lg"
          prepend-icon="mdi-home-outline"
          @click="goHome"
        >
          {{ $t("gpms.notFound.goHomeBtn") }}
        </v-btn>
        <v-btn
          variant="tonal"
          color="primary"
          rounded="lg"
          :prepend-icon="$i18n.locale === 'ar' ? 'mdi-arrow-right' : 'mdi-arrow-left'"
          @click="goBack"
        >
          {{ $t("gpms.notFound.goBackBtn") }}
        </v-btn>
      </div>
    </v-card>
  </div>
</template>

<script setup>
import { useRouter } from "vue-router";
import shared from "external-components";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import { state } from "@/store/state";
import { hasCoreScreenAccess } from "@/utils/gpmsI18n";

const router = useRouter();
const authStore = shared.useAuthStore();

function goHome() {
  if (hasCoreScreenAccess(router, authStore, state, "gpms-dashboard")) {
    router.push({ name: router.hasRoute("gpms-dashboard") ? "gpms-dashboard" : "dash-board" });
    return;
  }
  if (hasCoreScreenAccess(router, authStore, state, "gpms-student-portal")) {
    router.push({ name: "gpms-student-portal" });
    return;
  }
  router.push("/");
}

function goBack() {
  if (window.history.length > 1) {
    router.back();
  } else {
    goHome();
  }
}
</script>
