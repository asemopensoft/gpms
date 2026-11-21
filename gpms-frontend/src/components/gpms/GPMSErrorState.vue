<template>
  <v-alert type="error" variant="tonal" border="start" role="alert" class="gpms-error-state" :icon="icon">
    <div class="font-weight-bold mb-1">{{ title || $t("gpms.common.errorTitle") }}</div>
    <div class="text-body-2">{{ message || $t("gpms.common.errorMessage") }}</div>
    <template #append>
      <v-btn v-if="retryable" variant="tonal" color="error" prepend-icon="mdi-refresh" :loading="loading" @click="$emit('retry')">
        {{ $t("gpms.common.retry") }}
      </v-btn>
    </template>
  </v-alert>
</template>

<script setup>
/** حالة خطأ موحّدة: تميّز فشل الجلب عن غياب البيانات ولا تستبدل الفشل بأصفار أو قوائم فارغة. */
defineProps({
  title: { type: String, default: "" },
  message: { type: String, default: "" },
  icon: { type: String, default: "mdi-alert-circle-outline" },
  retryable: { type: Boolean, default: true },
  loading: { type: Boolean, default: false },
});
defineEmits(["retry"]);
</script>

