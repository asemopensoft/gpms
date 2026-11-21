<template>
  <div class="student-ideas-workspace pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- Top Header -->
    <GPMSPageHeader
      :title="$t('gpms.ideas.title')"
      :description="$t('gpms.ideas.description')"
      icon="mdi-lightbulb-on-outline"
    >
      <template #actions>
        <v-btn color="warning" variant="flat" prepend-icon="mdi-plus" rounded="lg" class="font-weight-bold text-white" @click="openSubmitDialog">
          {{ $t('gpms.ideas.submitNewBtn') }}
        </v-btn>
        <v-btn icon="mdi-refresh" :aria-label="$t('gpms.common.refreshData')" variant="tonal" rounded="lg" :loading="loading" @click="fetchAllData"></v-btn>
      </template>
    </GPMSPageHeader>

    <v-row v-if="loading && suggestions.length === 0">
      <v-col cols="12" md="6" v-for="i in 4" :key="i">
        <v-skeleton-loader type="article, actions" class="rounded-xl border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <v-card v-else-if="suggestions.length === 0" class="pa-12 text-center rounded-xl border bg-surface">
      <v-avatar color="warning" size="80" class="mb-4">
        <v-icon size="40" color="warning">mdi-lightbulb-outline</v-icon>
      </v-avatar>
      <h3 class="text-h6 font-weight-bold mb-2">{{ $t('gpms.ideas.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-4">{{ $t('gpms.ideas.emptySubtitle') }}</p>
      <v-btn color="warning" variant="flat" class="text-white font-weight-bold" @click="openSubmitDialog">
        {{ $t('gpms.ideas.submitFirstBtn') }}
      </v-btn>
    </v-card>

    <v-row v-else>
      <v-col cols="12" md="6" v-for="item in suggestions" :key="item.id">
        <v-card class="rounded-xl border elevation-1 h-100 d-flex flex-column bg-surface" hover>
          <div class="pa-4 pb-2 d-flex align-center justify-space-between border-b bg-surface-variant">
            <div class="d-flex align-center ga-2">
              <v-chip size="small" color="warning" variant="flat" class="font-weight-bold">
                {{ $t('gpms.ideas.ideaBadge', { id: item.id }) }}
              </v-chip>
              <span class="text-caption font-weight-bold text-medium-emphasis">
                {{ $t('gpms.ideas.submittedBy', { name: item.student_name, no: item.academic_no }) }}
              </span>
            </div>

            <GPMSStatusBadge domain="suggestion" :value="item.status" :label="item.status_label" />
          </div>

          <v-card-text class="pa-4 flex-grow-1">
            <h3 class="text-subtitle-1 font-weight-black text-on-surface mb-1">{{ item.title }}</h3>
            <div class="text-caption text-primary font-weight-bold mb-2">
              {{ pickLocalized(item, 'output_type_name', $i18n.locale) }} • {{ pickLocalized(item, 'track_name', $i18n.locale) }}
            </div>

            <div class="pa-3 rounded-lg bg-surface-variant border mb-3 text-body-2">
              <strong>{{ $t('gpms.ideas.problemLabel') }}</strong> {{ item.problem }}
              <br />
              <strong>{{ $t('gpms.ideas.proposedSolutionLabel') }}</strong> {{ item.proposed_solution }}
            </div>

            <div v-if="item.approved_project_number" class="pa-2 rounded bg-surface-variant text-caption text-success font-weight-bold mb-2">
              <v-icon start size="16" color="success">mdi-check-decagram</v-icon>
              {{ $t('gpms.ideas.convertedNotice', { number: item.approved_project_number }) }}
            </div>

            <div v-if="item.admin_feedback" class="pa-2 rounded bg-surface-variant text-caption text-on-surface-variant">
              <strong>{{ $t('gpms.ideas.reviewNotes', { reviewer: item.reviewer_name }) }}</strong> {{ item.admin_feedback }}
            </div>
          </v-card-text>

          <v-divider></v-divider>

          <div class="pa-3 bg-surface d-flex align-center justify-end ga-2">
            <template v-if="canReview && !item.fk_approved_project">
              <v-btn
                color="error"
                variant="outlined"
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
        </v-card>
      </v-col>
    </v-row>

    <!-- SUBMIT STUDENT SUGGESTION DIALOG -->
    <v-dialog v-model="submitDialog" max-width="650">
      <v-card class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="warning" class="text-white px-4">
          <v-toolbar-title class="font-weight-bold text-subtitle-1">{{ $t('gpms.ideas.submitDialogTitle') }}</v-toolbar-title>
        </v-toolbar>
        <v-card-text class="pa-6">
          <v-text-field
            v-model="form.title"
            :label="$t('gpms.ideas.ideaTitleLabel')"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          ></v-text-field>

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
              ></v-select>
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
                rounded="lg"
                class="mb-3"
              ></v-select>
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
          ></v-textarea>

          <v-textarea
            v-model="form.proposed_solution"
            :label="$t('gpms.ideas.solutionInputLabel')"
            variant="outlined"
            density="compact"
            rows="2"
            rounded="lg"
            class="mb-3"
          ></v-textarea>

          <v-textarea
            v-model="form.description"
            :label="$t('gpms.ideas.descriptionInputLabel')"
            variant="outlined"
            density="compact"
            rows="2"
            rounded="lg"
          ></v-textarea>
        </v-card-text>
        <v-divider></v-divider>
        <v-card-actions class="pa-4 d-flex justify-end ga-2">
          <v-btn variant="plain" @click="submitDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn color="warning" variant="flat" class="text-white font-weight-bold px-6" :loading="saving" @click="saveSuggestion">
            {{ $t('gpms.ideas.sendForReviewBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- REVIEW & CONVERT SUGGESTION DIALOG -->
    <v-dialog v-model="reviewDialog" max-width="520">
      <v-card v-if="selectedItem" class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar :color="reviewDecision === 3 ? 'success' : 'red-darken-2'" class="text-white px-4">
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ reviewDecision === 3 ? $t('gpms.ideas.reviewApproveTitle') : $t('gpms.ideas.reviewRejectTitle') }}
          </v-toolbar-title>
        </v-toolbar>
        <v-card-text class="pa-6">
          <v-textarea
            v-model="reviewFeedback"
            :label="$t('gpms.ideas.reviewFeedbackLabel')"
            variant="outlined"
            density="compact"
            rows="3"
            rounded="lg"
          ></v-textarea>
        </v-card-text>
        <v-divider></v-divider>
        <v-card-actions class="pa-4 d-flex justify-end ga-2">
          <v-btn variant="plain" @click="reviewDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn :color="reviewDecision === 3 ? 'success' : 'red'" variant="flat" class="font-weight-bold px-6" :loading="saving" @click="submitReview">
            {{ $t('gpms.ideas.confirmDecisionBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-snackbar v-model="snackbar.show" :color="snackbar.color" timeout="3500" location="bottom start">
      {{ snackbar.text }}
    </v-snackbar>
  </div>
</template>

<script>
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import GPMSWorkflowTimeline from "@/components/gpms/GPMSWorkflowTimeline.vue";
import { getStatusMeta } from "@/utils/gpmsStatus";
import { pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  components: { GPMSPageHeader, GPMSStatusBadge, GPMSWorkflowTimeline },
  name: "StudentIdeasWorkspaceView",
  data() {
    return {
      loading: false,
      saving: false,
      suggestions: [],
      outputTypes: [],
      tracks: [],
      userRoles: [],
      submitDialog: false,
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
      },
      snackbar: { show: false, text: "", color: "success" },
    };
  },
  computed: {
    canReview() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("edit", "gpms-student-suggestions") : false;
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
    async fetchAllData() {
      this.loading = true;
      try {
        const [sugRes, otRes, trRes, lookRes] = await Promise.all([
          shared.api.get("gpms/student-suggestion/"),
          shared.api.get("gpms/output-type/"),
          shared.api.get("gpms/project-track/"),
          shared.api.get("gpms/ums-lookups/").catch(() => null),
        ]);
        this.suggestions = this.extractList(sugRes);
        this.outputTypes = this.extractList(otRes);
        this.tracks = this.extractList(trRes);
        this.userRoles = lookRes?.data?.data?.current_user?.roles || [];
      } catch (err) {
        console.error("Error loading suggestions", err);
        this.showToast(this.$t("gpms.ideas.fetchError"), "error");
      } finally {
        this.loading = false;
      }
    },
    openSubmitDialog() {
      this.form = {
        title: "",
        fk_output_type: this.outputTypes[0]?.id || null,
        fk_track: this.tracks[0]?.id || null,
        problem: "",
        proposed_solution: "",
        description: "",
      };
      this.submitDialog = true;
    },
    async saveSuggestion() {
      if (!this.form.title || !this.form.fk_output_type || !this.form.problem || !this.form.proposed_solution) {
        this.showToast(this.$t("gpms.ideas.validationRequired"), "warning");
        return;
      }
      this.saving = true;
      try {
        await shared.api.post("gpms/student-suggestion/", {
          ...this.form,
          description: this.form.description || this.form.proposed_solution,
        });
        this.showToast(this.$t("gpms.ideas.submitSuccess"), "success");
        this.submitDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.ideas.submitError");
        this.showToast(msg, "error");
      } finally {
        this.saving = false;
      }
    },
    openReviewModal(item, decision) {
      this.selectedItem = item;
      this.reviewDecision = decision;
      this.reviewFeedback =
        decision === 3
          ? this.$t("gpms.ideas.defaultApproveFeedback")
          : "";
      this.reviewDialog = true;
    },
    async submitReview() {
      if (!this.selectedItem) return;
      this.saving = true;
      try {
        await shared.api.post(`gpms/student-suggestion/${this.selectedItem.id}/review/`, {
          status: this.reviewDecision,
          admin_feedback: this.reviewFeedback,
        });
        this.showToast(
          this.reviewDecision === 3
            ? this.$t("gpms.ideas.approvedConvertedSuccess")
            : this.$t("gpms.ideas.rejectedSuccess"),
          "success"
        );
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
      this.snackbar.text = text;
      this.snackbar.color = color;
      this.snackbar.show = true;
    },
  },
};
</script>

