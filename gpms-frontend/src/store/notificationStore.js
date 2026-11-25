import { defineStore } from "pinia";
import { systemNotificationService } from "@/services/systemNotificationService";

export const useNotificationStore = defineStore("notification", {
  state: () => ({
    notifications: [],
    systemNotifications: [],
    activeAnnouncement: null,
    loading: false,
    error: null,
  }),

  getters: {
    unreadCount: (state) =>
      state.notifications.filter((n) => !n.is_read).length,
  },

  actions: {
    async fetchSystemNotifications() {
      this.loading = true;
      this.error = null;
      try {
        const data = await systemNotificationService.getNotifications();
        this.systemNotifications = Array.isArray(data)
          ? data
          : data?.results || [];
      } catch (error) {
        this.error = error?.message || "Failed to fetch system notifications";
        this.systemNotifications = [];
      } finally {
        this.loading = false;
      }
    },

    clearActiveAnnouncement() {
      this.activeAnnouncement = null;
    },

    reset() {
      this.notifications = [];
      this.systemNotifications = [];
      this.activeAnnouncement = null;
      this.loading = false;
      this.error = null;
    },
  },
});
