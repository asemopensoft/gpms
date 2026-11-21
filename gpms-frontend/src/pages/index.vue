<template>
  <!-- Added by yousef -->
  <Home profileRouter="StudentProfile">
    <template v-slot:menu>
      
      <InstitutionSwitcher />
    </template>
  </Home>
</template>
<script setup>
import { state } from "@/store/state";
</script>

<script>
import shared from "external-components";
import connectWebSocket from "@/utils/notifications";
import { useNotificationStore } from "@/store/notificationStore";
export default {
  data() {
    return {
      image2: new URL("@/assets/logo.png", import.meta.url).href,

      url: "user-manager/logout/",
      profile: undefined,
      Websocket: null,
      tab: {},
    };
  },
  components: { Home: shared.Home },
  mounted() {
    // GPMS لا يستخدم WebSocket حالياً؛ يتم الاكتفاء بجلب إشعارات النظام عبر REST API
    const notificationStore = useNotificationStore();
    notificationStore.fetchSystemNotifications();
  },

  async created() {
    await this.getDataGeneralizations();
    await this.getDataRegulation();
    await this.getunreadNotificationsCount();
  },

  methods: {
    confirmLogout() {
      this.dialog = true;
    },
    async logout() {
      await this.$axios.post(this.url).then((e) => {
        this.Websocket?.close();
        this.$institution.clearInstitution();
        shared.logOut();
      });
    },
    moveToNex(screen) {
      this.$navigateTo({
        name: screen,
        blank: false,
      });
    },
    async getDataGeneralizations() {
      try {
        state.unread_generalization = [];
      } catch (error) {
        console.error("Error fetching group generalizations:", error);
      }
    },
    async getDataRegulation() {
      try {
        state.unread_regulations = [];
      } catch (error) {
        console.error("Error fetching group regulations:", error);
      }
    },
    getunreadNotificationsCount() {
      var generalization_count = state.unread_generalization?.length;
      var occation_count = state.unread_regulations?.length;
      state.notifications_count = generalization_count + occation_count;
      return state.notifications_count;
    },
  },
};
</script>
<style scoped>
.custom-menu-card {
  width: 400px;
  max-height: 500px;
  overflow-y: auto;
}
.custom-menu-card2 {
  width: 250px;
  max-height: 500px;
  overflow-y: auto;
}
.custom-menu-list {
  padding: 12px;
}
.custom-menu-list .v-list-item {
  min-height: 64px;
  padding: 8px 16px;
}
</style>
