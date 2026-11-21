<template>
  <!-- Overlay / Fullscreen mode -->
  <div v-if="overlay || fullscreen" :class="wrapperClasses">
    <div class="app-loader-content">
      <div :class="spinnerClasses" />
      <p v-if="text" class="app-loader-text">{{ text }}</p>
    </div>
  </div>

  <!-- Inline mode (default) -->
  <div v-else :class="inlineClasses">
    <div :class="spinnerClasses" />
    <p v-if="text" class="app-loader-text">{{ text }}</p>
  </div>
</template>

<script setup>
  import { computed } from 'vue'

  const props = defineProps({
    /** Spinner size: 'xs' | 'sm' | 'md' | 'lg' | 'xl' */
    size: { type: String, default: 'md' },
    /** Optional text below the spinner */
    text: { type: String, default: '' },
    /** Show as centered overlay with semi-transparent backdrop */
    overlay: { type: Boolean, default: false },
    /** Show as fullscreen overlay (covers entire viewport) */
    fullscreen: { type: Boolean, default: false },
  })

  const spinnerClasses = computed(() => [
    'app-loader-spinner',
    `app-loader--${props.size}`,
  ])

  const wrapperClasses = computed(() => [
    'app-loader-overlay',
    { 'app-loader-overlay--fullscreen': props.fullscreen },
  ])

  const inlineClasses = computed(() => [
    'app-loader-inline',
  ])
</script>

<style scoped>
/* ── Import the single-source-of-truth animation ────────────── */
@import '@/styles/loaders.css';

/* ── Inline Mode ─────────────────────────────────────────────── */
.app-loader-inline {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 100%;
}

/* ── Overlay / Fullscreen Mode ───────────────────────────────── */
.app-loader-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(var(--v-theme-surface), 0.75);
  backdrop-filter: blur(4px);
  -webkit-backdrop-filter: blur(4px);
  z-index: 100;
  border-radius: inherit;
}

.app-loader-overlay--fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  width: 100vw;
  height: 100vh;
  z-index: 99999 !important;
  background: rgba(var(--v-theme-surface), 0.75);
  backdrop-filter: blur(4px);
  border-radius: 0;
}

.app-loader-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

/* ── Text ─────────────────────────────────────────────────────── */
.app-loader-text {
  margin: 0;
  font-size: 0.875rem;
  font-weight: 500;
  color: rgba(var(--v-theme-on-surface), 0.7);
  letter-spacing: 0.02em;
  user-select: none;
}
</style>
