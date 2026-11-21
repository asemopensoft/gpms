<template>
  <div class="team-requests-inbox pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- Header -->
    <GPMSPageHeader
      :title="$t('gpms.requests.title')"
      :description="$t('gpms.requests.description')"
      icon="mdi-inbox-arrow-down"
    >
      <template #actions>
        <v-btn icon="mdi-refresh" :aria-label="$t('gpms.common.refreshData')" variant="tonal" rounded="lg" :loading="loading" @click="fetchData"></v-btn>
      </template>
      <!-- Main Tabs: Join vs Withdrawal -->
      <v-divider class="my-4"></v-divider>
      <v-tabs v-model="activeTab" color="warning" align-tabs="start">
        <v-tab value="join" class="font-weight-bold">
          <v-icon start>mdi-account-plus</v-icon>
          {{ $t('gpms.requests.joinTab') }}
          <v-chip size="x-small" color="primary" class="ms-2">{{ joinRequests.length }}</v-chip>
        </v-tab>
        <v-tab value="withdrawal" class="font-weight-bold">
          <v-icon start>mdi-account-minus</v-icon>
          {{ $t('gpms.requests.withdrawalTab') }}
          <v-chip size="x-small" color="error" class="ms-2">{{ withdrawalRequests.length }}</v-chip>
        </v-tab>
      </v-tabs>

      <!-- Status Filter Chips -->
      <div class="d-flex align-center ga-2 mt-4">
        <span class="text-caption font-weight-bold text-medium-emphasis me-2">{{ $t('gpms.requests.statusFilterLabel') }}</span>
        <v-chip-group v-model="selectedStatus" mandatory color="primary">
          <v-chip value="all" variant="tonal" class="font-weight-bold">{{ $t('gpms.common.all') }}</v-chip>
          <v-chip value="1" variant="tonal" color="warning" class="font-weight-bold">{{ $t('gpms.requests.pendingChip') }}</v-chip>
          <v-chip value="2" variant="tonal" color="success" class="font-weight-bold">{{ $t('gpms.requests.approvedChip') }}</v-chip>
          <v-chip value="3" variant="tonal" color="error" class="font-weight-bold">{{ $t('gpms.requests.rejectedChip') }}</v-chip>
        </v-chip-group>
      </div>
    </GPMSPageHeader>

    <!-- Loading Skeleton -->
    <v-row v-if="loading && currentList.length === 0">
      <v-col cols="12" md="6" v-for="i in 4" :key="i">
        <v-skeleton-loader type="article, actions" class="rounded-xl border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <!-- Empty State -->
    <v-card v-else-if="filteredList.length === 0" class="pa-12 text-center rounded-xl border bg-surface">
      <v-avatar color="warning" size="80" class="mb-4">
        <v-icon size="40" color="warning">mdi-inbox-outline</v-icon>
      </v-avatar>
      <h3 class="text-h6 font-weight-bold mb-2">{{ $t('gpms.requests.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis">{{ $t('gpms.requests.emptySubtitle') }}</p>
    </v-card>

    <!-- REQUESTS LIST (CARDS) -->
    <v-row v-else>
      <v-col cols="12" md="6" v-for="req in filteredList" :key="req.id">
        <v-card class="request-card rounded-xl border elevation-1 h-100 d-flex flex-column" hover>
          <!-- Card Header -->
          <div class="pa-4 pb-2 d-flex align-center justify-space-between border-b bg-surface-variant">
            <div class="d-flex align-center ga-2">
              <v-chip size="small" :color="activeTab === 'join' ? 'warning' : 'red-darken-2'" variant="flat" class="font-weight-bold">
                {{ activeTab === 'join' ? $t('gpms.requests.joinBadge', { id: req.id }) : $t('gpms.requests.withdrawalBadge', { id: req.id }) }}
              </v-chip>
              <span class="text-caption font-weight-bold text-medium-emphasis">
                {{ req.submitted_at ? req.submitted_at.split(' ')[0] : (req.created_at ? req.created_at.split(' ')[0] : '') }}
              </span>
            </div>

            <GPMSStatusBadge domain="request" :value="req.status" />
          </div>

          <!-- Card Content -->
          <v-card-text class="pa-4 flex-grow-1">
            <div class="d-flex align-start ga-3 mb-3">
              <v-avatar color="surface-variant" size="48">
                <v-icon color="primary" size="26">mdi-account-school</v-icon>
              </v-avatar>
              <div>
                <h4 class="text-subtitle-1 font-weight-bold text-on-surface mb-0">
                  {{ req.student_name || (activeTab === 'join' ? $t('gpms.requests.studentFallback', { id: req.fk_student_id }) : $t('gpms.requests.memberFallback', { id: req.fk_member })) }}
                </h4>
                <span class="text-caption text-medium-emphasis">
                  {{ $t('gpms.requests.targetTeam') }} <strong class="text-primary">{{ req.team_label || $t('gpms.requests.teamFallback', { id: req.fk_team }) }}</strong>
                </span>
              </div>
            </div>

            <!-- Statement / Reason -->
            <div class="pa-3 rounded-lg bg-surface border mb-3">
              <div class="text-caption font-weight-bold text-medium-emphasis mb-1">
                {{ activeTab === 'join' ? $t('gpms.requests.joinJustification') : $t('gpms.requests.withdrawalReason') }}
              </div>
              <p class="text-body-2 text-on-surface-variant mb-0">
                {{ req.reason || $t('gpms.requests.defaultReason') }}
              </p>
            </div>

            <!-- Decision reason if already decided -->
            <div v-if="req.decision_reason" class="pa-2 rounded bg-surface-variant text-caption text-medium-emphasis">
              <strong>{{ $t('gpms.requests.decisionNotes') }}</strong> {{ req.decision_reason }}
            </div>
          </v-card-text>

          <v-divider></v-divider>

          <!-- Card Actions -->
          <div class="pa-3 bg-surface d-flex align-center justify-end ga-2">
            <!-- If Pending: Show Action Buttons -->
            <template v-if="req.status === 1 && canDecideRequests">
              <v-btn
                color="error"
                variant="outlined"
                size="small"
                class="font-weight-bold rounded-lg"
                prepend-icon="mdi-close"
                @click="openRejectDialog(req)"
              >
                {{ $t('gpms.requests.rejectBtn') }}
              </v-btn>

              <v-btn
                color="success"
                variant="flat"
                size="small"
                class="font-weight-bold rounded-lg px-4"
                prepend-icon="mdi-check"
                :loading="actionLoading"
                @click="approveRequest(req)"
              >
                {{ $t('gpms.requests.approveBtn') }}
              </v-btn>
            </template>

            <!-- If Already Decided -->
            <span v-else class="text-caption text-medium-emphasis font-weight-bold">
              {{ $t('gpms.requests.decidedAt', { date: req.reviewed_at || $t('gpms.requests.previously') }) }}
            </span>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- REJECT REASON DIALOG -->
    <v-dialog v-model="rejectDialog" max-width="500">
      <v-card v-if="selectedRequest" class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="error" class="text-white px-4">
          <v-icon class="me-2">mdi-close-circle</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ $t('gpms.requests.rejectDialogTitle', { id: selectedRequest.id }) }}
          </v-toolbar-title>
        </v-toolbar>

        <v-card-text class="pa-6">
          <v-textarea
            v-model="rejectReason"
            :label="$t('gpms.requests.rejectReasonLabel')"
            variant="outlined"
            density="compact"
            rows="3"
            rounded="lg"
            :rules="[v => !!v || $t('gpms.requests.rejectReasonRule')]"
          ></v-textarea>
        </v-card-text>

        <v-divider></v-divider>
        <v-card-actions class="pa-4 bg-surface d-flex justify-end ga-2">
          <v-btn variant="plain" @click="rejectDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn
            color="error"
            variant="flat"
            class="font-weight-bold px-6"
            :loading="actionLoading"
            @click="submitRejectRequest"
          >
            {{ $t('gpms.requests.confirmRejectBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- NOTIFICATION SNACKBAR -->
    <v-snackbar v-model="snackbar.show" :color="snackbar.color" timeout="3000" location="bottom start">
      {{ snackbar.text }}
      <template v-slot:actions>
        <v-btn icon="mdi-close" :aria-label="$t('gpms.common.close')" variant="text" @click="snackbar.show = false"></v-btn>
      </template>
    </v-snackbar>
  </div>
</template>

<script>
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import GPMSWorkflowTimeline from "@/components/gpms/GPMSWorkflowTimeline.vue";
import { getStatusMeta } from "@/utils/gpmsStatus";
import shared from "external-components";

export default {
  components: { GPMSPageHeader, GPMSStatusBadge, GPMSWorkflowTimeline },
  name: "TeamRequestsInboxView",
  props: {
    initialTab: {
      type: String,
      default: "join",
    },
  },
  data() {
    return {
      activeTab: this.initialTab || "join",
      selectedStatus: "all",
      loading: false,
      actionLoading: false,
      joinRequests: [],
      withdrawalRequests: [],
      rejectDialog: false,
      selectedRequest: null,
      rejectReason: "",
      snackbar: { show: false, text: "", color: "success" },
    };
  },
  computed: {
    canDecideRequests() {
      const authStore = shared.useAuthStore?.();
      const routeKey = this.activeTab === "join" ? "gpms-join-requests" : "gpms-withdrawal-requests";
      return authStore ? authStore.checkPermission("edit", routeKey) : false;
    },
    currentList() {
      return this.activeTab === "join" ? this.joinRequests : this.withdrawalRequests;
    },
    filteredList() {
      return this.currentList.filter((r) => {
        if (this.selectedStatus !== "all" && r.status !== parseInt(this.selectedStatus)) {
          return false;
        }
        return true;
      });
    },
  },
  mounted() {
    this.fetchData();
  },
  methods: {
    async fetchData() {
      this.loading = true;
      try {
        const [resJoin, resWithdrawal] = await Promise.all([
          shared.api.get("gpms/join-request/"),
          shared.api.get("gpms/withdrawal-request/"),
        ]);
        const d1 = resJoin?.data?.data || resJoin?.data?.results || resJoin?.data || [];
        const d2 = resWithdrawal?.data?.data || resWithdrawal?.data?.results || resWithdrawal?.data || [];
        this.joinRequests = Array.isArray(d1) ? d1 : [];
        this.withdrawalRequests = Array.isArray(d2) ? d2 : [];
      } catch (err) {
        console.error("Error fetching requests", err);
        this.showToast(this.$t("gpms.requests.fetchError"), "error");
      } finally {
        this.loading = false;
      }
    },
    async approveRequest(req) {
      this.actionLoading = true;
      const endpoint = this.activeTab === "join" ? `gpms/join-request/${req.id}/approve/` : `gpms/withdrawal-request/${req.id}/approve/`;
      try {
        await shared.api.patch(endpoint, { reason: this.$t("gpms.requests.approveSuccess") });
        this.showToast(this.$t("gpms.requests.approveSuccess"), "success");
        await this.fetchData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.requests.processError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    openRejectDialog(req) {
      this.selectedRequest = req;
      this.rejectReason = "";
      this.rejectDialog = true;
    },
    async submitRejectRequest() {
      if (!this.rejectReason) {
        this.showToast(this.$t("gpms.requests.rejectReasonWarning"), "warning");
        return;
      }
      this.actionLoading = true;
      const endpoint = this.activeTab === "join"
        ? `gpms/join-request/${this.selectedRequest.id}/reject/`
        : `gpms/withdrawal-request/${this.selectedRequest.id}/reject/`;
      try {
        await shared.api.patch(endpoint, { reason: this.rejectReason });
        this.showToast(this.$t("gpms.requests.rejectSuccess"), "info");
        this.rejectDialog = false;
        await this.fetchData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.requests.rejectError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    getStatusLabel(status) {
      return getStatusMeta("request", Number(status), this.$t).label;
    },
    getStatusColor(status) {
      return getStatusMeta("request", Number(status)).color;
    },
    showToast(text, color = "success") {
      this.snackbar.text = text;
      this.snackbar.color = color;
      this.snackbar.show = true;
    },
  },
};
</script>

<style scoped>
.request-card {
  transition: all 0.2s ease-in-out;
  }

.request-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px -6px rgba(0, 0, 0, 0.12) !important;
}
</style>
