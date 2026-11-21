<template>
  <v-dialog v-model="isOpen" max-width="500" persistent>
    <v-card class="settings-dialog rounded-xl">
      <!-- الهيدر -->
      <v-card-title class="d-flex align-center justify-space-between pa-4 border-b bg-surface">
        <div class="d-flex align-center gap-2">
          <v-icon color="primary">mdi-cog-outline</v-icon>
          <span class="text-h6 font-weight-bold">{{ $t("chat.settings.title") || "الإعدادات" }}</span>
        </div>
        <v-btn icon size="small" variant="text" @click="close">
          <v-icon>mdi-close</v-icon>
        </v-btn>
      </v-card-title>

      <!-- المحتوى (قائمة الإعدادات / المستخدمين المحظورين) -->
      <v-card-text class="pa-0">
        <!-- قسم المحظورين -->
        <v-list lines="two" bg-color="transparent" class="py-2">
          <v-list-subheader class="font-weight-bold text-primary px-4 text-subtitle-2">
            {{ $t("chat.settings.blockedUsers") || "المستخدمين المحظورين" }}
          </v-list-subheader>

          <!-- حالة التحميل -->
          <div v-if="loading" class="d-flex justify-center pa-4">
            <v-progress-circular indeterminate color="primary"></v-progress-circular>
          </div>

          <!-- لا يوجد محظورين -->
          <div v-else-if="blockedUsers.length === 0" class="text-center pa-6 text-disabled">
            <v-icon size="48" class="mb-2 opacity-50">mdi-account-cancel-outline</v-icon>
            <div>{{ $t("chat.settings.noBlockedUsers") || "لا يوجد مستخدمين محظورين" }}</div>
          </div>

          <!-- قائمة المحظورين -->
          <v-list-item v-for="user in blockedUsers" :key="user.id" class="px-4 hover-bg">
            <template #prepend>
              <v-avatar color="grey-lighten-2" size="40">
                <span class="text-body-1 font-weight-bold text-grey-darken-2">
                  {{ user.first_name?.[0] || user.username?.[0] || "?" }}
                </span>
              </v-avatar>
            </template>
            <v-list-item-title class="font-weight-medium">
              {{ user.first_name ? user.first_name + ' ' + (user.last_name || '') : user.username }}
            </v-list-item-title>
            <v-list-item-subtitle class="text-caption">
              @{{ user.username }}
            </v-list-item-subtitle>
            <template #append>
              <v-btn
                color="error"
                variant="outlined"
                size="small"
                rounded="pill"
                class="text-none px-4"
                :loading="unblockingId === user.id"
                @click="unblock(user.id)"
              >
                {{ $t("chat.settings.unblock") || "إلغاء الحظر" }}
              </v-btn>
            </template>
          </v-list-item>
        </v-list>
      </v-card-text>

      <!-- الفوتر -->
      <v-card-actions class="pa-4 border-t bg-surface-light">
        <v-spacer></v-spacer>
        <v-btn color="grey-darken-1" variant="text" @click="close">
          {{ $t("noteBookGrade.close") || "إغلاق" }}
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { ref, watch, computed } from "vue";
import chatService from "@/services/chatService";
import { useChatStore } from "@/store/chat"

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["update:modelValue"]);

const isOpen = computed({
  get: () => props.modelValue,
  set: (val) => emit("update:modelValue", val),
});

const loading = ref(false);
const unblockingId = ref(null);
const blockedUsers = ref([]);

// مراقبة فتح الديلوق لجلب البيانات
watch(isOpen, async (newVal) => {
  if (newVal) {
    await fetchBlockedUsers();
  }
});

// جلب المستخدمين المحظورين
async function fetchBlockedUsers() {
  loading.value = true;
  try {
    const data = await chatService.getBlockedUsers();
    blockedUsers.value = data || [];
  } catch (error) {
    console.error("Failed to fetch blocked users:", error);
  } finally {
    loading.value = false;
  }
}

// إلغاء الحظر
async function unblock(userId) {
  unblockingId.value = userId;
  try {
    await chatService.unblockUser(userId);
    // إزالة المستخدم من القائمة محلياً
    blockedUsers.value = blockedUsers.value.filter((u) => u.id !== userId);

    const chatStore = useChatStore();
    await chatStore.fetchChats()
  } catch (error) {
    console.error("Failed to unblock user:", error);
  } finally {
    unblockingId.value = null;
  }
}

// إغلاق الديلوق
function close() {
  isOpen.value = false;
}
</script>

<style scoped>
.settings-dialog {
  overflow: hidden;
}

.hover-bg {
  transition: background-color 0.2s;
}

.hover-bg:hover {
  background-color: rgba(var(--v-theme-on-surface), 0.03);
}
</style>
