import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useConfirmStore = defineStore('systemConfirm', () => {
  const isOpen = ref(false)
  const title = ref('')
  const message = ref('')
  const confirmText = ref('تاكيد')
  const cancelText = ref('الغاء')
  const resolvePromise = ref(null)

  function showConfirm ({
    title: t = 'تأكيد العملية',
    message: m = 'هل أنت متأكد من القيام بهذا الإجراء؟',
    confirmText: ct = 'تأكيد',
    cancelText: cxt = 'إلغاء'
  }) {
    title.value = t
    message.value = m
    confirmText.value = ct
    cancelText.value = cxt
    isOpen.value = true

    return new Promise((resolve) => {
      resolvePromise.value = resolve
    })
  }

  function confirm () {
    isOpen.value = false
    if (resolvePromise.value) {
      resolvePromise.value(true)
    }
  }

  function cancel () {
    isOpen.value = false
    if (resolvePromise.value) {
      resolvePromise.value(false)
    }
  }

  return {
    isOpen,
    title,
    message,
    confirmText,
    cancelText,
    showConfirm,
    confirm,
    cancel
  }
})
