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
          <v-icon v-if="step.state === 'done'" icon="mdi-check" size="13" />
          <span v-else>{{ idx + 1 }}</span>
        </span>
        <span class="gpms-workflow__label">
          {{ step.label }}
          <span class="gpms-workflow__sr">
            ({{ step.state === "done" ? $t("gpms.common.stepDone") : step.state === "current" ? $t("gpms.common.stepCurrent") : $t("gpms.common.stepNotStarted") }})
          </span>
        </span>
        <span v-if="idx < steps.length - 1" class="gpms-workflow__sep" aria-hidden="true"></span>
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
import { computed, getCurrentInstance } from "vue";
import GPMSStatusBadge from "./GPMSStatusBadge.vue";
import { WORKFLOWS, getStatusMeta } from "@/utils/gpmsStatus";

// Cross-host i18n helper compatible with both vue-i18n legacy mode (UMS) and composition mode (GPMS/Portal)
const instance = getCurrentInstance();
const t = (key, ...args) => (typeof instance?.proxy?.$t === "function" ? instance.proxy.$t(key, ...args) : key);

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
.gpms-workflow {
  padding: 10px 14px;
  border-radius: var(--radius-lg, 8px);
  background: rgba(var(--v-theme-on-surface), 0.025);
  border: 1px solid rgba(var(--v-border-color), 0.08);
}

.gpms-workflow__steps {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 10px;
}

.gpms-workflow__step {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: rgba(var(--v-theme-on-surface), 0.62);
  font-size: var(--font-size-xs, 0.75rem);
}

.gpms-workflow__dot {
  display: inline-grid;
  place-items: center;
  inline-size: 22px;
  block-size: 22px;
  flex-shrink: 0;
  border-radius: var(--radius-full, 9999px);
  border: 1.5px solid rgba(var(--v-theme-on-surface), 0.28);
  font-size: 11px;
  font-weight: 700;
}

.gpms-workflow__sep {
  inline-size: 16px;
  block-size: 1.5px;
  background: rgba(var(--v-theme-on-surface), 0.16);
  flex-shrink: 0;
}

.is-done {
  color: rgba(var(--v-theme-on-surface), 0.78);
}

.is-done .gpms-workflow__dot {
  background: rgba(var(--v-theme-success), 0.12);
  border-color: rgba(var(--v-theme-success), 0.55);
  color: rgb(var(--v-theme-success));
}

.is-done .gpms-workflow__sep {
  background: rgba(var(--v-theme-success), 0.35);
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
  padding-block-start: var(--space-sm, 8px);
  border-top: 1px solid rgba(var(--v-border-color), 0.08);
}

@media (max-width: 600px) {
  .gpms-workflow__sep {
    display: none;
  }
}
</style>
