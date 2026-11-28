<template>
  <div class="team-requests-inbox gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.requests.title')"
      :description="studentProfile ? $t('gpms.requests.studentDescription') : $t('gpms.requests.description')"
      icon="mdi-inbox-arrow-down"
      show-refresh
      :loading="loading"
      @refresh="fetchData"
    >
      <!-- Main Tabs: Join vs Withdrawal -->
      <v-tabs v-model="activeTab" color="primary" align-tabs="start" show-arrows density="comfortable" class="mb-3">
        <v-tab value="join" class="font-weight-bold">
          <v-icon start size="18">mdi-account-plus</v-icon>
          {{ $t('gpms.requests.joinTab') }}
          <v-chip size="x-small" color="primary" variant="tonal" label class="ms-2 font-weight-bold">{{ joinRequests.length }}</v-chip>
        </v-tab>
        <v-tab value="withdrawal" class="font-weight-bold">
          <v-icon start size="18">mdi-account-minus</v-icon>
          {{ $t('gpms.requests.withdrawalTab') }}
          <v-chip size="x-small" color="warning" variant="tonal" label class="ms-2 font-weight-bold">{{ withdrawalRequests.length }}</v-chip>
        </v-tab>
      </v-tabs>

      <!-- Status Filter Chips (wrap cleanly on mobile) -->
      <div class="d-flex flex-wrap align-center ga-2">
        <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.requests.statusFilterLabel') }}</span>
        <v-chip-group v-model="selectedStatus" mandatory column color="primary" class="req-chip-group">
          <v-chip value="all" variant="tonal" size="small" label class="font-weight-bold">{{ $t('gpms.common.all') }}</v-chip>
          <v-chip value="1" variant="tonal" size="small" label color="warning" class="font-weight-bold">{{ $t('gpms.requests.pendingChip') }}</v-chip>
          <v-chip value="2" variant="tonal" size="small" label color="success" class="font-weight-bold">{{ $t('gpms.requests.approvedChip') }}</v-chip>
          <v-chip value="3" variant="tonal" size="small" label color="error" class="font-weight-bold">{{ $t('gpms.requests.rejectedChip') }}</v-chip>
        </v-chip-group>
      </div>
    </GPMSPageHeader>

    <!-- Per-source error state (a 403 on one list never hides the other) -->
    <GPMSErrorState
      v-if="currentError && !loading"
      class="mb-4"
      :title="$t('gpms.requests.fetchErrorTitle')"
      :message="currentError"
      :loading="loading"
      @retry="fetchData"
    />

    <!-- Loading Skeleton -->
    <v-row v-if="loading && currentList.length === 0">
      <v-col cols="12" md="6" v-for="i in 4" :key="i">
        <v-skeleton-loader type="article, actions" class="rounded-lg border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <!-- Empty State -->
    <v-card v-else-if="filteredList.length === 0 && !currentError" class="gpms-card pa-10 text-center" elevation="0">
      <v-avatar color="surface-variant" size="72" class="mb-3">
        <v-icon size="36" color="primary">mdi-inbox-outline</v-icon>
      </v-avatar>
      <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.requests.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.requests.emptySubtitle') }}</p>
    </v-card>

    <!-- REQUESTS LIST (CARDS) -->
    <v-row v-else-if="filteredList.length > 0">
      <v-col cols="12" md="6" v-for="req in filteredList" :key="req.id">
        <v-card class="request-card gpms-card h-100 d-flex flex-column overflow-hidden" elevation="0">
          <!-- Card Header -->
          <div class="pa-4 pb-3 gpms-card-top">
            <div class="gpms-card-header">
              <div class="gpms-card-header__start">
                <v-chip size="small" variant="flat" label class="gpms-id-chip">
                  {{ activeTab === 'join' ? $t('gpms.requests.joinBadge', { id: req.id }) : $t('gpms.requests.withdrawalBadge', { id: req.id }) }}
                </v-chip>
                <span class="text-caption text-medium-emphasis gpms-date">
                  {{ formatDate(req.submitted_at || req.created_at) }}
                </span>
              </div>

              <div class="d-flex flex-wrap align-center ga-2">
                <v-chip
                  v-if="activeTab === 'join' && req.status === 1 && req.queue_position"
                  size="x-small"
                  :color="req.is_next_in_queue ? 'success' : 'info'"
                  variant="tonal"
                  label
                  class="font-weight-bold"
                  prepend-icon="mdi-format-list-numbered"
                >
                  {{ req.is_next_in_queue ? $t('gpms.requests.queueNext') : $t('gpms.requests.queueLabel', { n: req.queue_position }) }}
                </v-chip>
                <GPMSStatusBadge domain="request" :value="req.status" />
              </div>
            </div>
          </div>

          <!-- Card Content -->
          <v-card-text class="pa-4 flex-grow-1">
            <div class="d-flex align-start ga-3 mb-3">
              <v-avatar color="primary" variant="tonal" size="42" rounded="lg" class="flex-shrink-0">
                <v-icon color="primary" size="21">mdi-account-school-outline</v-icon>
              </v-avatar>
              <div class="min-w-0">
                <h4 class="text-subtitle-1 font-weight-bold text-on-surface mb-0">
                  {{ req.student_name || (activeTab === 'join' ? $t('gpms.requests.studentFallback', { id: req.fk_student_id }) : $t('gpms.requests.memberFallback', { id: req.fk_member })) }}
                </h4>
                <span class="text-caption text-medium-emphasis">
                  {{ $t('gpms.requests.targetTeam') }}
                  <strong class="text-primary">{{ req.team_label || $t('gpms.requests.teamFallback', { id: req.fk_team }) }}</strong>
                </span>
              </div>
            </div>

            <!-- Statement / Reason -->
            <div class="gpms-inner-panel mb-3">
              <div class="text-caption font-weight-bold text-medium-emphasis mb-1">
                <v-icon size="14" class="me-1">mdi-account-voice</v-icon>
                {{ $t('gpms.requests.studentNoteLabel') }}
              </div>
              <p class="text-body-2 text-on-surface mb-0 gpms-wrap-text">
                {{ req.reason || $t('gpms.requests.noStudentNote') }}
              </p>
            </div>

            <!-- Decision note (reviewer) — visually separated from the student's note -->
            <div
              v-if="req.decision_reason"
              class="gpms-review-record text-body-2"
              :class="req.status === 2 ? 'gpms-review-record--success' : 'gpms-review-record--error'"
            >
              <v-icon size="18" class="flex-shrink-0">mdi-gavel</v-icon>
              <div class="min-w-0">
                <strong class="text-on-surface">{{ $t('gpms.requests.decisionNotes') }}</strong>
                <span v-if="req.reviewer_name" class="text-caption text-medium-emphasis ms-1">({{ req.reviewer_name }})</span>
                <div class="gpms-wrap-text">{{ req.decision_reason }}</div>
              </div>
            </div>
          </v-card-text>

          <v-divider />

          <!-- Card Actions -->
          <div class="pa-3 d-flex align-center justify-end flex-wrap ga-2">
            <v-btn
              v-if="req.status === 1 && canCancelRequest(req)"
              color="warning"
              variant="tonal"
              size="small"
              class="font-weight-bold rounded-lg"
              prepend-icon="mdi-cancel"
              :loading="actionLoading"
              @click="cancelRequest(req)"
            >
              {{ $t('gpms.requests.cancelRequestBtn') }}
            </v-btn>
            <template v-if="req.status === 1 && canDecideRequests">
              <v-btn
                color="error"
                variant="tonal"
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

            <!-- Pending hint when user can neither decide nor cancel -->
            <span v-else-if="req.status === 1 && !canCancelRequest(req)" class="text-caption text-medium-emphasis font-weight-medium">
              {{ $t('gpms.requests.awaitingReviewHint') }}
            </span>

            <!-- VQA-023: Unified BiDi-safe ISO date format (YYYY-MM-DD) — only for decided requests -->
            <span v-else-if="req.status !== 1" class="text-caption text-medium-emphasis font-weight-medium">
              <template v-if="req.reviewed_at">
                {{ $t('gpms.requests.decidedAt', { date: '' }).trim() }}
                <span class="gpms-date">{{ formatDate(req.reviewed_at) }}</span>
              </template>
              <template v-else>
                {{ $t('gpms.requests.decidedAt', { date: $t('gpms.requests.previously') }) }}
              </template>
            </span>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- REJECT REASON DIALOG (OpenSoft Core CustomDialog — VQA-016) -->
    <custom-dialog
      v-model="rejectDialog"
      :title="selectedRequest ? $t('gpms.requests.rejectDialogTitle', { id: selectedRequest.id }) : ''"
      width="500"
      height="auto"
    >
      <v-textarea
        v-if="selectedRequest"
        v-model="rejectReason"
        :label="$t('gpms.requests.rejectReasonLabel')"
        variant="outlined"
        density="compact"
        rows="3"
        rounded="lg"
        :rules="[v => !!v || $t('gpms.requests.rejectReasonRule')]"
      ></v-textarea>

      <template #actions>
        <v-btn variant="text" @click="rejectDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn
          color="error"
          variant="flat"
          rounded="lg"
          class="font-weight-bold px-6"
          :loading="actionLoading"
          @click="submitRejectRequest"
        >
          {{ $t('gpms.requests.confirmRejectBtn') }}
        </v-btn>
      </template>
    </custom-dialog>
  </div>
</template>

<script>
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import { getStatusMeta } from "@/utils/gpmsStatus";
import { formatStandardDate, notifyToast } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  components: { GPMSPageHeader, GPMSStatusBadge, GPMSErrorState },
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
      joinError: "",
      withdrawalError: "",
      studentProfile: null,
      rejectDialog: false,
      selectedRequest: null,
      rejectReason: "",
    };
  },
  watch: {
    initialTab(val) {
      if (val) this.activeTab = val;
    },
  },
  computed: {
    currentError() {
      return this.activeTab === "join" ? this.joinError : this.withdrawalError;
    },
    canDecideRequests() {
      if (this.studentProfile) return false;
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
    formatDate(val) {
      return formatStandardDate(val);
    },
    errorText(err) {
      const status = err?.response?.status;
      if (status === 403) return this.$t("gpms.requests.forbiddenError");
      return err?.response?.data?.message || this.$t("gpms.requests.fetchError");
    },
    async fetchData() {
      this.loading = true;
      this.joinError = "";
      this.withdrawalError = "";
      // Independent fetches: a 403 on one list must never break the other.
      const [resJoin, resWithdrawal, resLookups] = await Promise.allSettled([
        shared.api.get("gpms/join-request/"),
        shared.api.get("gpms/withdrawal-request/"),
        this.studentProfile ? Promise.resolve(null) : shared.api.get("gpms/ums-lookups/"),
      ]);
      const pick = (r) => {
        const v = r.value;
        const d = v?.data?.data || v?.data?.results || v?.data || [];
        return Array.isArray(d) ? d : [];
      };
      if (resJoin.status === "fulfilled") {
        this.joinRequests = pick(resJoin);
      } else {
        this.joinRequests = [];
        this.joinError = this.errorText(resJoin.reason);
      }
      if (resWithdrawal.status === "fulfilled") {
        this.withdrawalRequests = pick(resWithdrawal);
      } else {
        this.withdrawalRequests = [];
        this.withdrawalError = this.errorText(resWithdrawal.reason);
      }
      if (resLookups.status === "fulfilled" && resLookups.value) {
        this.studentProfile = resLookups.value?.data?.data?.current_user?.student_profile || null;
      }
      this.loading = false;
    },
    canCancelRequest(req) {
      // Only the student who owns the request may cancel it (backend enforces ownership too).
      if (!this.studentProfile || !req) return false;
      if (this.activeTab === "join") {
        if (req.fk_student_id != null && this.studentProfile.student_id != null) {
          return Number(req.fk_student_id) === Number(this.studentProfile.student_id);
        }
        return false;
      }
      if (req.fk_student_id != null && this.studentProfile.student_id != null) {
        return Number(req.fk_student_id) === Number(this.studentProfile.student_id);
      }
      if (req.academic_no && this.studentProfile.academic_no) {
        return String(req.academic_no).trim() === String(this.studentProfile.academic_no).trim();
      }
      return false;
    },
    async cancelRequest(req) {
      this.actionLoading = true;
      const endpoint = this.activeTab === "join"
        ? `gpms/join-request/${req.id}/cancel/`
        : `gpms/withdrawal-request/${req.id}/cancel/`;
      try {
        await shared.api.post(endpoint, {});
        this.showToast(this.$t("gpms.requests.cancelSuccess"), "info");
        await this.fetchData();
      } catch (err) {
        this.showToast(err?.response?.data?.message || this.$t("gpms.requests.cancelError"), "error");
      } finally {
        this.actionLoading = false;
      }
    },    async approveRequest(req) {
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
      notifyToast(text, color);
    },
  },
};
</script>

<style scoped>
.min-w-0 {
  min-width: 0;
}

.gpms-wrap-text {
  overflow-wrap: anywhere;
  white-space: pre-wrap;
}

.req-chip-group :deep(.v-slide-group__content) {
  flex-wrap: wrap !important;
  gap: 6px;
}
</style>
