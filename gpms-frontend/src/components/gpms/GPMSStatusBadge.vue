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
    <v-icon v-if="showIcon" start :icon="meta.icon" size="16" aria-hidden="true" />
    {{ text }}
  </v-chip>
</template>

<script setup>
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { getStatusMeta } from "@/utils/gpmsStatus";

const { t } = useI18n();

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

