<template>
  <v-dialog v-model="dialog" class="contact-info-dialog" :fullscreen="xs" max-width="400">
    <v-card class="contact-card">
      <!-- Header with gradient -->
      <div class="contact-header">
        <div class="header-content">
          <v-btn
            class="close-btn"
            icon
            size="small"
            variant="text"
            @click="dialog = false"
          >
            <v-icon size="20">mdi-close</v-icon>
          </v-btn>
        </div>

        <!-- Avatar Section -->
        <div class="avatar-section">
          <v-avatar class="avatar-ring" size="100">
            <v-img
              cover
              :src="(contact?.profile_picture || contact?.image_user) || '/default-avatar.png'"
            />
          </v-avatar>
          <div v-if="contact?.is_online" class="status-badge">
            <span class="pulse-dot" />
            <span class="status-text">{{ $t('chat.online') }}</span>
          </div>
        </div>
      </div>

      <v-card-text class="contact-content">
        <!-- Name -->
        <div class="text-center mb-4">
          <h2 class="contact-name">{{ displayName }}</h2>
          <p class="contact-username text-secondary">
            @{{ contact?.username }}
          </p>
        </div>

        <!-- Info Cards -->
        <div class="info-list">
          <!-- Phone -->
          <div v-if="contact?.phone_number" class="info-item">
            <div class="info-icon">
              <v-icon size="20">mdi-phone</v-icon>
            </div>
            <div class="info-content">
              <span class="info-label">{{ $t('chat.info.phone') }}</span>
              <span class="info-value">{{ contact?.phone_number }}</span>
            </div>
          </div>

          <!-- Email -->
          <div v-if="contact?.email" class="info-item">
            <div class="info-icon">
              <v-icon size="20">mdi-email</v-icon>
            </div>
            <div class="info-content">
              <span class="info-label">{{ $t('chat.info.email') }}</span>
              <span class="info-value">{{ contact?.email }}</span>
            </div>
          </div>

          <!-- Bio -->
          <div v-if="contact?.bio" class="info-item">
            <div class="info-icon">
              <v-icon size="20">mdi-information</v-icon>
            </div>
            <div class="info-content">
              <span class="info-label">{{ $t('chat.info.bio') }}</span>
              <span class="info-value">{{ contact?.bio }}</span>
            </div>
          </div>

          <!-- Last Seen -->
          <div class="info-item">
            <div class="info-icon">
              <v-icon size="20">mdi-clock-outline</v-icon>
            </div>
            <div class="info-content">
              <span class="info-label">{{ $t('chat.info.lastSeen') }}</span>
              <span class="info-value">{{ lastSeen }}</span>
            </div>
          </div>
        </div>
      </v-card-text>

    </v-card>
  </v-dialog>
</template>

<script setup>
  import { computed } from 'vue'
  import { useI18n } from 'vue-i18n'
  import { useDisplay } from 'vuetify'

  const props = defineProps({
    modelValue: Boolean,
    contact: {
      type: Object,
      default: null,
    },
  })

  const emit = defineEmits(['update:modelValue', 'startChat', 'block'])

  const { t, locale } = useI18n()
  const { xs } = useDisplay()

  const dialog = computed({
    get: () => props.modelValue,
    set: val => emit('update:modelValue', val),
  })

  const displayName = computed(() => {
    if (!props.contact) return ''
    return (
      props.contact.full_name
      || `${props.contact.first_name || ''} ${props.contact.last_name || ''}`.trim()
      || props.contact.username
      || t('chat.header.userDefaultName', 'User')
    )
  })

  const lastSeen = computed(() => {
    if (props.contact?.is_online) {
      return t('chat.online')
    }
    if (props.contact?.last_seen) {
      const date = new Date(props.contact.last_seen)
      return date.toLocaleString(locale.value, {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      })
    }
    return t('chat.info.unknown')
  })
</script>

<style scoped>
/* Contact Card */
.contact-card {
  border-radius: 24px !important;
  overflow: hidden;
}

/* Header with Gradient */
.contact-header {
  background: linear-gradient(135deg, var(--wa-primary, #00a884) 0%, var(--wa-primary-light, #25d366) 50%, var(--wa-primary-dark, #128c7e) 100%);
  padding: 24px;
  padding-bottom: 70px;
  position: relative;
}

.header-content {
  display: flex;
  justify-content: flex-end;
}

.close-btn {
  color: rgba(255, 255, 255, 0.8) !important;
}

.close-btn:hover {
  color: white !important;
  background: rgba(255, 255, 255, 0.1) !important;
}

/* Avatar Section */
.avatar-section {
  position: absolute;
  bottom: -50px;
  left: 50%;
  transform: translateX(-50%);
  text-align: center;
}

.avatar-ring {
  border: 4px solid rgb(var(--v-theme-surface)) !important;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
}

/* Status Badge */
.status-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  margin-top: 8px;
}

.pulse-dot {
  width: 10px;
  height: 10px;
  background: #22c55e;
  border-radius: 50%;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0% {
    box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.7);
  }
  70% {
    box-shadow: 0 0 0 10px rgba(34, 197, 94, 0);
  }
  100% {
    box-shadow: 0 0 0 0 rgba(34, 197, 94, 0);
  }
}

.status-text {
  font-size: 0.75rem;
  color: #64748b;
  font-weight: 500;
}

/* Content */
.contact-content {
  padding: 60px 24px 24px !important;
}

.contact-name {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0;
}

.contact-username {
  font-size: 0.9rem;
  margin: 4px 0 0 0;
}

/* Info List */
.info-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.info-item {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 12px 16px;
  background: rgba(var(--v-theme-primary), 0.05);
  border-radius: 16px;
  border: 1px solid rgba(var(--v-theme-primary), 0.1);
}

.info-icon {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--wa-primary, #00a884), var(--wa-primary-light, #25d366));
  border-radius: 12px;
  color: white;
  flex-shrink: 0;
}

.info-content {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.info-label {
  font-size: 0.75rem;
  color: #64748b;
  font-weight: 500;
}

.info-value {
  font-size: 0.9rem;
  color: rgb(var(--v-theme-on-surface));
  font-weight: 500;
  word-break: break-word;
}

/* Actions */
.contact-actions {
  padding: 0 24px 24px !important;
  gap: 12px;
  display: flex;
}

.action-btn {
  flex: 1;
}
</style>
