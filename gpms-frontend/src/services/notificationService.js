import api from './api'

export const notificationService = {
  getNotifications () {
    return api.get('/projects/notifications/')
  },

  markAsRead (notificationId) {
    return api.post(`/projects/notifications/${notificationId}/read/`)
  },

  markAllAsRead () {
    return api.post('/projects/notifications/read-all/')
  },
}
