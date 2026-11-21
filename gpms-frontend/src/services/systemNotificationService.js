import shared from "external-components";
const api = shared.api;

export const systemNotificationService = {
  // جلب الإشعارات المركزية للمستخدم
  async getNotifications() {
    const response = await api.get("/chat/system-notifications/");
    return response.data.results || response.data;
  },

  // تعليم الإشعار كمقروء
  async markAsRead(id) {
    const response = await api.post(
      `/chat/system-notifications/${id}/mark-read/`
    );
    return response.data;
  },
};
