/**
 * Auth Store - User authentication state management
 */

import { defineStore } from "pinia";
import api from "@/services/api";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    user: JSON.parse(localStorage.getItem("user")) || null,
    token: localStorage.getItem("token") || null,
    isLoading: false,
    error: null,
  }),

  getters: {
    isAuthenticated: (state) => !!state.token,
    isAdmin: (state) =>
      state.user?.role === "admin" || state.user?.is_superuser,
    isModerator: (state) => ["admin", "moderator"].includes(state.user?.role),
    fullName: (state) => {
      if (!state.user) {
        return "";
      }
      return (
        `${state.user.first_name || ""} ${state.user.last_name || ""}`.trim() ||
        state.user.username
      );
    },
    avatarUrl: (state) => state.user?.profile_picture || null,
  },

  actions: {
    /**
     * تهيئة الجلسة التلقائية واسترداد التوكن من السيرفر
     */
    async initializeSession() {
      this.isLoading = true;
      this.error = null;
      try {
        if (!this.token) throw new Error("No token");
        const response = await api.get("/auth/profile/");
        const user = response.data;
        this.setAuth(user, this.token);
        return { user, token: this.token };
      } catch (error) {
        console.error("Session auto-login failed:", error);
        // Fallback for local development if cached auth exists
        if (this.token && this.user) {
          return { user: this.user, token: this.token };
        }
        throw error;
      } finally {
        this.isLoading = false;
      }
    },

    /**
     * تسجيل الدخول
     */
    async login(credentials) {
      this.isLoading = true;
      this.error = null;
      try {
        const response = await api.get("/auth/login/", credentials);
        const user = response.data;
        this.setAuth(data.user, data.token);
        return data;
      } catch (error) {
        this.error = error.response?.data?.error || "فشل تسجيل الدخول";
        throw error;
      } finally {
        this.isLoading = false;
      }
    },

    /**
     * التسجيل
     */
    async register(userData) {
      this.isLoading = true;
      this.error = null;
      try {
        const data = await authService.register(userData);
        this.setAuth(data.user, data.token);
        return data;
      } catch (error) {
        this.error = error.response?.data?.error || "فشل التسجيل";
        throw error;
      } finally {
        this.isLoading = false;
      }
    },

    /**
     * تسجيل الخروج
     */
    async logout() {
      try {
        // قطع اتصال الويب سوكيت العالمي إجبارياً عند تسجيل الخروج
        try {
          const { useNotificationWebSocket } = await import(
            "@/composables/useWebSocket"
          );
          const notificationWs = useNotificationWebSocket();
          if (notificationWs && notificationWs.forceDisconnect) {
            notificationWs.forceDisconnect();
          }

          const { useNotificationStore } = await import(
            "@/store/notificationStore"
          );
          useNotificationStore().reset();
        } catch (wsError) {
          console.error("Error disconnecting WS during logout:", wsError);
        }

        await authService.logout();
      } catch (error) {
        console.error("Logout error:", error);
      } finally {
        this.clearAuth();
      }
    },

    /**
     * تحديث الملف الشخصي
     */
    async updateProfile(data) {
      this.isLoading = true;
      try {
        const updatedUser = await authService.updateProfile(data);
        this.user = updatedUser;
        localStorage.setItem("user", JSON.stringify(updatedUser));
        return updatedUser;
      } catch (error) {
        this.error = error.response?.data?.error || "فشل التحديث";
        throw error;
      } finally {
        this.isLoading = false;
      }
    },

    /**
     * تعيين بيانات المصادقة
     */
    setAuth(user, token) {
      this.user = user;
      this.token = token;
      localStorage.setItem("user", JSON.stringify(user));
      localStorage.setItem("token", token);
    },

    /**
     * مسح بيانات المصادقة
     */
    clearAuth() {
      this.user = null;
      this.token = null;
      localStorage.removeItem("user");
      localStorage.removeItem("token");
    },

    /**
     * تحميل الملف الشخصي من السيرفر
     */ 
    async fetchProfile() {
      try {
        const user = await authService.getProfile();
        this.user = user;
        localStorage.setItem("user", JSON.stringify(user));
        return user;
      } catch (error) {
        if (error.response?.status === 401) {
          this.clearAuth();
        }
        throw error;
      }
    },
  },
});
