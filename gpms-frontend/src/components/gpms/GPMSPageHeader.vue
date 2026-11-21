<template>
  <header class="gpms-page-header" :aria-labelledby="titleId">
    <div class="gpms-page-header__main">
      <v-avatar v-if="icon" :color="iconColor" variant="tonal" rounded="lg" size="44" class="gpms-page-header__icon">
        <v-icon :icon="icon" size="26" aria-hidden="true" />
      </v-avatar>
      <div class="gpms-page-header__text">
        <h1 :id="titleId" class="gpms-page-header__title">{{ title }}</h1>
        <p v-if="description" class="gpms-page-header__desc">{{ description }}</p>
      </div>
    </div>

    <div v-if="$slots.actions || showRefresh" class="gpms-page-header__actions">
      <slot name="actions" />
      <v-btn
        v-if="showRefresh"
        icon="mdi-refresh"
        variant="tonal"
        rounded="lg"
        size="default"
        :loading="loading"
        :aria-label="$t('gpms.common.refreshData')"
        :title="$t('gpms.common.refreshData')"
        @click="$emit('refresh')"
      />
    </div>

    <div v-if="$slots.default" class="gpms-page-header__extra">
      <slot />
    </div>
  </header>
</template>

<script setup>
import { useId } from "vue";

defineProps({
  title: { type: String, required: true },
  description: { type: String, default: "" },
  icon: { type: String, default: "" },
  iconColor: { type: String, default: "primary" },
  showRefresh: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
});
defineEmits(["refresh"]);

const titleId = `gpms-title-${useId()}`;
</script>

<style scoped>
.gpms-page-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-md, 16px);
  padding: var(--space-md, 16px) var(--space-lg, 24px);
  margin-block-end: var(--space-md, 16px);
  background: var(--color-surface, rgb(var(--v-theme-surface)));
  border: 1px solid var(--color-border, rgba(var(--v-border-color), 0.12));
  border-radius: var(--radius-card, 6px);
}
.gpms-page-header__main {
  display: flex;
  align-items: center;
  gap: var(--space-md, 16px);
  min-width: 0;
  flex: 1 1 320px;
}
.gpms-page-header__text {
  min-width: 0;
}
.gpms-page-header__title {
  font-size: 1.25rem;
  font-weight: 800;
  line-height: 1.5;
  margin: 0;
  color: rgb(var(--v-theme-on-surface)) !important;
}
.gpms-page-header__desc {
  margin: 2px 0 0;
  color: rgba(var(--v-theme-on-surface), 0.68);
  line-height: 1.6;
}
.gpms-page-header__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-sm, 8px);
}
.gpms-page-header__extra {
  flex-basis: 100%;
}
@media (max-width: 600px) {
  .gpms-page-header {
    padding: var(--space-md, 16px);
  }
  .gpms-page-header__actions {
    width: 100%;
  }
}
</style>

