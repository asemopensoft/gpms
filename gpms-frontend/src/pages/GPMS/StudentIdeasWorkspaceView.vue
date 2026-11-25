<template>
  <div class="student-ideas-workspace gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.ideas.title')"
      :description="$t('gpms.ideas.description')"
      icon="mdi-lightbulb-on-outline"
      show-refresh
      :loading="loading"
      @refresh="fetchAllData"
    >
      <template #actions>
        <v-btn
          v-if="canSubmitIdea"
          color="primary"
          variant="flat"
          prepend-icon="mdi-plus"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          @click="openSubmitDialog"
        >
          {{ $t('gpms.ideas.submitNewBtn') }}
        </v-btn>
      </template>
    </GPMSPageHeader>

    <GPMSErrorState
      v-if="fetchError"
      :message="fetchError"
      :loading="loading"
      class="mb-4"
      @retry="fetchAllData"
    />

    <template v-else>
      <!-- Search & Status Filter Bar -->
      <v-card v-if="suggestions.length > 0 || !loading" class="gpms-card pa-4 mb-4" elevation="0">
        <v-text-field
          v-model="searchQuery"
          :placeholder="$t('gpms.ideas.searchPlaceholder')"
          prepend-inner-icon="mdi-magnify"
          variant="outlined"
          density="compact"
          clearable
          hide-details
          rounded="lg"
          class="mb-3"
        />

        <div class="d-flex flex-wrap align-center ga-2">
          <v-chip
            v-for="opt in statusFilterChips"
            :key="opt.value"
            :color="statusFilter === opt.value ? opt.color : undefined"
            :variant="statusFilter === opt.value ? 'flat' : 'tonal'"
            size="small"
            label
            class="font-weight-bold cursor-pointer"
            @click="statusFilter = opt.value"
          >
            <span>{{ opt.title }}</span>
            <span class="ms-1 opacity-80">({{ opt.count }})</span>
          </v-chip>
        </div>
      </v-card>

      <v-row v-if="loading && suggestions.length === 0">
        <v-col v-for="i in 4" :key="i" cols="12" md="6">
          <v-skeleton-loader type="article, actions" class="rounded-lg border" />
        </v-col>
      </v-row>

      <v-card v-else-if="suggestions.length === 0" class="gpms-card pa-10 text-center" elevation="0">
        <v-avatar color="surface-variant" size="72" class="mb-3">
          <v-icon size="36" color="primary">mdi-lightbulb-outline</v-icon>
        </v-avatar>
        <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.ideas.emptyTitle') }}</h3>
        <p class="text-body-2 text-medium-emphasis mb-4">{{ $t('gpms.ideas.emptySubtitle') }}</p>
        <v-btn
          v-if="canSubmitIdea"
          color="primary"
          variant="flat"
          rounded="lg"
          class="font-weight-bold"
          @click="openSubmitDialog"
        >
          {{ $t('gpms.ideas.submitFirstBtn') }}
        </v-btn>
      </v-card>

      <v-card v-else-if="filteredSuggestions.length === 0" class="gpms-card pa-10 text-center" elevation="0">
        <v-avatar color="surface-variant" size="64" class="mb-3">
          <v-icon size="32" color="primary">mdi-filter-off-outline</v-icon>
        </v-avatar>
        <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.ideas.emptyFilteredTitle') }}</h3>
        <p class="text-body-2 text-medium-emphasis mb-4">{{ $t('gpms.ideas.emptyFilteredSubtitle') }}</p>
        <v-btn color="primary" variant="tonal" rounded="lg" class="font-weight-bold" @click="resetFilters">
          {{ $t('gpms.ideas.resetFiltersBtn') }}
        </v-btn>
      </v-card>

      <v-row v-else>
        <v-col v-for="item in filteredSuggestions" :key="item.id" cols="12" md="6">
          <v-card class="gpms-card h-100 d-flex flex-column overflow-hidden" elevation="0">
            <div class="pa-4 pb-3 gpms-card-top">
              <div class="gpms-card-header">
                <v-chip size="small" variant="flat" label class="gpms-id-chip">
                  {{ $t('gpms.ideas.ideaBadge', { id: item.id }) }}
                </v-chip>
                <GPMSStatusBadge domain="suggestion" :value="item.status" :label="item.status_label" />
              </div>
              <div class="text-caption text-medium-emphasis font-weight-medium mt-2">
                <v-icon size="14" color="primary" class="me-1">mdi-account-school-outline</v-icon>
                {{ $t('gpms.ideas.submittedBy', { name: item.student_name, no: item.academic_no }) }}
              </div>
            </div>

            <v-card-text class="pa-4 flex-grow-1">
              <h3 class="text-subtitle-1 font-weight-bold text-on-surface mb-1">{{ item.title }}</h3>
              <div class="text-caption text-primary font-weight-bold mb-3">
                {{ pickLocalized(item, 'track_name', $i18n.locale) || $t('gpms.common.unspecified') }} — {{ pickLocalized(item, 'output_type_name', $i18n.locale) }}
              </div>

              <div class="gpms-inner-panel mb-3 text-body-2">
                <div class="mb-2">
                  <strong class="text-on-surface">{{ $t('gpms.ideas.problemLabel') }}</strong>
                  <span class="ms-1 text-medium-emphasis">{{ item.problem }}</span>
                </div>
                <v-divider class="my-2" />
                <div>
                  <strong class="text-on-surface">{{ $t('gpms.ideas.proposedSolutionLabel') }}</strong>
                  <span class="ms-1 text-medium-emphasis">{{ item.proposed_solution }}</span>
                </div>
              </div>

              <div v-if="Array.isArray(item.suggested_tech) && item.suggested_tech.length" class="mb-3">
                <div class="text-caption font-weight-bold text-medium-emphasis mb-1">
                  {{ $t('gpms.ideas.suggestedTechHeading') }}
                </div>
                <div class="d-flex flex-wrap ga-1">
                  <v-chip
                    v-for="(tech, idx) in item.suggested_tech"
                    :key="`tech-${item.id}-${idx}`"
                    size="x-small"
                    color="secondary"
                    variant="tonal"
                    label
                    class="font-weight-medium"
                  >
                    {{ tech }}
                  </v-chip>
                </div>
              </div>

              <div
                v-if="item.approved_project_number"
                class="gpms-review-record gpms-review-record--success text-caption font-weight-bold mb-2"
              >
                <v-icon size="16" color="success" class="flex-shrink-0">mdi-check-circle-outline</v-icon>
                <span>{{ $t('gpms.ideas.convertedNotice', { number: item.approved_project_number }) }}</span>
              </div>

              <div
                v-if="item.admin_feedback"
                class="text-caption"
                :class="Number(item.status) === 6 ? 'gpms-review-record gpms-review-record--warning' : 'gpms-inner-panel'"
              >
                <v-icon v-if="Number(item.status) === 6" size="16" color="warning" class="flex-shrink-0 mt-1">
                  mdi-pencil-outline
                </v-icon>
                <div class="min-w-0">
                  <strong class="text-on-surface">{{ $t('gpms.ideas.reviewNotes', { reviewer: item.reviewer_name || $t('gpms.common.system') }) }}</strong>
                  <span class="ms-1 text-medium-emphasis">{{ item.admin_feedback }}</span>
                </div>
              </div>
            </v-card-text>

            <template v-if="canResubmitItem(item) || (canReview && !item.fk_approved_project && Number(item.status) !== 5)">
              <v-divider />
              <div class="pa-3 d-flex align-center justify-end flex-wrap ga-2">
                <v-btn
                  v-if="canResubmitItem(item)"
                  color="warning"
                  variant="flat"
                  size="small"
                  prepend-icon="mdi-pencil-outline"
                  class="font-weight-bold rounded-lg"
                  @click="openResubmitDialog(item)"
                >
                  {{ $t('gpms.ideas.editResubmitBtn') }}
                </v-btn>

                <template v-if="canReview && !item.fk_approved_project && Number(item.status) !== 5">
                  <v-btn
                    v-if="Number(item.status) !== 2"
                    color="info"
                    variant="tonal"
                    size="small"
                    prepend-icon="mdi-magnify"
                    class="font-weight-bold rounded-lg"
                    @click="openReviewModal(item, 2)"
                  >
                    {{ $t('gpms.ideas.markUnderStudyBtn') }}
                  </v-btn>
                  <v-btn
                    color="warning"
                    variant="tonal"
                    size="small"
                    prepend-icon="mdi-pencil-outline"
                    class="font-weight-bold rounded-lg"
                    @click="openReviewModal(item, 6)"
                  >
                    {{ $t('gpms.ideas.requestChangesBtn') }}
                  </v-btn>
                  <v-btn
                    color="error"
                    variant="tonal"
                    size="small"
                    class="font-weight-bold rounded-lg"
                    @click="openReviewModal(item, 4)"
                  >
                    {{ $t('gpms.ideas.rejectIdeaBtn') }}
                  </v-btn>
                  <v-btn
                    color="success"
                    variant="flat"
                    size="small"
                    prepend-icon="mdi-swap-horizontal-bold"
                    class="font-weight-bold rounded-lg"
                    @click="openReviewModal(item, 3)"
                  >
                    {{ $t('gpms.ideas.approveConvertBtn') }}
                  </v-btn>
                </template>
              </div>
            </template>
          </v-card>
        </v-col>
      </v-row>
    </template>

    <!-- SUBMIT / RESUBMIT STUDENT SUGGESTION DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="submitDialog"
      :title="isResubmitMode ? $t('gpms.ideas.resubmitDialogTitle') : $t('gpms.ideas.submitDialogTitle')"
      width="650"
      height="auto"
    >
      <v-alert
        v-if="isResubmitMode && resubmitTarget && resubmitTarget.admin_feedback"
        type="warning"
        variant="tonal"
        density="compact"
        rounded="lg"
        class="mb-4 text-caption"
      >
        <div class="font-weight-bold mb-1">{{ $t('gpms.ideas.changesRequestedBanner') }}</div>
        <div>{{ resubmitTarget.admin_feedback }}</div>
      </v-alert>

      <v-text-field
        v-model="form.title"
        :label="$t('gpms.ideas.ideaTitleLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />

      <v-row dense>
        <v-col cols="12" sm="6">
          <v-select
            v-model="form.fk_output_type"
            :items="outputTypes"
            :item-title="(item) => pickLocalized(item, 'name', $i18n.locale)"
            item-value="id"
            :label="$t('gpms.ideas.outputTypeLabel')"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
        <v-col cols="12" sm="6">
          <v-select
            v-model="form.fk_track"
            :items="tracks"
            :item-title="(item) => pickLocalized(item, 'name', $i18n.locale)"
            item-value="id"
            :label="$t('gpms.ideas.trackLabel')"
            variant="outlined"
            density="compact"
            clearable
            rounded="lg"
            class="mb-3"
          />
        </v-col>
      </v-row>

      <v-textarea
        v-model="form.problem"
        :label="$t('gpms.ideas.problemInputLabel')"
        variant="outlined"
        density="compact"
        rows="2"
        rounded="lg"
        class="mb-3"
      />

      <v-textarea
        v-model="form.proposed_solution"
        :label="$t('gpms.ideas.solutionInputLabel')"
        variant="outlined"
        density="compact"
        rows="2"
        rounded="lg"
        class="mb-3"
      />

      <v-textarea
        v-model="form.description"
        :label="$t('gpms.ideas.descriptionInputLabel')"
        variant="outlined"
        density="compact"
        rows="2"
        rounded="lg"
        class="mb-3"
      />

      <v-combobox
        v-model="form.suggested_tech"
        :label="$t('gpms.ideas.suggestedTechLabel')"
        :placeholder="$t('gpms.ideas.suggestedTechPlaceholder')"
        chips
        closable-chips
        multiple
        hide-no-data
        variant="outlined"
        density="compact"
        rounded="lg"
      />

      <template #actions>
        <v-btn variant="text" @click="submitDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn
          :color="isResubmitMode ? 'warning' : 'primary'"
          variant="flat"
          rounded="lg"
          class="font-weight-bold px-6"
          :loading="saving"
          @click="saveSuggestion"
        >
          {{ isResubmitMode ? $t('gpms.ideas.resubmitBtn') : $t('gpms.ideas.sendForReviewBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- REVIEW & CONVERT SUGGESTION DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="reviewDialog"
      :title="reviewDialogTitle"
      width="520"
      height="auto"
    >
      <v-textarea
        v-if="selectedItem"
        v-model="reviewFeedback"
        :label="$t('gpms.ideas.reviewFeedbackLabel')"
        variant="outlined"
        density="compact"
        rows="3"
        rounded="lg"
      />

      <template #actions>
        <v-btn variant="text" @click="reviewDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn
          :color="reviewDialogColor"
          variant="flat"
          rounded="lg"
          class="font-weight-bold px-6"
          :loading="saving"
          @click="submitReview"
        >
          {{ $t('gpms.ideas.confirmDecisionBtn') }}
        </v-btn>
      </template>
    </custom-dialog>
  </div>
</template>

<script>
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import { getStatusMeta } from "@/utils/gpmsStatus";
import { notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  components: { GPMSErrorState, GPMSPageHeader, GPMSStatusBadge },
  name: "StudentIdeasWorkspaceView",
  data() {
    return {
      loading: false,
      saving: false,
      fetchError: null,
      suggestions: [],
      outputTypes: [],
      tracks: [],
      currentUser: null,
      searchQuery: "",
      statusFilter: "all",
      submitDialog: false,
      isResubmitMode: false,
      resubmitTarget: null,
      reviewDialog: false,
      selectedItem: null,
      reviewDecision: 3,
      reviewFeedback: "",
      form: {
        title: "",
        fk_output_type: null,
        fk_track: null,
        problem: "",
        proposed_solution: "",
        description: "",
        suggested_tech: [],
      },
    };
  },
  computed: {
    userRoleCodes() {
      if (!this.currentUser) return [];
      if (Array.isArray(this.currentUser.role_codes) && this.currentUser.role_codes.length) {
        return this.currentUser.role_codes.map((c) => String(c).toUpperCase());
      }
      if (Array.isArray(this.currentUser.roles)) {
        return this.currentUser.roles
          .map((r) => (typeof r === "string" ? r : r?.code))
          .filter(Boolean)
          .map((c) => String(c).toUpperCase());
      }
      return [];
    },
    isStudentUser() {
      return (
        Number(this.$state?.fk_user_type) === 2 ||
        this.userRoleCodes.includes("R07") ||
        Boolean(this.currentUser?.student_profile)
      );
    },
    isCentralActor() {
      const authStore = shared.useAuthStore?.();
      return Boolean(
        authStore?.isSuperUser ||
          this.currentUser?.is_central ||
          this.userRoleCodes.some((c) => ["R01", "R02"].includes(c))
      );
    },
    canSubmitIdea() {
      const authStore = shared.useAuthStore?.();
      if (!authStore || !authStore.checkPermission("add", "gpms-student-suggestions")) return false;
      return this.isStudentUser || authStore.isSuperUser;
    },
    canReview() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("edit", "gpms-student-suggestions") : false;
    },
    statusFilterChips() {
      const counts = {};
      for (const s of this.suggestions) {
        const st = Number(s.status);
        counts[st] = (counts[st] || 0) + 1;
      }
      return [
        { value: "all", title: this.$t("gpms.ideas.allStatuses"), color: "primary", count: this.suggestions.length },
        { value: 1, title: this.$t("gpms.status.suggestion.1"), color: "warning", count: counts[1] || 0 },
        { value: 2, title: this.$t("gpms.status.suggestion.2"), color: "info", count: counts[2] || 0 },
        { value: 6, title: this.$t("gpms.status.suggestion.6"), color: "warning", count: counts[6] || 0 },
        { value: 3, title: this.$t("gpms.status.suggestion.3"), color: "success", count: counts[3] || 0 },
        { value: 5, title: this.$t("gpms.status.suggestion.5"), color: "primary", count: counts[5] || 0 },
        { value: 4, title: this.$t("gpms.status.suggestion.4"), color: "error", count: counts[4] || 0 },
      ];
    },
    filteredSuggestions() {
      const q = String(this.searchQuery || "").trim().toLowerCase();
      return this.suggestions.filter((item) => {
        if (this.statusFilter !== "all" && Number(item.status) !== Number(this.statusFilter)) {
          return false;
        }
        if (!q) return true;
        const techText = Array.isArray(item.suggested_tech) ? item.suggested_tech.join(" ") : "";
        const haystack = [
          item.title,
          item.problem,
          item.proposed_solution,
          item.description,
          item.student_name,
          item.academic_no,
          item.track_name,
          item.track_name_en,
          item.output_type_name,
          item.output_type_name_en,
          techText,
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        return haystack.includes(q);
      });
    },
    reviewDialogTitle() {
      if (this.reviewDecision === 3) return this.$t("gpms.ideas.reviewApproveTitle");
      if (this.reviewDecision === 2) return this.$t("gpms.ideas.reviewUnderStudyTitle");
      if (this.reviewDecision === 6) return this.$t("gpms.ideas.reviewChangesTitle");
      return this.$t("gpms.ideas.reviewRejectTitle");
    },
    reviewDialogColor() {
      if (this.reviewDecision === 3) return "success";
      if (this.reviewDecision === 2) return "info";
      if (this.reviewDecision === 6) return "warning";
      return "error";
    },
  },
  mounted() {
    this.fetchAllData();
  },
  methods: {
    pickLocalized,
    extractList(res) {
      const d = res?.data?.data || res?.data?.results || res?.data || [];
      return Array.isArray(d) ? d : [];
    },
    canResubmitItem(item) {
      if (!item || Number(item.status) !== 6) return false;
      if (this.isCentralActor) return true;
      if (!this.isStudentUser) return false;
      const myStudentId = this.currentUser?.student_profile?.student_id;
      if (myStudentId && item.fk_student_id) {
        return Number(myStudentId) === Number(item.fk_student_id);
      }
      return true;
    },
    resetFilters() {
      this.searchQuery = "";
      this.statusFilter = "all";
    },
    async fetchAllData() {
      this.loading = true;
      this.fetchError = null;
      try {
        const [sugRes, otRes, trRes, lookRes] = await Promise.all([
          shared.api.get("gpms/student-suggestion/"),
          shared.api.get("gpms/output-type/").catch(() => null),
          shared.api.get("gpms/project-track/").catch(() => null),
          shared.api.get("gpms/ums-lookups/").catch(() => null),
        ]);
        this.suggestions = this.extractList(sugRes);
        this.outputTypes = this.extractList(otRes);
        this.tracks = this.extractList(trRes);
        this.currentUser = lookRes?.data?.data?.current_user || null;
      } catch (err) {
        console.error("Error loading suggestions", err);
        this.fetchError = err?.response?.data?.message || this.$t("gpms.ideas.fetchError");
      } finally {
        this.loading = false;
      }
    },
    openSubmitDialog() {
      this.isResubmitMode = false;
      this.resubmitTarget = null;
      this.form = {
        title: "",
        fk_output_type: null,
        fk_track: null,
        problem: "",
        proposed_solution: "",
        description: "",
        suggested_tech: [],
      };
      this.submitDialog = true;
    },
    openResubmitDialog(item) {
      this.isResubmitMode = true;
      this.resubmitTarget = item;
      this.form = {
        title: item.title || "",
        fk_output_type: item.fk_output_type || null,
        fk_track: item.fk_track || null,
        problem: item.problem || "",
        proposed_solution: item.proposed_solution || "",
        description: item.description || "",
        suggested_tech: Array.isArray(item.suggested_tech) ? [...item.suggested_tech] : [],
      };
      this.submitDialog = true;
    },
    async saveSuggestion() {
      if (!this.form.title || !this.form.fk_output_type || !this.form.problem || !this.form.proposed_solution) {
        this.showToast(this.$t("gpms.ideas.validationRequired"), "warning");
        return;
      }

      const cleanTech = (Array.isArray(this.form.suggested_tech) ? this.form.suggested_tech : [])
        .map((t) => String(t || "").trim())
        .filter(Boolean);

      const payload = {
        title: this.form.title.trim(),
        fk_output_type: this.form.fk_output_type,
        fk_track: this.form.fk_track || null,
        problem: this.form.problem.trim(),
        proposed_solution: this.form.proposed_solution.trim(),
        description: (this.form.description || "").trim() || this.form.proposed_solution.trim(),
        suggested_tech: cleanTech,
      };

      this.saving = true;
      try {
        if (this.isResubmitMode && this.resubmitTarget) {
          await shared.api.post(`gpms/student-suggestion/${this.resubmitTarget.id}/resubmit/`, payload);
          this.showToast(this.$t("gpms.ideas.resubmitSuccess"), "success");
        } else {
          await shared.api.post("gpms/student-suggestion/", payload);
          this.showToast(this.$t("gpms.ideas.submitSuccess"), "success");
        }
        this.submitDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const fallbackKey = this.isResubmitMode ? "gpms.ideas.resubmitError" : "gpms.ideas.submitError";
        const msg = err?.response?.data?.message || this.$t(fallbackKey);
        this.showToast(msg, "error");
      } finally {
        this.saving = false;
      }
    },
    openReviewModal(item, decision) {
      this.selectedItem = item;
      this.reviewDecision = decision;
      this.reviewFeedback = "";
      this.reviewDialog = true;
    },
    async submitReview() {
      if (!this.selectedItem) return;
      const trimmedFeedback = String(this.reviewFeedback || "").trim();
      if ([4, 6].includes(Number(this.reviewDecision)) && !trimmedFeedback) {
        this.showToast(this.$t("gpms.ideas.feedbackRequiredWarning"), "warning");
        return;
      }
      this.saving = true;
      try {
        await shared.api.post(`gpms/student-suggestion/${this.selectedItem.id}/review/`, {
          status: this.reviewDecision,
          admin_feedback: trimmedFeedback,
        });
        let successKey = "gpms.ideas.rejectedSuccess";
        if (this.reviewDecision === 3) successKey = "gpms.ideas.approvedConvertedSuccess";
        else if (this.reviewDecision === 2) successKey = "gpms.ideas.underStudySuccess";
        else if (this.reviewDecision === 6) successKey = "gpms.ideas.changesRequestedSuccess";
        this.showToast(this.$t(successKey), "success");
        this.reviewDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.ideas.reviewError");
        this.showToast(msg, "error");
      } finally {
        this.saving = false;
      }
    },
    getStatusColor(status) {
      return getStatusMeta("suggestion", Number(status)).color;
    },
    showToast(text, color = "success") {
      notifyToast(text, color);
    },
  },
};
</script>
