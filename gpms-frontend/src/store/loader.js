import { defineStore } from 'pinia'

export const useLoaderStore = defineStore('loader', {
  state: () => ({
    isLoading: false,
    loadingText: 'جاري التحميل...',
  }),
  actions: {
    show (text = 'جاري التحميل...') {
      this.loadingText = text
      this.isLoading = true
    },
    hide () {
      this.isLoading = false
    },
  },
})
