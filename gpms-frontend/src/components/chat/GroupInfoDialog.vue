<template>
  <v-dialog
    v-model="dialog"
    class="group-info-dialog"
    :fullscreen="xs"
    max-width="450"
    scrollable
  >
    <v-card class="rounded-xl overflow-hidden bg-surface">
      <!-- Header with gradient -->
      <div class="dialog-header">
        <div class="d-flex align-center justify-space-between">
          <div class="d-flex align-center">
            <div class="icon-wrapper me-3">
              <v-icon color="white" size="24">mdi-account-group</v-icon>
            </div>
            <div>
              <h3 class="text-white font-weight-bold mb-0">
                {{ $t("chat.header.groupInfo") }}
              </h3>
              <div class="text-white-70">
                {{
                  $t("chat.info.participants", {
                    count: group?.participants_data?.length || 0,
                  })
                }}
              </div>
            </div>
          </div>
          <v-btn
            class="close-btn"
            color="white"
            icon
            size="small"
            variant="text"
            @click="dialog = false"
          >
            <v-icon size="24">mdi-close</v-icon>
          </v-btn>
        </div>
      </div>

      <v-card-text class="pa-0" style="max-height: 70vh">
        <!-- Group Avatar & Name Section -->
        <div class="pa-4 text-center bg-surface">
          <div class="position-relative d-inline-block mb-3">
            <v-hover v-slot="{ isHovering, props }" :disabled="!isAdmin">
              <v-avatar
                class="group-avatar elevation-4"
                :class="{ 'cursor-pointer': isAdmin, 'on-hover': isHovering }"
                size="100"
                v-bind="props"
                @click="isAdmin && triggerImageUpload()"
              >
                <v-img
                  v-if="group?.group_picture"
                  cover
                  :src="group.group_picture"
                />
                <span
                  v-else
                  class="bg-primary text-white w-100 h-100 d-flex align-center justify-center font-weight-bold"
                >
                  {{ (group?.name || "G").charAt(0) }}
                </span>
                <div v-if="isAdmin && isHovering" class="avatar-overlay">
                  <v-icon color="white" size="32">mdi-camera</v-icon>
                </div>
              </v-avatar>
            </v-hover>
            <input
              ref="imageInput"
              accept="image/*"
              class="d-none"
              type="file"
              @change="handleImageChange"
            />
          </div>

          <!-- Group Name (editable for admin) -->
          <div v-if="isEditing" class="px-4">
            <v-text-field
              v-model="editName"
              class="mb-2"
              density="compact"
              hide-details
              :placeholder="$t('chat.newGroup.groupNamePlaceholder')"
              rounded="xl"
              variant="outlined"
            >
              <template #append-inner>
                <v-btn color="success" icon size="small" @click="saveChanges">
                  <v-icon>mdi-check</v-icon>
                </v-btn>
                <v-btn color="error" icon size="small" @click="cancelEdit">
                  <v-icon>mdi-close</v-icon>
                </v-btn>
              </template>
            </v-text-field>
          </div>
          <div v-else>
            <h2 class="font-weight-bold mb-1">
              {{ group?.name || $t("chat.header.groupDefaultName", "Group") }}
              <v-btn
                v-if="isAdmin"
                class="ms-1"
                icon
                size="x-small"
                variant="text"
                @click="startEditing"
              >
                <v-icon size="18">mdi-pencil</v-icon>
              </v-btn>
            </h2>
            <p class="text-secondary mb-0">
              {{
                $t("chat.info.created", { date: formatDate(group?.created_at) })
              }}
            </p>
          </div>
        </div>

        <v-divider class="divider-light" />

        <!-- Admin Actions & Settings -->
        <div v-if="isAdmin" class="pa-3 d-flex flex-column gap-2">
          <v-btn
            block
            color="primary"
            prepend-icon="mdi-account-plus"
            rounded="xl"
            variant="tonal"
            @click="$emit('addMembers')"
          >
            {{ $t("chat.info.addMembers") }}
          </v-btn>

          <!-- Group Settings -->
          <v-list-item class="px-4 border rounded-xl mt-1" density="compact">
            <template #prepend>
              <v-icon class="me-3" color="primary" size="20"
                >mdi-message-lock-outline</v-icon
              >
            </template>
            <v-list-item-title class="text-subtitle-2 font-weight-bold">
              {{ $t("chat.info.readOnlyMode") || "المراسلة للمشرفين فقط" }}
            </v-list-item-title>
            <template #append>
              <v-switch
                color="primary"
                density="compact"
                hide-details
                :model-value="group?.is_read_only"
                @update:model-value="toggleReadOnly"
              />
            </template>
          </v-list-item>
        </div>

        <v-divider v-if="isAdmin" class="divider-light" />

        <!-- Members List -->
        <div class="members-section">
          <div class="d-flex align-center px-4 py-3 bg-surface">
            <span class="text-medium-emphasis font-weight-bold">
              {{
                $t("chat.info.participants", {
                  count: group?.participants_data?.length || 0,
                })
              }}
            </span>
            <v-divider class="mx-3 divider-light" />
          </div>

          <v-list bg-color="transparent" class="py-0">
            <template
              v-for="participant in sortedParticipants"
              :key="participant.id"
            >
              <v-list-item class="px-4 py-2">
                <template #prepend>
                  <div class="position-relative me-3">
                    <v-avatar size="48">
                      <v-img
                        v-if="participant.user.profile_picture"
                        cover
                        :src="participant.user.profile_picture"
                      />
                      <span
                        v-else
                        class="bg-primary text-white w-100 h-100 d-flex align-center justify-center font-weight-bold"
                      >
                        {{
                          (
                            participant.user.full_name ||
                            participant.user.username ||
                            "U"
                          )
                            .charAt(0)
                            .toUpperCase()
                        }}
                      </span>
                    </v-avatar>
                    <div v-if="participant.user.is_online" class="status-dot" />
                  </div>
                </template>

                <v-list-item-title class="font-weight-medium">
                  {{ participant.user.full_name || participant.user.username }}
                  <v-chip
                    v-if="participant.is_admin"
                    class="ms-2"
                    color="primary"
                    size="x-small"
                    variant="tonal"
                  >
                    {{ $t("chat.info.admin") }}
                  </v-chip>
                  <v-chip
                    v-if="participant.user.id === currentUserId"
                    class="ms-1"
                    color="success"
                    size="x-small"
                    variant="tonal"
                  >
                    {{ $t("chat.info.you") }}
                  </v-chip>
                </v-list-item-title>

                <v-list-item-subtitle class="">
                  {{
                    participant.user.is_online
                      ? $t("chat.online")
                      : $t("chat.offline")
                  }}
                </v-list-item-subtitle>

                <template
                  v-if="isAdmin && participant.user.id !== currentUserId"
                  #append
                >
                  <v-menu location="start" z-index="9999">
                    <template #activator="{ props }">
                      <v-btn icon size="small" variant="text" v-bind="props">
                        <v-icon>mdi-dots-vertical</v-icon>
                      </v-btn>
                    </template>
                    <v-list class="pa-1" density="compact">
                      <v-list-item
                        v-if="!participant.is_admin"
                        @click="$emit('makeAdmin', participant.user.id)"
                      >
                        <template #prepend>
                          <v-icon color="primary" size="18"
                            >mdi-shield-account</v-icon
                          >
                        </template>
                        <v-list-item-title>{{
                          $t("chat.info.makeAdmin")
                        }}</v-list-item-title>
                      </v-list-item>
                      <v-list-item
                        v-else
                        @click="$emit('removeAdmin', participant.user.id)"
                      >
                        <template #prepend>
                          <v-icon color="warning" size="18"
                            >mdi-shield-off</v-icon
                          >
                        </template>
                        <v-list-item-title>{{
                          $t("chat.info.removeAdmin")
                        }}</v-list-item-title>
                      </v-list-item>

                      <v-list-item
                        @click="toggleMemberMessaging(participant.user.id)"
                      >
                        <template #prepend>
                          <v-icon
                            :color="
                              participant.can_send_messages
                                ? 'error'
                                : 'success'
                            "
                            size="18"
                          >
                            {{
                              participant.can_send_messages
                                ? "mdi-message-off"
                                : "mdi-message-text"
                            }}
                          </v-icon>
                        </template>
                        <v-list-item-title>{{
                          participant.can_send_messages
                            ? $t("chat.info.muteMember") || "كتم العضو"
                            : $t("chat.info.unmuteMember") || "إلغاء كتم العضو"
                        }}</v-list-item-title>
                      </v-list-item>

                      <v-list-item
                        class="text-error"
                        @click="$emit('removeMember', participant.user.id)"
                      >
                        <template #prepend>
                          <v-icon color="error" size="18"
                            >mdi-account-remove</v-icon
                          >
                        </template>
                        <v-list-item-title>{{
                          $t("chat.info.removeMember")
                        }}</v-list-item-title>
                      </v-list-item>
                    </v-list>
                  </v-menu>
                </template>
              </v-list-item>
              <v-divider class="mx-4 divider-light" />
            </template>
          </v-list>
        </div>
      </v-card-text>

      <!-- Footer Actions -->
      <v-card-actions class="pa-4 border-t">
        <v-btn
          block
          color="error"
          prepend-icon="mdi-exit-run"
          rounded="xl"
          variant="tonal"
          @click="$emit('leaveGroup')"
        >
          {{ $t("chat.leaveGroup") }}
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { computed, ref, watch } from "vue";
import { useI18n } from "vue-i18n";
import { useDisplay } from "vuetify";
import { chatService } from "@/services/chatService";
import { useChatStore } from "@/store/chat";

const props = defineProps({
  modelValue: Boolean,
  group: {
    type: Object,
    default: null,
  },
  currentUserId: {
    type: Number,
    default: null,
  },
});

const emit = defineEmits([
  "update:modelValue",
  "addMembers",
  "removeMember",
  "makeAdmin",
  "removeAdmin",
  "leaveGroup",
  "updated",
]);

const { t, locale } = useI18n();
const { xs } = useDisplay();
const chatStore = useChatStore();

const dialog = computed({
  get: () => props.modelValue,
  set: (val) => emit("update:modelValue", val),
});

const imageInput = ref(null);
const isEditing = ref(false);
const editName = ref("");
const saving = ref(false);

// هل المستخدم الحالي مشرف
const isAdmin = computed(() => props.group?.current_user_is_admin || false);

// ترتيب الأعضاء: المشرفون أولاً
const sortedParticipants = computed(() => {
  if (!props.group?.participants_data) return [];
  return [...props.group.participants_data]
    .filter((p) => p && p.user)
    .sort((a, b) => {
      if (a.is_admin && !b.is_admin) return -1;
      if (!a.is_admin && b.is_admin) return 1;
      return 0;
    });
});

function formatDate(date) {
  if (!date) return "";
  return new Date(date).toLocaleDateString(locale.value, {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

function startEditing() {
  editName.value = props.group?.name || "";
  isEditing.value = true;
}

function cancelEdit() {
  isEditing.value = false;
  editName.value = "";
}

async function saveChanges() {
  if (!editName.value.trim()) return;

  saving.value = true;
  try {
    await chatService.updateGroup(props.group.id, {
      name: editName.value.trim(),
    });
    emit("updated");
    isEditing.value = false;
  } catch (error) {
    console.error("Error updating group:", error);
  } finally {
    saving.value = false;
  }
}

async function toggleReadOnly() {
  if (!props.group) return;
  try {
    await chatStore.toggleReadOnly(props.group.id);
    emit("updated");
  } catch (error) {
    console.error("Error toggling read-only:", error);
  }
}

async function toggleMemberMessaging(userId) {
  if (!props.group) return;
  try {
    await chatStore.toggleMemberMessaging(props.group.id, userId);
    emit("updated");
  } catch (error) {
    console.error("Error toggling member messaging:", error);
  }
}

function triggerImageUpload() {
  imageInput.value?.click();
}

async function handleImageChange(event) {
  const file = event.target.files?.[0];
  if (!file) return;

  saving.value = true;
  try {
    await chatService.updateGroup(props.group.id, { group_picture: file });
    emit("updated");
  } catch (error) {
    console.error("Error updating group picture:", error);
  } finally {
    saving.value = false;
    // Reset input
    if (imageInput.value) imageInput.value.value = "";
  }
}

// Reset editing state when dialog closes
watch(dialog, (val) => {
  if (!val) {
    isEditing.value = false;
    editName.value = "";
  }
});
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

.group-avatar {
  border: 4px solid white;
  transition: all 0.3s ease;
}

.group-avatar.on-hover {
  transform: scale(1.05);
}

.avatar-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
}

.cursor-pointer {
  cursor: pointer;
}

.status-dot {
  position: absolute;
  bottom: 2px;
  right: 2px;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: #22c55e;
  border: 2px solid white;
}

.members-section {
  max-height: 300px;
  overflow-y: auto;
}

/* Lighter dividers */
.divider-light {
  border-color: rgba(59, 130, 246, 0.15) !important;
  opacity: 0.6;
}
</style>
