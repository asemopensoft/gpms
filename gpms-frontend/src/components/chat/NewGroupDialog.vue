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
              <v-icon color="white" size="24">mdi-account-group</v-icon>
            </div>
            <div>
              <h3 class="text-white font-weight-bold mb-0">
                {{ $t("chat.newGroup.title") }}
              </h3>
              <div class="text-white-70">
                {{ $t("chat.newGroup.subtitle") }}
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
      <v-card-text
        class="pa-0 d-flex flex-column"
        style="height: 600vh; min-height: 500px; max-height: 700px"
      >
        <div class="pa-4 bg-surface z-1 relative">
          <!-- Group Image & Name -->
          <div class="d-flex align-center mb-4">
            <div class="position-relative me-4">
              <v-hover v-slot="{ isHovering, props }">
                <v-avatar
                  class="cursor-pointer group-avatar-placeholder elevation-3"
                  v-bind="props"
                  :class="{ 'on-hover': isHovering }"
                  size="64"
                  @click="fileInput && fileInput.click()"
                >
                  <v-img
                    v-if="groupImagePreview"
                    :src="groupImagePreview"
                    cover
                  />
                  <template>
                    <v-icon color="white" size="28">mdi-camera</v-icon>
                    <div class="plus-badge">
                      <v-icon color="white" size="14">mdi-plus</v-icon>
                    </div>
                  </template>
                </v-avatar>
              </v-hover>
              <input
                type="file"
                ref="fileInput"
                class="d-none"
                accept="image/*"
                @change="onImageSelected"
              />
            </div>
            <v-text-field
              v-model="groupName"
              class="flex-grow-1 modern-input"
              color="primary"
              density="comfortable"
              hide-details
              :placeholder="$t('chat.newGroup.groupNamePlaceholder')"
              rounded="xl"
              variant="outlined"
            >
              <template #prepend-inner>
                <v-icon color="medium-emphasis">mdi-pencil</v-icon>
              </template>
            </v-text-field>
          </div>

          <!-- Search Participants -->
          <v-text-field
            v-model="search"
            bg-color="surface"
            class="modern-search"
            density="compact"
            hide-details
            :placeholder="$t('chat.newGroup.searchParticipants')"
            rounded="xl"
            variant="outlined"
          >
            <template #prepend-inner>
              <v-icon class="opacity-70" color="primary">mdi-magnify</v-icon>
            </template>
          </v-text-field>
        </div>

        <!-- Selected count -->
        <div class="d-flex align-center px-4 py-2 bg-surface">
          <span class="text-medium-emphasis font-weight-bold">{{
            $t("chat.newGroup.participants", { count: selectedUsers.length })
          }}</span>
          <v-divider class="mx-3" />
        </div>

        <!-- Selected Users Chips -->
        <div v-if="selectedUsers.length > 0" class="px-4 pb-2">
          <div
            class="d-flex gap-1 overflow-x-auto pb-1"
            style="white-space: nowrap"
          >
            <v-chip
              v-for="userId in selectedUsers"
              :key="userId"
              closable
              color="primary"
              size="small"
              variant="tonal"
              class="flex-shrink-0"
              @click:close="removeSelection(userId)"
            >
              {{ getUserName(userId) }}
            </v-chip>
          </div>
        </div>

        <!-- Loading -->
        <div v-if="loading" class="text-center py-8">
          <AppLoader size="sm" />
        </div>

        <!-- Grouped Participants List -->
        <div
          v-else-if="filteredGroups.length > 0"
          class="flex-grow-1 overflow-y-auto px-2 participant-list"
        >
          <v-expansion-panels variant="accordion" class="grouped-panels">
            <v-expansion-panel
              v-for="group in filteredGroups"
              :key="group.key"
              class="group-panel mb-2 rounded-lg"
              elevation="0"
            >
              <v-expansion-panel-title class="group-title py-2 px-3">
                <div class="d-flex align-center flex-grow-1">
                  <v-avatar
                    class="group-icon-avatar me-3"
                    color="primary"
                    size="36"
                    variant="tonal"
                  >
                    <v-icon size="18">{{ group.icon }}</v-icon>
                  </v-avatar>
                  <div class="flex-grow-1">
                    <div class="font-weight-bold text-body-2">
                      {{ group.label }}
                    </div>
                    <div class="text-caption text-medium-emphasis">
                      {{ getGroupSelectionText(group) }}
                    </div>
                  </div>
                  <!-- Select All in Group -->
                  <div class="d-flex ga-1 me-2" @click.stop>
                    <v-tooltip
                      location="top"
                      :text="
                        isGroupFullySelected(group)
                          ? 'إلغاء تحديد الكل'
                          : 'تحديد الكل'
                      "
                    >
                      <template #activator="{ props }">
                        <v-btn
                          v-bind="props"
                          :color="
                            isGroupFullySelected(group) ? 'warning' : 'primary'
                          "
                          icon
                          size="x-small"
                          variant="tonal"
                          @click.stop="toggleGroupSelection(group)"
                        >
                          <v-icon size="16">{{
                            isGroupFullySelected(group)
                              ? "mdi-checkbox-marked"
                              : "mdi-checkbox-blank-outline"
                          }}</v-icon>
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
                      :class="{
                        'selected-item': selectedUsers.includes(user.id),
                      }"
                      rounded
                      @click="toggleSelection(user)"
                    >
                      <template #prepend>
                        <div class="position-relative me-3">
                          <v-avatar size="40">
                            <v-img
                              v-if="user.avatar"
                              cover
                              :src="user.avatar"
                            />
                            <span
                              v-else
                              class="bg-primary text-white w-100 h-100 d-flex align-center justify-center font-weight-bold"
                              >{{ user.name.charAt(0).toUpperCase() }}</span
                            >
                          </v-avatar>
                        </div>
                      </template>
                      <v-list-item-title class="font-weight-medium text-body-2">
                        {{ user.name }}
                      </v-list-item-title>
                      <v-list-item-subtitle class="text-caption">
                        @{{ user.username }}
                      </v-list-item-subtitle>
                      <template #append>
                        <div
                          class="selection-circle"
                          :class="{ selected: selectedUsers.includes(user.id) }"
                        >
                          <v-icon
                            v-if="selectedUsers.includes(user.id)"
                            color="white"
                            size="16"
                            >mdi-check</v-icon
                          >
                        </div>
                      </template>
                    </v-list-item>
                    <v-divider
                      v-if="idx < group.users.length - 1"
                      class="mx-4 border-opacity-15"
                    />
                  </template>
                </v-list>
              </v-expansion-panel-text>
            </v-expansion-panel>
          </v-expansion-panels>
        </div>

        <!-- No results -->
        <div v-else class="text-center py-8 opacity-60">
          <v-icon class="mb-2" color="medium-emphasis" size="48"
            >mdi-account-off-outline</v-icon
          >
          <div class="text-medium-emphasis">
            {{ $t("chat.newChat.noResults") }}
          </div>
        </div>

        <!-- Private Group Toggle & Action -->
        <div class="pa-4 bg-surface border-t border-opacity-10">
          <div
            class="d-flex align-center justify-space-between mb-3 pa-3 rounded-lg"
          >
            <div class="d-flex align-center">
              <v-avatar class="me-3" color="surface" size="36">
                <v-icon color="success" size="20">mdi-lock</v-icon>
              </v-avatar>
              <div>
                <div class="font-weight-bold text-body-2">
                  {{ $t("chat.newGroup.privateGroup") }}
                </div>
                <div class="text-medium-emphasis text-caption">
                  {{ $t("chat.newGroup.privateGroupDesc") }}
                </div>
              </div>
            </div>
            <v-switch
              v-model="isPrivate"
              color="primary"
              density="compact"
              hide-details
              inset
            />
          </div>

          <div class="d-flex gap-2">
            <v-btn
              class="flex-1 cancel-btn"
              color="medium-emphasis"
              height="44"
              rounded="xl"
              variant="outlined"
              @click="$emit('update:modelValue', false)"
            >
              <v-icon start>mdi-close</v-icon>
              {{ $t("common.cancel") }}
            </v-btn>
            <v-btn
              class="flex-1 save-btn text-white"
              color="primary"
              :disabled="!groupName || selectedUsers.length === 0"
              height="44"
              rounded="xl"
              variant="flat"
              @click="createGroup"
            >
              <v-icon start>mdi-check</v-icon>
              {{ $t("chat.newGroup.create", { count: selectedUsers.length }) }}
            </v-btn>
          </div>
        </div>
      </v-card-text>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { computed, ref, watch } from "vue";
import { useI18n } from "vue-i18n";
import { useDisplay } from "vuetify";
import { chatService } from "@/services/chatService";

const props = defineProps({
  modelValue: Boolean,
  preSelectedName: {
    type: String,
    default: "",
  },
  preSelectedMemberIds: {
    type: Array,
    default: () => [],
  },
});

const emit = defineEmits(["update:modelValue", "create-group"]);

const { t } = useI18n();
const { xs } = useDisplay();
const groupName = ref("");
const search = ref("");
const isPrivate = ref(false);
const selectedUsers = ref([]);
const contactGroups = ref([]);
const loading = ref(false);

const fileInput = ref(null);
const groupImage = ref(null);
const groupImagePreview = ref(null);

function onImageSelected(event){
  const file = event.target.files[0]
  if(file){
    groupImage.value = file
    groupImagePreview.value = URL.createObjectURL(file)
  }
}

// Map لاسترجاع أسماء المستخدمين بسرعة
const allUsersMap = computed(() => {
  const map = {};
  for (const group of contactGroups.value) {
    for (const user of group.users) {
      map[user.id] = user;
    }
  }
  return map;
});

function getUserName(userId) {
  return allUsersMap.value[userId]?.name || "مستخدم";
}

// فلترة المجموعات والمستخدمين حسب البحث
const filteredGroups = computed(() => {
  if (!search.value) return contactGroups.value;

  const q = search.value.toLowerCase();
  return contactGroups.value
    .map((group) => {
      const filteredUsers = group.users.filter(
        (u) =>
          u.name.toLowerCase().includes(q) ||
          u.username.toLowerCase().includes(q)
      );
      if (group.label.toLowerCase().includes(q) || filteredUsers.length > 0) {
        return {
          ...group,
          users: filteredUsers.length > 0 ? filteredUsers : group.users,
          count: filteredUsers.length > 0 ? filteredUsers.length : group.count,
        };
      }
      return null;
    })
    .filter(Boolean);
});

// هل جميع أعضاء المجموعة محددين؟
function isGroupFullySelected(group) {
  return group.users.every((u) => selectedUsers.value.includes(u.id));
}

// نص عدد المحددين
function getGroupSelectionText(group) {
  const selected = group.users.filter((u) =>
    selectedUsers.value.includes(u.id)
  ).length;
  if (selected === 0) return `${group.count} مستخدم`;
  return `${selected} / ${group.count} محدد`;
}

// تحديد/إلغاء تحديد مجموعة كاملة
function toggleGroupSelection(group) {
  const allIds = group.users.map((u) => u.id);
  if (isGroupFullySelected(group)) {
    selectedUsers.value = selectedUsers.value.filter(
      (id) => !allIds.includes(id)
    );
  } else {
    const newIds = allIds.filter((id) => !selectedUsers.value.includes(id));
    selectedUsers.value.push(...newIds);
  }
}

async function fetchGroupedContacts() {
  loading.value = true;
  try {
    const data = await chatService.getGroupedContacts();
    contactGroups.value = (data.groups || []).map((g) => ({
      ...g,
      users: g.users.map((u) => ({
        id: u.id,
        name: u.full_name || u.username,
        username: u.username,
        avatar: u.profile_picture,
      })),
    }));
  } catch (error) {
    console.error("Error fetching grouped contacts", error);
    try {
      const results = await chatService.getAllowedContacts();
      contactGroups.value = [
        {
          key: "all",
          label: "جهات الاتصال",
          icon: "mdi-account-group",
          count: results.length,
          metadata: {},
          users: results.map((u) => ({
            id: u.id,
            name: u.full_name || u.username,
            username: u.username,
            avatar: u.profile_picture,
          })),
        },
      ];
    } catch (e2) {
      console.error("Fallback also failed", e2);
    }
  } finally {
    loading.value = false;
  }
}

// Fetch initial list on open
watch(
  () => props.modelValue,
  (isOpen) => {
    if (isOpen) {
      search.value = "";
      fetchGroupedContacts();

      // تطبيق التحديد المسبق إذا وجد
      if (props.preSelectedMemberIds.length > 0) {
        selectedUsers.value = [...props.preSelectedMemberIds];
      } else {
        selectedUsers.value = [];
      }

      if (props.preSelectedName) {
        groupName.value = props.preSelectedName;
      } else {
        groupName.value = "";
      }

      isPrivate.value = false;
    }
  }
);

function toggleSelection(user) {
  const minIndex = selectedUsers.value.indexOf(user.id);
  if (minIndex === -1) {
    selectedUsers.value.push(user.id);
  } else {
    selectedUsers.value.splice(minIndex, 1);
  }

  groupImage.value = null;
  if (groupImagePreview.value) {
    URL.revokeObjectURL(groupImagePreview.value);
  }
  groupImagePreview.value = null;
  if (fileInput.value) {
    fileInput.value.value = "";
  }
}

function removeSelection(userId) {
  const index = selectedUsers.value.indexOf(userId);
  if (index !== -1) {
    selectedUsers.value.splice(index, 1);
  }
}

function createGroup() {
  emit("create-group", {
    name: groupName.value,
    participants: selectedUsers.value,
    isPrivate: isPrivate.value,
    image: groupImage.value,
  });
  emit("update:modelValue", false);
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

.modern-input :deep(.v-field) {
  background: rgb(var(--v-theme-surface)) !important;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
  border: 1px solid rgba(var(--v-border-color), 0.05);
}

.modern-input :deep(.v-field--focused) {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15);
}

.modern-search :deep(.v-field) {
  background: rgb(var(--v-theme-surface)) !important;
  border: 1px solid rgba(var(--v-border-color), 0.05);
}

.group-avatar-placeholder {
  background: linear-gradient(135deg, #1e40af, #3b82f6);
  transition: all 0.3s ease;
  border: 4px solid white;
}

.group-avatar-placeholder.on-hover {
  transform: scale(1.05);
}

.plus-badge {
  position: absolute;
  bottom: 0;
  right: 0;
  background-color: #3b82f6;
  border: 2px solid white;
  border-radius: 50%;
  width: 22px;
  height: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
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
  min-height: 52px;
  padding: 6px 12px;
}

.group-panel :deep(.v-expansion-panel-title__overlay) {
  opacity: 0;
}

.group-icon-avatar {
  border: 2px solid rgba(var(--v-theme-primary), 0.15);
}

.user-item {
  transition: all 0.2s ease;
  cursor: pointer;
  border: 1px solid transparent;
}

.user-item:hover {
  background-color: rgba(59, 130, 246, 0.05);
}

.user-item.selected-item {
  background-color: rgba(59, 130, 246, 0.1);
  border-color: rgba(59, 130, 246, 0.2);
}

.selection-circle {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  border: 2px solid #cbd5e1;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

.selection-circle.selected {
  background-color: #3b82f6;
  border-color: #3b82f6;
  transform: scale(1.1);
}

.cancel-btn {
  border-color: #e2e8f0 !important;
  color: #64748b !important;
}

.cancel-btn:hover {
  background: #f8fafc !important;
}

.save-btn {
  background: linear-gradient(135deg, #1e40af, #3b82f6) !important;
  font-weight: 600;
}

.save-btn:hover {
  box-shadow: 0 4px 16px rgba(59, 130, 246, 0.4);
}

.save-btn:disabled {
  background: #e2e8f0 !important;
  color: #94a3b8 !important;
  box-shadow: none;
}

.flex-1 {
  flex: 1;
}
</style>
