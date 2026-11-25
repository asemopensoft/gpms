<template>
  <div class="notifications-inbox-view gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.notifications.title')"
      :description="$t('gpms.notifications.description')"
      icon="mdi-bell-outline"
      show-refresh
      :loading="loading"
      @refresh="fetchNotifications"
    >
      <template #actions>
        <v-btn
          v-if="unreadCount > 0"
          color="primary"
          variant="tonal"
          prepend-icon="mdi-check-all"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          :loading="actionLoading"
          @click="markAllRead"
        >
          {{ $t('gpms.notifications.markAllReadBtn') }} ({{ unreadCount }})
        </v-btn>
      </template>

      <v-row dense align="center">
        <v-col cols="12" sm="4">
          <v-btn-toggle
            v-model="readFilter"
            mandatory
            color="primary"
            variant="outlined"
            density="compact"
            rounded="lg"
          >
            <v-btn value="all" size="small">
              {{ $t('gpms.common.all') }} ({{ notifications.length }})
            </v-btn>
            <v-btn value="unread" size="small">
              {{ $t('gpms.notifications.unreadOnly') }} ({{ unreadCount }})
            </v-btn>
          </v-btn-toggle>
        </v-col>
        <v-col cols="12" sm="8">
          <v-chip-group v-model="categoryFilter" mandatory column selected-class="text-primary">
            <v-chip value="all" size="small" variant="tonal" label class="font-weight-bold">
              {{ $t('gpms.common.all') }}
            </v-chip>
            <v-chip
              v-for="cat in categories"
              :key="cat"
              :value="cat"
              size="small"
              variant="tonal"
              label
              class="font-weight-medium"
            >
              <v-icon start size="14">{{ getCategoryIcon(cat) }}</v-icon>
              {{ $t(`gpms.notifications.categories.${cat}`) }}
            </v-chip>
          </v-chip-group>
        </v-col>
      </v-row>
    </GPMSPageHeader>

    <GPMSErrorState
      v-if="loadError"
      :title="$t('gpms.notifications.fetchError')"
      :loading="loading"
      @retry="fetchNotifications"
    />

    <v-row v-else-if="loading && notifications.length === 0">
      <v-col v-for="i in 4" :key="i" cols="12">
        <v-skeleton-loader type="list-item-two-line" class="rounded-lg border" />
      </v-col>
    </v-row>

    <v-card v-else-if="filteredNotifications.length === 0" class="gpms-card pa-10 text-center" elevation="0">
      <v-avatar color="surface-variant" size="72" class="mb-3">
        <v-icon size="36" color="primary">mdi-bell-check-outline</v-icon>
      </v-avatar>
      <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.notifications.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.notifications.emptySubtitle') }}</p>
    </v-card>

    <div v-else class="d-flex flex-column ga-3">
      <v-card
        v-for="item in filteredNotifications"
        :key="item.id"
        class="gpms-card gpms-card--interactive pa-4"
        :class="{ 'notification-card--unread': !item.is_read }"
        elevation="0"
        tabindex="0"
        role="button"
        @click="openNotification(item)"
        @keydown.enter.prevent="openNotification(item)"
      >
        <div class="d-flex align-start ga-3">
          <v-avatar :color="getSeverityColor(item.severity)" variant="tonal" rounded="lg" size="42" class="flex-shrink-0">
            <v-icon size="20" :color="getSeverityColor(item.severity)">
              {{ getCategoryIcon(item.category) }}
            </v-icon>
          </v-avatar>

          <div class="flex-grow-1 min-w-0">
            <div class="gpms-card-header mb-1">
              <div class="d-flex align-center flex-wrap ga-2 min-w-0">
                <span class="text-subtitle-2 font-weight-bold text-on-surface">
                  {{ pickLocalized(item, 'title', $i18n.locale) }}
                </span>
                <v-chip
                  v-if="!item.is_read"
                  size="x-small"
                  color="primary"
                  variant="flat"
                  label
                  class="font-weight-bold"
                >
                  {{ $t('gpms.notifications.newBadge') }}
                </v-chip>
                <v-chip
                  size="x-small"
                  :color="getSeverityColor(item.severity)"
                  variant="tonal"
                  label
                  class="font-weight-medium"
                >
                  {{ getCategoryLabel(item.category) }}
                </v-chip>
              </div>
              <span class="text-caption text-medium-emphasis gpms-date">
                {{ formatStandardDateTime(item.created_at) }}
              </span>
            </div>

            <p class="text-body-2 text-medium-emphasis mb-2">
              {{ pickLocalized(item, 'body', $i18n.locale) }}
            </p>

            <div class="d-flex align-center justify-space-between flex-wrap ga-2">
              <span v-if="item.action_route && hasRoute(item.action_route)" class="text-caption font-weight-bold text-primary">
                <v-icon size="14" class="me-1">mdi-arrow-top-right</v-icon>
                {{ $t('gpms.notifications.openScreenHint') }}
              </span>
              <span v-else />

              <v-btn
                v-if="!item.is_read"
                size="x-small"
                variant="tonal"
                color="primary"
                rounded="lg"
                prepend-icon="mdi-check"
                class="font-weight-bold"
                @click.stop="markRead(item)"
              >
                {{ $t('gpms.notifications.markReadBtn') }}
              </v-btn>
            </div>
          </div>
        </div>
      </v-card>
    </div>
  </div>
</template>

<script>
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import { formatStandardDateTime, notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  name: "NotificationsInboxView",
  components: { GPMSErrorState, GPMSPageHeader },
  data() {
    return {
      loading: false,
      actionLoading: false,
      loadError: false,
      notifications: [],
      readFilter: "all",
      categoryFilter: "all",
      categories: ["team", "proposal", "roadmap", "defense", "grading", "meeting", "system"],
    };
  },
  computed: {
    unreadCount() {
      return (this.notifications || []).filter((n) => !n.is_read).length;
    },
    filteredNotifications() {
      return (this.notifications || []).filter((n) => {
        if (this.readFilter === "unread" && n.is_read) return false;
        if (this.categoryFilter !== "all" && n.category !== this.categoryFilter) return false;
        return true;
      });
    },
  },
  mounted() {
    this.fetchNotifications();
  },
  methods: {
    pickLocalized,
    formatStandardDateTime,
    hasRoute(routeName) {
      return !!(routeName && this.$router && this.$router.hasRoute(routeName));
    },
    getCategoryIcon(cat) {
      const map = {
        team: "mdi-account-group-outline",
        proposal: "mdi-file-document-outline",
        roadmap: "mdi-timeline-clock-outline",
        defense: "mdi-account-tie-voice",
        grading: "mdi-medal-outline",
        meeting: "mdi-calendar-account",
        system: "mdi-bell-outline",
      };
      return map[cat] || "mdi-bell-outline";
    },
    getCategoryLabel(cat) {
      const key = `gpms.notifications.categories.${cat}`;
      const translated = this.$t(key);
      return translated !== key ? translated : cat || this.$t("gpms.notifications.categories.system");
    },
    getSeverityColor(severity) {
      const map = {
        info: "info",
        success: "success",
        warning: "warning",
        error: "error",
      };
      return map[severity] || "primary";
    },
    async fetchNotifications() {
      this.loading = true;
      this.loadError = false;
      try {
        const res = await shared.api.get("gpms/notification/");
        const items = res?.data?.data || res?.data?.results || res?.data || [];
        this.notifications = Array.isArray(items) ? items : [];
      } catch (err) {
        console.error("Failed to load notifications", err);
        this.loadError = true;
      } finally {
        this.loading = false;
      }
    },
    async markRead(item) {
      if (!item || item.is_read) return;
      try {
        await shared.api.post(`gpms/notification/${item.id}/mark-read/`, {});
        item.is_read = true;
      } catch (err) {
        console.error("Failed to mark notification read", err);
        notifyToast(this.$t("gpms.common.saveError"), "error");
      }
    },
    async markAllRead() {
      this.actionLoading = true;
      try {
        await shared.api.post("gpms/notification/mark-all-read/", {});
        this.notifications = this.notifications.map((n) => ({ ...n, is_read: true }));
        notifyToast(this.$t("gpms.notifications.markAllReadSuccess"), "success");
      } catch (err) {
        console.error("Failed to mark all notifications read", err);
        notifyToast(this.$t("gpms.common.saveError"), "error");
      } finally {
        this.actionLoading = false;
      }
    },
    async openNotification(item) {
      if (!item.is_read) {
        await this.markRead(item);
      }
      if (item.action_route && this.hasRoute(item.action_route)) {
        this.$router.push({ name: item.action_route });
      }
    },
  },
};
</script>

<style scoped>
.min-w-0 {
  min-width: 0;
}

.notification-card--unread {
  background-color: rgba(var(--v-theme-primary), 0.04);
}
</style>
