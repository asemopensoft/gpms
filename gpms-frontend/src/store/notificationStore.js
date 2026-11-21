import { watch } from "vue";
import { defineStore } from "pinia";
import { useNotificationWebSocket } from "@/composables/useWebSocket";
import { notificationService } from "@/services/notificationService";
import { useChatStore } from "./chat";

export const useNotificationStore = defineStore("notification", {
  state: () => ({
    notifications: [],
    systemNotifications: [],
    activeAnnouncement: null,
    loading: false,
    error: null,
    _isConnected: false,
  }),

  getters: {
    unreadCount: (state) =>
      state.notifications.filter((n) => !n.is_read).length,
    isConnected: (state) => state._isConnected,
  },

  actions: {
    async requestPermission() {
      if (!("Notification" in window)) {
        return false;
      }

      if (Notification.permission === "granted") {
        return true;
      }

      if (Notification.permission !== "denied") {
        const permission = await Notification.requestPermission();
        return permission === "granted";
      }

      return false;
    },

    initWebSocket() {
      if (this._wsInitialized) {
        return;
      }

      // طلب إذن الإشعارات عند بدء الاتصال
      this.requestPermission();

      const { connect, on, isConnected } = useNotificationWebSocket();
      const chatStore = useChatStore();

      // تحديث حالة الاتصال في الستور
      watch(
        isConnected,
        (val) => {
          this._isConnected = val;
        },
        { immediate: true }
      );

      if (!isConnected.value) {
        connect();
      }

      // 1. استلاف الإشعارات العادية (المشاريع/المهام)
      on("project_notification", (data) => {
        if (data.notification) {
          this.notifications.unshift(data.notification);
          this.playNotificationSound();
        }
      });

      // 2. استلام الرسائل الجديدة عالمياً (حتى لو المستخدم في صفحة أخرى)
      on("chat_message_notification", (data) => {
        if (data.message) {
          // تمرير الرسالة لستور المحادثات لمعالجتها (تحديث العدادات والصوت)
          chatStore.addIncomingMessage(data.message);
        }
      });

      // 6. استلام تذكيرات الملاحظات
      on("note_reminder", (data) => {
        try {
          import("@/store/toastStore")
            .then(({ useToastStore }) => {
              const toastStore = useToastStore();
              toastStore.showInteractive({
                title: "تذكير بملاحظة 📝",
                text: `${data.title} - ${new Date(
                  data.due_date
                ).toLocaleString()}`,
                color: data.is_urgent ? "error" : "info",
              });
            })
            .catch(() => {});
        } catch (err) {
          console.error(err);
        }
        this.playNotificationSound();
      });

      // 7. تحديث حالة الاتصال للمستخدمين
      on("user_status_update", (data) => {
        chatStore.updateUserStatus(data.user_id, data.is_online);
      });

      // 8. تحديث الملف الشخصي للمستخدمين
      on("user_profile_updated", (data) => {
        chatStore.updateUser(data);
      });

      // 9. إشعارات المجموعة
      on("group_notification", (data) => {
        chatStore.handleGroupNotification(data);
      });

      // 10. تحديث التفاعلات صامتاً
      on("reaction_update", (data) => {
        chatStore.updateReaction(data);
      });

      // 11. تغيير صلاحيات الإرسال في المجموعات
      on("messaging_status_changed", (data) => {
        chatStore.handleGroupNotification({
          notification_type: "messaging_status_changed",
          chat_id: data.chat_id,
          data: data,
        });
      });

      // 12. تعديل الرسالة
      on("message_edited", (data) => {
        const message = chatStore.messages.find(
          (m) => m.id === data.message_id
        );
        if (message) {
          message.content = data.new_content;
          message.updated_at = data.updated_at;
        }
      });

      // 13. إشعارات التفاعلات المرئية
      on("reaction_notification", (data) => {
        const verb = data.action === "updated" ? "غيّر تفاعله إلى" : "تفاعل بـ";
        const msg = `${data.reactor_name} ${verb} ${data.emoji} على رسالتك`;

        try {
          import("@/store/toastStore")
            .then(({ useToastStore }) => {
              const toastStore = useToastStore();
              toastStore.showInteractive({
                title: "تفاعل جديد",
                text: msg,
                avatar: data.reactor_avatar,
              });
            })
            .catch(() => {});
        } catch (err) {
          console.error(err);
        }

        const desktopEnabled =
          localStorage.getItem("notification_desktop") !== "false";
        if (desktopEnabled && Notification.permission === "granted") {
          const getLocalAvatar = (name) => {
            const initial = (name || "?").charAt(0).toUpperCase();
            const colors = [
              "#00a884",
              "#128c7e",
              "#075e54",
              "#34b7f1",
              "#25d366",
            ];
            const color = name
              ? colors[name.length % colors.length]
              : "#00a884";
            const canvas = document.createElement("canvas");
            canvas.width = 128;
            canvas.height = 128;
            const ctx = canvas.getContext("2d");
            ctx.fillStyle = color;
            ctx.fillRect(0, 0, 128, 128);
            ctx.fillStyle = "white";
            ctx.font = "bold 64px Arial";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(initial, 64, 64);
            return canvas.toDataURL("image/png");
          };

          let iconUrl = "";
          if (data.reactor_avatar) {
            iconUrl = data.reactor_avatar.startsWith("http")
              ? data.reactor_avatar
              : window.location.origin + data.reactor_avatar;
          } else {
            iconUrl = getLocalAvatar(data.reactor_name);
          }

          new Notification("تفاعل جديد", {
            body: msg,
            icon: iconUrl,
            badge: iconUrl,
            tag: `reaction-${data.message_id}`,
          });
        }
      });

      // 14. استلام إشعارات الوسيط المركزي (Core Notification Broker)
      on("dynamic_notification", (data) => {
        const payload = data.payload || data;
        console.log(" Global WS: dynamic_notification received", payload);

        // إضافته للقائمة
        let currentList = this.systemNotifications;
        if (!Array.isArray(this.currentList)) {
          this.systemNotifications = [];
        }
        this.systemNotifications.unshift(payload, ...currentList);

        // تحديد طريقة العرض بناءً على نوع الحدث
        if (
          payload.event_type === "news" ||
          payload.event_type === "announcement"
        ) {
          // عرض نافذة منبثقة كبيرة للأخبار والتعاميم
          this.activeAnnouncement = payload;
          this.playNotificationSound();
        } else {
          // عرض إشعار جانبي (Toast) للإشعارات العادية أو التنبيهات
          try {
            import("@/store/toastStore")
              .then(({ useToastStore }) => {
                const toastStore = useToastStore();
                toastStore.showInteractive({
                  title: payload.title,
                  text: payload.message,
                  color:
                    payload.priority === "high"
                      ? "error"
                      : payload.event_type === "success"
                      ? "success"
                      : "info",
                });
              })
              .catch(() => {});
          } catch (err) {
            console.error(err);
          }
          if (payload.priority !== "low") {
            this.playNotificationSound();
          }
        }
      });
      this._wsInitialized = true;
    },

    async fetchSystemNotifications() {
      try {
        const { systemNotificationService } = await import(
          "@/services/systemNotificationService"
        );
        const data = await systemNotificationService.getNotifications();
        this.systemNotifications = Array.isArray(data)
          ? data
          : data.results || [];
      } catch (error) {
        console.error("Failed to fetch system notifications:", error);
        this.systemNotifications = [];
      }
    },

    clearActiveAnnouncement() {
      this.activeAnnouncement = null;
    },

    async playNotificationSound() {
      try {
        const selectedTone =
          localStorage.getItem("notification_sound_tone") || "iphone";

        if (selectedTone === "custom") {
          try {
            const { audioStorage } = await import("@/utils/audioStorage");
            const blob = await audioStorage.getSound("custom_message_sound");
            if (blob) {
              const url = URL.createObjectURL(blob);
              const audio = new Audio(url);
              audio.volume = 1.0;
              audio.play().catch(async (e) => {
                console.error(
                  "Custom message sound play failed, using fallback:",
                  e
                );
                try {
                  const { audioSynthesizer } = await import(
                    "@/utils/audioSynthesizer"
                  );
                  audioSynthesizer.playMarimba();
                } catch (err) {
                  console.error("Synthesizer fallback failed:", err);
                }
              });
              return;
            }
          } catch (err) {
            console.error("Failed to load custom message tone:", err);
          }
        }

        let audioUrl = "/iphone.mp3?v=3";
        if (selectedTone === "note") audioUrl = "/note.mp3?v=3";
        else if (selectedTone === "ping") audioUrl = "/ping.mp3?v=3";
        const audio = new Audio(audioUrl);
        audio.volume = 1.0;
        audio.play().catch(async () => {
          try {
            const { audioSynthesizer } = await import(
              "@/utils/audioSynthesizer"
            );
            if (selectedTone === "ping") audioSynthesizer.playPing();
            else if (selectedTone === "note") audioSynthesizer.playNote();
            else audioSynthesizer.playMarimba();
          } catch (e) {
            console.error("Synthesizer fallback failed:", e);
          }
        });
      } catch {
        // ignore
      }
    },

    async fetchNotifications() {
      this.loading = true;
      this.error = null;
      try {
        const response = await notificationService.getNotifications();
        this.notifications = response.data;
      } catch (error) {
        this.error =
          error.response?.data?.error || "Failed to fetch notifications";
        throw error;
      } finally {
        this.loading = false;
      }
    },

    async markAsRead(notificationId) {
      try {
        await notificationService.markAsRead(notificationId);
        const notification = this.notifications.find(
          (n) => n.id === notificationId
        );
        if (notification) {
          notification.is_read = true;
        }
      } catch (error) {
        console.error("Failed to mark notification as read:", error);
      }
    },

    async markAllAsRead() {
      try {
        await notificationService.markAllAsRead();
        for (const n of this.notifications) {
          n.is_read = true;
        }
      } catch (error) {
        console.error("Failed to mark all notifications as read:", error);
      }
    },

    reset() {
      this._wsInitialized = false;
      this.notifications = [];
      this._isConnected = false;
    },
  },
});
