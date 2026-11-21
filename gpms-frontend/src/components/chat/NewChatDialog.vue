<template>
  <v-dialog
    class="modern-dialog"
    :fullscreen="xs"
    max-width="500"
    :model-value="modelValue"
    scrollable
    @update:model-value="$emit('update:modelValue', $event)"
  >
    <v-card class="rounded-xl overflow-hidden bg-surface">
      <!-- Modern Header with Royal Blue Gradient -->
      <div class="dialog-header">
        <div class="d-flex align-center justify-space-between">
          <div class="d-flex align-center">
            <div class="icon-wrapper me-3">
              <v-icon color="white" size="24">mdi-message-plus</v-icon>
            </div>
            <div>
              <h3 class="text-white font-weight-bold mb-0">
                {{ $t("chat.newChat.title") }}
              </h3>
              <div class="text-white-70">
                {{ $t("chat.newChat.subtitle") }}
              </div>
            </div>
          </div>
          <v-btn
            class="close-btn"
            color="white"
            icon
            size="small"
            variant="text"
            @click="$emit('update:modelValue', false)"
          >
            <v-icon size="24">mdi-close</v-icon>
          </v-btn>
        </div>
      </div>

      <!-- Content -->
      <v-card-text class="pa-0 d-flex flex-column" style="max-height: 70vh;">
        <!-- Search Area -->
        <div class="search-area pa-4">
          <v-text-field
            v-model="search"
            bg-color="surface"
            class="modern-search"
            density="comfortable"
            hide-details
            :placeholder="$t('chat.newChat.search')"
            rounded="xl"
            variant="outlined"
          >
            <template #prepend-inner>
              <v-icon class="opacity-70" color="primary">mdi-magnify</v-icon>
            </template>
          </v-text-field>
        </div>

        <!-- Action: New Group -->
        <div class="px-4 pb-2" v-if="canCreateGroup">
          <v-btn
            block
            class="new-group-btn justify-space-between px-4"
            color="primary"
            height="56"
            rounded="xl"
            variant="tonal"
            @click="$emit('open-group-create')"
          >
            <div class="d-flex align-center">
              <div class="btn-icon-wrapper me-3">
                <v-icon size="20">mdi-account-group</v-icon>
              </div>
              <span class="font-weight-bold">{{
                $t("chat.newChat.newGroup")
              }}</span>
            </div>
            <v-icon class="rtl-icon" size="20">mdi-chevron-left</v-icon>
          </v-btn>
        </div>

        <div class="d-flex align-center px-4 py-2">
          <span class="text-medium-emphasis font-weight-bold">{{
            $t("chat.newChat.contacts")
          }}</span>
          <v-divider class="mx-3" />
        </div>

        <!-- Loading -->
        <div v-if="loading" class="text-center py-8">
          <AppLoader size="sm" />
        </div>

        <!-- Grouped Contacts (Accordion) -->
        <div v-else-if="filteredGroups.length > 0" class="flex-grow-1 overflow-y-auto px-2">
          <v-expansion-panels variant="accordion" class="grouped-panels">
            <v-expansion-panel
              v-for="group in filteredGroups"
              :key="group.key"
              class="group-panel mb-2 rounded-lg"
              elevation="0"
            >
              <v-expansion-panel-title class="group-title py-2 px-3">
                <div class="d-flex align-center flex-grow-1">
                  <v-avatar class="group-icon-avatar me-3" color="primary" size="36" variant="tonal">
                    <v-icon size="18">{{ group.icon }}</v-icon>
                  </v-avatar>
                  <div class="flex-grow-1">
                    <div class="font-weight-bold text-body-2">{{ group.label }}</div>
                    <div class="text-caption text-medium-emphasis">
                      {{ group.count }} {{ group.count > 10 ? 'مستخدم' : 'مستخدمين' }}
                    </div>
                  </div>
                  <!-- Quick Group Creation Buttons -->
                  <div v-if="canCreateGroup" class="d-flex ga-1 me-2" @click.stop>
                    <v-tooltip location="top" text="إنشاء مجموعة سريعة">
                      <template #activator="{ props }">
                        <v-btn
                          v-bind="props"
                          color="success"
                          icon
                          size="x-small"
                          variant="tonal"
                          @click.stop="quickCreateGroup(group)"
                        >
                          <v-icon size="16">mdi-flash</v-icon>
                        </v-btn>
                      </template>
                    </v-tooltip>
                    <v-tooltip location="top" text="تخصيص مجموعة">
                      <template #activator="{ props }">
                        <v-btn
                          v-bind="props"
                          color="primary"
                          icon
                          size="x-small"
                          variant="tonal"
                          @click.stop="customizeGroup(group)"
                        >
                          <v-icon size="16">mdi-pencil</v-icon>
                        </v-btn>
                      </template>
                    </v-tooltip>
                  </div>
                </div>
              </v-expansion-panel-title>

              <v-expansion-panel-text class="pa-0">
                <v-list bg-color="transparent" class="py-0" density="compact">
                  <template v-for="(user, idx) in group.users" :key="user.id">
                    <v-list-item
                      class="user-item py-2 px-3"
                      rounded
                      @click="startChat(user)"
                    >
                      <template #prepend>
                        <div class="position-relative me-3">
                          <v-avatar size="40">
                            <v-img v-if="user.avatar" alt="Avatar" cover :src="user.avatar" />
                            <v-sheet
                              v-else
                              class="d-flex align-center justify-center w-100 h-100 text-white font-weight-bold"
                              color="primary"
                            >
                              {{ user.name.charAt(0).toUpperCase() }}
                            </v-sheet>
                          </v-avatar>
                        </div>
                      </template>
                      <v-list-item-title class="font-weight-medium text-body-2">
                        {{ user.name }}
                      </v-list-item-title>
                      <v-list-item-subtitle class="text-caption">
                        @{{ user.username }}
                      </v-list-item-subtitle>
                    </v-list-item>
                    <v-divider v-if="idx < group.users.length - 1" class="mx-4 border-opacity-15" />
                  </template>
                </v-list>
              </v-expansion-panel-text>
            </v-expansion-panel>
          </v-expansion-panels>
        </div>

        <!-- No results -->
        <div v-else class="text-center py-8 opacity-60">
          <v-icon class="mb-2" color="medium-emphasis" size="48">mdi-account-off-outline</v-icon>
          <div class="text-medium-emphasis">
            {{ $t("chat.newChat.noResults") }}
          </div>
        </div>
      </v-card-text>
    </v-card>
  </v-dialog>
</template>

<script setup>
  import { computed, ref, watch } from 'vue'
  import { useI18n } from 'vue-i18n'
  import { useDisplay } from 'vuetify'
  import { chatService } from '@/services/chatService'
  import { useChatStore } from '@/store/chat'
  import { useToastStore } from '@/store/toastStore'
  import { state } from '@/store/state'

  const props = defineProps({
    modelValue: Boolean,
  })

  const emit = defineEmits([
    'update:modelValue',
    'open-group-create',
    'select-user',
    'open-group-with-members',
  ])

  const { t } = useI18n()
  const { xs } = useDisplay()
  const chatStore = useChatStore()
  const toastStore = useToastStore()

  const search = ref('')
  const contactGroups = ref([])
  const loading = ref(false)

  // تحديد من يحق له إنشاء مجموعة بناءً على الدور
  const canCreateGroup = computed(() => {
    const userRole = (state.user?.role || state.user?.user_type || '').toLowerCase();
    return !['student', 'guardian', 'parent', 'طالب', 'ولي أمر'].includes(userRole);
  })

  // فلترة المجموعات والمستخدمين حسب البحث
  const filteredGroups = computed(() => {
    if (!search.value) return contactGroups.value

    const q = search.value.toLowerCase()
    return contactGroups.value
      .map(group => {
        // فلترة المستخدمين داخل المجموعة
        const filteredUsers = group.users.filter(u =>
          u.name.toLowerCase().includes(q) || u.username.toLowerCase().includes(q)
        )
        // إظهار المجموعة إذا تطابق اسمها أو أحد مستخدميها
        if (group.label.toLowerCase().includes(q) || filteredUsers.length > 0) {
          return {
            ...group,
            users: filteredUsers.length > 0 ? filteredUsers : group.users,
            count: filteredUsers.length > 0 ? filteredUsers.length : group.count,
          }
        }
        return null
      })
      .filter(Boolean)
  })

  async function fetchGroupedContacts() {
    loading.value = true
    try {
      const data = await chatService.getGroupedContacts()
      contactGroups.value = (data.groups || []).map(g => ({
        ...g,
        users: g.users.map(u => ({
          id: u.id,
          name: u.full_name || u.username,
          username: u.username,
          avatar: u.profile_picture,
        }))
      }))
    } catch (error) {
      console.error('Error fetching grouped contacts', error)
      // Fallback: استخدام الـ API القديم
      try {
        const results = await chatService.getAllowedContacts()
        contactGroups.value = [{
          key: 'all',
          label: t('chat.newChat.contacts'),
          icon: 'mdi-account-group',
          count: results.length,
          metadata: {},
          users: results.map(u => ({
            id: u.id,
            name: u.full_name || u.username,
            username: u.username,
            avatar: u.profile_picture,
          }))
        }]
      } catch (e2) {
        console.error('Fallback also failed', e2)
      }
    } finally {
      loading.value = false
    }
  }

  watch(
    () => props.modelValue,
    isOpen => {
      if (isOpen) {
        search.value = ''
        fetchGroupedContacts()
      }
    },
  )

  function startChat(user) {
    emit('select-user', user)
    emit('update:modelValue', false)
  }

  // إنشاء مجموعة سريعة بكل أعضاء التصنيف
  async function quickCreateGroup(group) {
    try {
      const participantIds = group.users.map(u => u.id)
      const chat = await chatStore.createChat({
        chat_type: 'group',
        name: group.label,
        participant_ids: participantIds,
      })
      toastStore.showToast(`تم إنشاء مجموعة "${group.label}" بنجاح`, 'success')
      emit('update:modelValue', false)
      await chatStore.setActiveChat(chat.id)
    } catch (error) {
      console.error('Error creating quick group:', error)
      toastStore.showToast('حدث خطأ أثناء إنشاء المجموعة', 'error')
    }
  }

  // فتح نافذة إنشاء مجموعة مع تحديد الأعضاء مسبقاً
  function customizeGroup(group) {
    emit('open-group-with-members', {
      name: group.label,
      memberIds: group.users.map(u => u.id),
    })
    emit('update:modelValue', false)
  }
</script>

<style scoped>
.dialog-header {
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 50%, #60a5fa 100%);
  padding: 24px;
}

.icon-wrapper {
  width: 40px;
  height: 40px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.close-btn {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 8px;
}

.close-btn:hover {
  background: rgba(255, 255, 255, 0.25);
}

.text-white-70 {
  color: rgba(255, 255, 255, 0.8);
}

.search-area {
  position: relative;
  z-index: 1;
  margin-top: 1px;
}

.modern-search :deep(.v-field) {
  background: rgb(var(--v-theme-surface)) !important;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(var(--v-border-color), 0.05);
}

.modern-search :deep(.v-field--focused) {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15);
}

.new-group-btn {
  text-transform: none;
  letter-spacing: normal;
  border: 1px solid rgba(59, 130, 246, 0.2);
  background: rgba(59, 130, 246, 0.05) !important;
  color: #1e40af !important;
  transition: all 0.2s ease;
}

.new-group-btn:hover {
  background: rgba(59, 130, 246, 0.1) !important;
  transform: translateY(-1px);
}

.btn-icon-wrapper {
  width: 32px;
  height: 32px;
  background: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #3b82f6;
  box-shadow: 0 2px 6px rgba(59, 130, 246, 0.15);
}

/* Grouped Panels */
.grouped-panels {
  gap: 0;
}

.group-panel {
  border: 1px solid rgba(var(--v-border-color), 0.08);
  overflow: hidden;
}

.group-panel :deep(.v-expansion-panel-title) {
  min-height: 56px;
  padding: 8px 12px;
}

.group-panel :deep(.v-expansion-panel-title__overlay) {
  opacity: 0;
}

.group-panel :deep(.v-expansion-panel-title:hover .v-expansion-panel-title__overlay) {
  opacity: 0.04;
}

.group-icon-avatar {
  border: 2px solid rgba(var(--v-theme-primary), 0.15);
}

.user-item {
  transition: all 0.2s ease;
  cursor: pointer;
}

.user-item:hover {
  background-color: rgba(var(--v-theme-primary), 0.05);
}
</style>
