<template>
  <v-chip
    :size="size"
    :color="meta.color"
    variant="tonal"
    label
    class="gpms-status-badge font-weight-bold"
    :aria-label="`${$t('gpms.common.statusPrefix')}: ${text}`"
    role="status"
  >
    <v-icon v-if="showIcon" start :icon="meta.icon" size="15" aria-hidden="true" />
    <span class="gpms-status-badge__label">{{ text }}</span>
  </v-chip>
</template>

<script setup>
import { computed, getCurrentInstance } from "vue";
import { getStatusMeta } from "@/utils/gpmsStatus";

// Cross-host i18n helper compatible with both vue-i18n legacy mode (UMS) and composition mode (GPMS/Portal)
const instance = getCurrentInstance();
const t = (key, ...args) => (typeof instance?.proxy?.$t === "function" ? instance.proxy.$t(key, ...args) : key);

const props = defineProps({
  /** team | proposal | publication | request | suggestion | roadmapStep | progressUpdate | executed */
  domain: { type: String, required: true },
  value: { type: [Number, String], default: null },
  /** نص قادم من الخادم (status_label) له الأولوية إن وُجد */
  label: { type: String, default: "" },
  size: { type: String, default: "small" },
  showIcon: { type: Boolean, default: true },
});

const meta = computed(() => getStatusMeta(props.domain, Number(props.value), t));
const text = computed(() => {
  if (props.value !== null && props.value !== undefined && meta.value.labelKey) {
    const translated = t(meta.value.labelKey);
    if (translated && translated !== meta.value.labelKey) {
      return translated;
    }
  }
  return props.label || meta.value.label;
});
</script>

<style scoped>
/* VQA-005: Prevent chip label clipping inside flex headers */
.gpms-status-badge {
  flex-shrink: 0;
  max-width: 100%;
  height: auto !important;
  min-height: 26px;
  padding-block: 3px;
}

.gpms-status-badge :deep(.v-chip__content) {
  white-space: normal;
  overflow: visible;
  text-overflow: unset;
  line-height: 1.3;
}

.gpms-status-badge__label {
  white-space: nowrap;
}

@media (max-width: 420px) {
  .gpms-status-badge__label {
    white-space: normal;
  }
}
</style>
