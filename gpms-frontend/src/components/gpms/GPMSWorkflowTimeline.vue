<template>
  <nav class="gpms-workflow" :aria-label="resolvedAriaLabel">
    <ol class="gpms-workflow__steps">
      <li
        v-for="(step, idx) in steps"
        :key="step.value"
        class="gpms-workflow__step"
        :class="`is-${step.state}`"
        :aria-current="step.state === 'current' ? 'step' : undefined"
      >
        <span class="gpms-workflow__dot" aria-hidden="true">
          <v-icon v-if="step.state === 'done'" icon="mdi-check" size="14" />
          <span v-else>{{ idx + 1 }}</span>
        </span>
        <span class="gpms-workflow__label">
          {{ step.label }}
          <span class="gpms-workflow__sr">
            ({{ step.state === "done" ? $t("gpms.common.stepDone") : step.state === "current" ? $t("gpms.common.stepCurrent") : $t("gpms.common.stepNotStarted") }})
          </span>
        </span>
      </li>
    </ol>

    <div v-if="offTrack" class="gpms-workflow__off" role="status">
      <GPMSStatusBadge :domain="domain" :value="current" />
      <span class="text-caption">{{ $t("gpms.common.offTrackNotice") }}</span>
    </div>
  </nav>
</template>

<script setup>
/**
 * مخطط مراحل لمسار عمل أكاديمي.
 */
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import GPMSStatusBadge from "./GPMSStatusBadge.vue";
import { WORKFLOWS, getStatusMeta } from "@/utils/gpmsStatus";

const { t } = useI18n();

const props = defineProps({
  /** team | proposal | publication */
  domain: { type: String, required: true },
  current: { type: [Number, String], default: null },
  ariaLabel: { type: String, default: "" },
});

const resolvedAriaLabel = computed(() => props.ariaLabel || t("gpms.common.workflowStages"));
const wf = computed(() => WORKFLOWS[props.domain] || { main: [], off: [] });
const cur = computed(() => Number(props.current));
const offTrack = computed(() => wf.value.off.includes(cur.value));

const steps = computed(() => {
  const idx = wf.value.main.indexOf(cur.value);
  return wf.value.main.map((value, i) => ({
    value,
    label: getStatusMeta(props.domain, value, t).label,
    state: offTrack.value ? "idle" : idx === -1 ? "idle" : i < idx ? "done" : i === idx ? "current" : "idle",
  }));
});
</script>

<style scoped>
.gpms-workflow__steps {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-sm, 8px) var(--space-md, 16px);
}
.gpms-workflow__step {
  display: inline-flex;
  align-items: center;
  gap: var(--space-sm, 8px);
  color: rgba(var(--v-theme-on-surface), 0.6);
}
.gpms-workflow__dot {
  display: inline-grid;
  place-items: center;
  inline-size: 24px;
  block-size: 24px;
  border-radius: var(--radius-full, 9999px);
  border: 2px solid rgba(var(--v-theme-on-surface), 0.3);
  font-size: 12px;
  font-weight: 700;
}
.is-done .gpms-workflow__dot {
  background: rgb(var(--v-theme-success));
  border-color: rgb(var(--v-theme-success));
  color: rgb(var(--v-theme-on-success));
}
.is-current {
  color: rgb(var(--v-theme-primary));
  font-weight: 700;
}
.is-current .gpms-workflow__dot {
  background: rgb(var(--v-theme-primary));
  border-color: rgb(var(--v-theme-primary));
  color: rgb(var(--v-theme-on-primary));
}
.gpms-workflow__sr {
  position: absolute;
  inline-size: 1px;
  block-size: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}
.gpms-workflow__off {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-sm, 8px);
  margin-block-start: var(--space-sm, 8px);
}
</style>

