<template>
  <header class="gpms-page-header" :aria-labelledby="titleId">
    <div class="gpms-page-header__row">
      <div class="gpms-page-header__main">
        <div class="gpms-page-header__heading">
          <v-icon
            v-if="icon"
            :icon="icon"
            :color="iconColor"
            size="22"
            class="gpms-page-header__icon flex-shrink-0"
            aria-hidden="true"
          />
          <h1 :id="titleId" class="gpms-page-header__title">{{ title }}</h1>
        </div>
        <p v-if="description" class="gpms-page-header__desc">{{ description }}</p>
      </div>

      <div v-if="$slots.actions || showRefresh" class="gpms-page-header__actions">
        <slot name="actions" />
        <v-btn
          v-if="showRefresh"
          icon="mdi-refresh"
          variant="text"
          color="primary"
          rounded="lg"
          size="small"
          class="gpms-page-header__refresh"
          :loading="loading"
          :aria-label="$t('gpms.common.refreshData')"
          :title="$t('gpms.common.refreshData')"
          @click="$emit('refresh')"
        />
      </div>
    </div>

    <div v-if="$slots.default" class="gpms-page-header__extra">
      <slot />
    </div>
  </header>
</template>

<script>
let gpmsHeaderIdCounter = 0;
</script>

<script setup>
defineProps({
  title: { type: String, required: true },
  description: { type: String, default: "" },
  icon: { type: String, default: "" },
  iconColor: { type: String, default: "primary" },
  showRefresh: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
});
defineEmits(["refresh"]);

const titleId = `gpms-title-${++gpmsHeaderIdCounter}`;
</script>

<style scoped>
/* Clean typographic page header — zero boxed chrome, zero gradient washes, zero accent stripes */
.gpms-page-header {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 0 0 16px;
  margin-block-end: 20px;
  border-bottom: 1px solid rgba(var(--v-border-color), 0.12);
}

.gpms-page-header__row {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px 16px;
  min-width: 0;
}

.gpms-page-header__main {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
  flex: 1 1 260px;
}

.gpms-page-header__heading {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.gpms-page-header__title {
  font-size: 1.35rem !important;
  font-weight: 800 !important;
  line-height: 1.3 !important;
  margin: 0 !important;
  color: rgb(var(--v-theme-on-surface)) !important;
  letter-spacing: -0.01em;
  overflow-wrap: anywhere;
}

.gpms-page-header__desc {
  margin: 0 !important;
  font-size: 0.875rem !important;
  color: rgba(var(--v-theme-on-surface), 0.65);
  line-height: 1.55;
  max-width: 72ch;
}

.gpms-page-header__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.gpms-page-header__refresh {
  min-width: 36px;
  min-height: 36px;
}

.gpms-page-header__extra {
  min-width: 0;
}

@media (max-width: 600px) {
  .gpms-page-header {
    padding-block-end: 14px;
    margin-block-end: 16px;
  }

  .gpms-page-header__title {
    font-size: 1.15rem !important;
  }

  .gpms-page-header__actions {
    width: 100%;
  }
}
</style>
