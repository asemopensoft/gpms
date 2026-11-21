<template>
  <div class="proposal-review-workflow pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- Header -->
    <GPMSPageHeader
      :title="$t('gpms.proposals.title')"
      :description="$t('gpms.proposals.description')"
      icon="mdi-file-check-outline"
    >
      <template #actions>
        <v-btn
          v-if="canSubmitProposal"
          color="primary"
          variant="flat"
          prepend-icon="mdi-file-upload-outline"
          rounded="lg"
          class="font-weight-bold"
          @click="openUploadVersionDialog"
        >
          {{ $t('gpms.proposals.uploadVersionBtn') }}
        </v-btn>
        <v-btn icon="mdi-refresh" :aria-label="$t('gpms.common.refreshData')" variant="tonal" rounded="lg" :loading="loading" @click="fetchProposals"></v-btn>
      </template>
    </GPMSPageHeader>

    <v-row>
      <!-- LEFT COLUMN: PROPOSALS MASTER LIST -->
      <v-col cols="12" md="4" lg="3">
        <v-card class="rounded-xl border elevation-1 h-100 pa-4 bg-surface" style="min-height: 600px;">
          <div class="d-flex align-center justify-space-between mb-3">
            <h3 class="text-subtitle-1 font-weight-bold mb-0">{{ $t('gpms.proposals.submittedListTitle') }}</h3>
            <v-chip size="x-small" color="primary" variant="flat">{{ proposals.length }}</v-chip>
          </div>

          <v-select
            v-model="statusFilter"
            :items="statusOptions"
            item-title="title"
            item-value="value"
            :label="$t('gpms.proposals.filterByStatus')"
            variant="outlined"
            density="compact"
            hide-details
            rounded="lg"
            class="mb-3"
          ></v-select>

          <v-divider class="mb-3"></v-divider>

          <v-list density="comfortable" class="pa-0 overflow-y-auto" style="max-height: 520px;">
            <v-list-item
              v-for="p in filteredProposals"
              :key="p.id"
              :active="selectedProposal && selectedProposal.id === p.id"
              active-color="primary"
              class="rounded-lg mb-2 border"
              @click="selectProposal(p)"
            >
              <template v-slot:prepend>
                <v-icon color="primary" class="me-2">mdi-file-document-outline</v-icon>
              </template>

              <v-list-item-title class="font-weight-bold text-body-2 text-truncate">
                {{ p.title }}
              </v-list-item-title>
              <v-list-item-subtitle class="text-caption text-medium-emphasis mt-1 d-flex align-center justify-space-between">
                <span>{{ p.team_label || $t('gpms.teams.teamBadge', { id: p.fk_team }) }}</span>
                <GPMSStatusBadge domain="proposal" :value="p.status" :label="p.status_label" size="x-small" />
              </v-list-item-subtitle>
            </v-list-item>
          </v-list>
        </v-card>
      </v-col>

      <!-- RIGHT COLUMN: PROPOSAL REVIEW CONSOLE -->
      <v-col cols="12" md="8" lg="9">
        <v-card v-if="!selectedProposal" class="rounded-xl border elevation-1 pa-12 text-center bg-surface h-100 d-flex flex-column align-center justify-center">
          <v-avatar color="surface-variant" size="80" class="mb-4">
            <v-icon size="40" color="primary">mdi-file-find-outline</v-icon>
          </v-avatar>
          <h3 class="text-h6 font-weight-bold mb-2">{{ $t('gpms.proposals.emptySelectionTitle') }}</h3>
          <p class="text-body-2 text-medium-emphasis">{{ $t('gpms.proposals.emptySelectionSubtitle') }}</p>
        </v-card>

        <v-card v-else class="rounded-xl border elevation-1 pa-5 bg-surface">
          <!-- Proposal Header -->
          <div class="d-flex flex-column flex-md-row align-md-center justify-space-between ga-3 pb-4 border-b mb-4">
            <div>
              <div class="d-flex align-center flex-wrap ga-2 mb-1">
                <v-chip size="small" color="primary" variant="flat" class="font-weight-bold">
                  {{ $t('gpms.proposals.proposalBadge', { id: selectedProposal.id }) }}
                </v-chip>
                <v-chip size="small" color="primary" variant="tonal" class="font-weight-bold">
                  {{ selectedProposal.team_label || $t('gpms.teams.teamBadge', { id: selectedProposal.fk_team }) }}
                </v-chip>
                <v-chip size="small" color="secondary" variant="tonal" class="font-weight-bold">
                  {{ $t('gpms.proposals.activeVersion', { version: selectedProposal.current_version || 1 }) }}
                </v-chip>
                <v-chip size="small" color="primary" variant="tonal" class="font-weight-bold">
                  {{ $t('gpms.proposals.supervisorPrefix', { name: selectedProposal.supervisor_employee_id && selectedProposal.supervisor_name ? selectedProposal.supervisor_name : $t('gpms.teams.pendingAssignment') }) }}
                </v-chip>
              </div>
              <h2 class="text-h6 font-weight-black text-on-surface mb-0">{{ selectedProposal.title }}</h2>
            </div>

            <div class="d-flex align-center ga-2">
              <GPMSStatusBadge domain="proposal" :value="selectedProposal.status" :label="selectedProposal.status_label" size="default" />

              <v-btn
                v-if="canReviewProposals && selectedProposal.status === 7"
                color="warning"
                variant="flat"
                size="small"
                prepend-icon="mdi-lock-open-variant-outline"
                class="font-weight-bold"
                @click="reopenRejectedProposal"
              >
                {{ $t('gpms.proposals.reopenBtn') }}
              </v-btn>
            </div>
          </div>

          <GPMSWorkflowTimeline
            domain="proposal"
            :current="selectedProposal.status"
            class="mb-4"
          />

          <div v-if="proposalVersions.length > 0" class="mb-4 d-flex align-center justify-space-between flex-wrap ga-2">
            <div class="d-flex align-center ga-2">
              <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.proposals.versionsHistory') }}</span>
              <v-btn-toggle v-model="selectedVersionId" mandatory density="compact" color="primary" variant="outlined" rounded="lg">
                <v-btn v-for="v in proposalVersions" :key="v.id" :value="v.id" class="font-weight-bold">
                  {{ $t('gpms.proposals.versionBtn', { version: v.version_number }) }}
                </v-btn>
              </v-btn-toggle>
            </div>

            <v-btn
              v-if="currentVersion && currentVersion.file"
              color="primary"
              variant="tonal"
              size="small"
              prepend-icon="mdi-file-pdf-box"
              class="font-weight-bold"
              @click="downloadProtectedPdf(currentVersion)"
            >
              {{ $t('gpms.proposals.downloadPdfBtn', { version: currentVersion.version_number }) }}
            </v-btn>
          </div>

          <template v-if="currentVersion">
            <div class="mb-4">
              <h4 class="text-subtitle-2 font-weight-black text-primary mb-1">
                <v-icon start size="18">mdi-alert-box-outline</v-icon>
                {{ $t('gpms.proposals.sec1Title') }}
              </h4>
              <div class="bg-surface-variant pa-4 rounded-lg border text-body-2 text-on-surface-variant">
                {{ currentVersion.problem_statement || $t('gpms.proposals.sec1Empty') }}
              </div>
            </div>

            <div class="mb-4">
              <h4 class="text-subtitle-2 font-weight-black text-primary mb-1">
                <v-icon start size="18">mdi-lightbulb-on-outline</v-icon>
                {{ $t('gpms.proposals.sec2Title') }}
              </h4>
              <div class="bg-surface-variant pa-4 rounded-lg border text-body-2 text-on-surface-variant">
                {{ currentVersion.proposed_solution || $t('gpms.proposals.sec2Empty') }}
              </div>
            </div>

            <v-row class="mb-4">
              <v-col cols="12" md="6">
                <h4 class="text-subtitle-2 font-weight-black text-primary mb-1">
                  <v-icon start size="18">mdi-cog-sync-outline</v-icon>
                  {{ $t('gpms.proposals.sec3Title') }}
                </h4>
                <div class="bg-surface-variant pa-3 rounded-lg border text-body-2 text-on-surface-variant h-100">
                  {{ currentVersion.methodology || $t('gpms.proposals.sec3Empty') }}
                </div>
              </v-col>

              <v-col cols="12" md="6">
                <h4 class="text-subtitle-2 font-weight-black text-primary mb-1">
                  <v-icon start size="18">mdi-calendar-clock</v-icon>
                  {{ $t('gpms.proposals.sec4Title') }}
                </h4>
                <div class="bg-surface-variant pa-3 rounded-lg border text-body-2 text-on-surface-variant h-100">
                  {{ currentVersion.work_plan || $t('gpms.proposals.sec4Empty') }}
                </div>
              </v-col>
            </v-row>

            <div v-if="currentVersion.reviews && currentVersion.reviews.length" class="mb-4">
              <h4 class="text-subtitle-2 font-weight-black text-primary mb-2">
                <v-icon start size="18">mdi-comment-check-outline</v-icon>
                {{ $t('gpms.proposals.reviewsHistoryTitle', { version: currentVersion.version_number }) }}
              </h4>
              <v-alert
                v-for="rev in currentVersion.reviews"
                :key="rev.id"
                :type="rev.decision === 1 ? 'success' : (rev.decision === 3 ? 'warning' : 'error')"
                variant="tonal"
                density="compact"
                class="mb-2 text-body-2"
              >
                <strong>{{ rev.reviewer_name }} ({{ rev.decision_label }} — {{ $t('gpms.proposals.scoreLabel', { score: rev.score || '-' }) }}):</strong>
                {{ rev.review_notes }}
              </v-alert>
            </div>
          </template>

          <v-divider class="my-6"></v-divider>

          <!-- WORKFLOW DECISION CONSOLE -->
          <v-card v-if="canReviewProposals && ![6, 7, 8].includes(selectedProposal.status)" class="pa-5 rounded-xl border bg-surface-variant">
            <div class="d-flex align-center justify-space-between mb-4">
              <div class="d-flex align-center ga-2">
                <v-icon color="primary">mdi-gavel</v-icon>
                <h3 class="text-subtitle-1 font-weight-bold mb-0">{{ $t('gpms.proposals.decisionConsoleTitle') }}</h3>
              </div>
              <span class="text-caption text-medium-emphasis">{{ $t('gpms.proposals.decisionConsoleSubtitle') }}</span>
            </div>

            <v-tabs v-model="decisionRole" color="primary" density="comfortable" class="mb-4">
              <v-tab value="supervisor" class="font-weight-bold">
                <v-icon start>mdi-account-tie</v-icon>
                {{ $t('gpms.proposals.supervisorTab') }}
              </v-tab>
              <v-tab value="chair" class="font-weight-bold">
                <v-icon start>mdi-seal</v-icon>
                {{ $t('gpms.proposals.chairTab') }}
              </v-tab>
            </v-tabs>

            <!-- Supervisor Panel -->
            <div v-if="decisionRole === 'supervisor'">
              <v-row dense>
                <v-col cols="12" sm="4">
                  <v-select
                    v-model="supervisorDecision"
                    :items="decisionOptions"
                    item-title="title"
                    item-value="value"
                    :label="$t('gpms.proposals.supervisorDecisionLabel')"
                    variant="outlined"
                    density="compact"
                    rounded="lg"
                  ></v-select>
                </v-col>
                <v-col cols="12" sm="4">
                  <v-select
                    v-model="selectedCriteriaSetId"
                    :items="publishedCriteriaSets"
                    :item-title="(c) => pickLocalized(c, 'name', $i18n.locale)"
                    item-value="id"
                    :label="$t('gpms.proposals.criteriaSetLabel')"
                    variant="outlined"
                    density="compact"
                    rounded="lg"
                  ></v-select>
                </v-col>
                <v-col cols="12" sm="4">
                  <v-text-field
                    v-model.number="supervisorScore"
                    :label="$t('gpms.proposals.scoreInputLabel')"
                    type="number"
                    max="100"
                    min="0"
                    variant="outlined"
                    density="compact"
                    rounded="lg"
                  ></v-text-field>
                </v-col>
              </v-row>

              <v-textarea
                v-model="supervisorNotes"
                :label="$t('gpms.proposals.supervisorNotesLabel')"
                variant="outlined"
                density="compact"
                rows="3"
                rounded="lg"
                class="mb-3"
              ></v-textarea>

              <div class="d-flex justify-end">
                <v-btn
                  color="primary"
                  variant="flat"
                  class="font-weight-bold px-6"
                  prepend-icon="mdi-send-check"
                  :loading="actionLoading"
                  @click="submitSupervisorReview"
                >
                  {{ $t('gpms.proposals.submitSupervisorBtn') }}
                </v-btn>
              </div>
            </div>

            <!-- Chair Decision Panel -->
            <div v-else>
              <v-select
                v-model="chairDecision"
                :items="chairDecisionOptions"
                item-title="title"
                item-value="value"
                :label="$t('gpms.proposals.chairDecisionLabel')"
                variant="outlined"
                density="compact"
                rounded="lg"
                class="mb-3"
              ></v-select>

              <v-textarea
                v-model="chairNotes"
                :label="$t('gpms.proposals.chairNotesLabel')"
                variant="outlined"
                density="compact"
                rows="3"
                rounded="lg"
                class="mb-3"
              ></v-textarea>

              <div class="d-flex justify-end">
                <v-btn
                  color="primary"
                  variant="flat"
                  class="font-weight-bold px-6"
                  prepend-icon="mdi-seal-variant"
                  :loading="actionLoading"
                  @click="submitChairDecision"
                >
                  {{ $t('gpms.proposals.submitChairBtn') }}
                </v-btn>
              </div>
            </div>
          </v-card>
        </v-card>
      </v-col>
    </v-row>

    <!-- UPLOAD PROPOSAL VERSION DIALOG -->
    <v-dialog v-model="uploadDialog" max-width="650" persistent>
      <v-card class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-icon class="me-2">mdi-file-upload-outline</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ $t('gpms.proposals.uploadDialogTitle') }}
          </v-toolbar-title>
          <v-spacer></v-spacer>
          <v-btn icon="mdi-close" :aria-label="$t('gpms.common.close')" variant="text" @click="uploadDialog = false"></v-btn>
        </v-toolbar>

        <v-card-text class="pa-6">
          <v-alert type="info" variant="tonal" density="compact" class="mb-4 text-caption">
            {{ $t('gpms.proposals.uploadInfo') }}
          </v-alert>

          <v-select
            v-model="uploadForm.proposal_id"
            :items="proposals"
            item-title="title"
            item-value="id"
            :label="$t('gpms.proposals.existingProposalLabel')"
            variant="outlined"
            density="compact"
            clearable
            rounded="lg"
            class="mb-3"
          ></v-select>

          <v-row dense v-if="!uploadForm.proposal_id">
            <v-col cols="12" sm="6">
              <v-select
                v-model="uploadForm.fk_team"
                :items="teamsList"
                item-title="project_title"
                item-value="id"
                :label="$t('gpms.proposals.teamLabel')"
                variant="outlined"
                density="compact"
                rounded="lg"
                class="mb-3"
              ></v-select>
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="uploadForm.new_title"
                :label="$t('gpms.proposals.newProposalTitleLabel')"
                variant="outlined"
                density="compact"
                rounded="lg"
                class="mb-3"
              ></v-text-field>
            </v-col>
          </v-row>

          <v-file-input
            v-model="uploadForm.pdfFile"
            accept=".pdf,application/pdf"
            :label="$t('gpms.proposals.pdfFileLabel')"
            prepend-icon="mdi-file-pdf-box"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          ></v-file-input>

          <v-textarea
            v-model="uploadForm.problem_statement"
            :label="$t('gpms.proposals.problemStatementLabel')"
            variant="outlined"
            density="compact"
            rows="2"
            rounded="lg"
            class="mb-3"
          ></v-textarea>

          <v-textarea
            v-model="uploadForm.proposed_solution"
            :label="$t('gpms.proposals.proposedSolutionLabel')"
            variant="outlined"
            density="compact"
            rows="2"
            rounded="lg"
            class="mb-3"
          ></v-textarea>

          <v-textarea
            v-model="uploadForm.methodology"
            :label="$t('gpms.proposals.methodologyPlanLabel')"
            variant="outlined"
            density="compact"
            rows="2"
            rounded="lg"
          ></v-textarea>
        </v-card-text>

        <v-divider></v-divider>
        <v-card-actions class="pa-4 d-flex justify-end ga-2">
          <v-btn variant="plain" @click="uploadDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn color="primary" variant="flat" class="font-weight-bold px-6" :loading="actionLoading" @click="submitProposalVersionUpload">
            {{ $t('gpms.proposals.uploadAndSubmitBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- NOTIFICATION SNACKBAR -->
    <v-snackbar v-model="snackbar.show" :color="snackbar.color" timeout="3500" location="bottom start">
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
import { pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  components: { GPMSPageHeader, GPMSStatusBadge, GPMSWorkflowTimeline },
  name: "ProposalReviewWorkflowView",
  data() {
    return {
      loading: false,
      actionLoading: false,
      proposals: [],
      teamsList: [],
      criteriaSets: [],
      selectedProposal: null,
      selectedVersionId: null,
      statusFilter: "all",
      decisionRole: "supervisor",
      supervisorDecision: 1,
      selectedCriteriaSetId: null,
      supervisorScore: 90,
      supervisorNotes: "",
      chairDecision: 1,
      chairNotes: "",
      uploadDialog: false,
      uploadForm: {
        proposal_id: null,
        fk_team: null,
        new_title: "",
        pdfFile: null,
        problem_statement: "",
        proposed_solution: "",
        methodology: "",
      },
      snackbar: { show: false, text: "", color: "success" },
    };
  },
  computed: {
    statusOptions() {
      return [
        { title: this.$t("gpms.projects.allStatuses"), value: "all" },
        { title: this.$t("gpms.status.proposal.2"), value: 2 },
        { title: this.$t("gpms.status.proposal.3"), value: 3 },
        { title: this.$t("gpms.status.proposal.4"), value: 4 },
        { title: this.$t("gpms.status.proposal.5"), value: 5 },
        { title: this.$t("gpms.status.proposal.6"), value: 6 },
        { title: this.$t("gpms.status.proposal.7"), value: 7 },
        { title: this.$t("gpms.status.proposal.8"), value: 8 },
      ];
    },
    decisionOptions() {
      return [
        { title: this.$t("gpms.proposals.supApproveOption"), value: 1 },
        { title: this.$t("gpms.proposals.supChangesOption"), value: 3 },
        { title: this.$t("gpms.proposals.supRejectOption"), value: 2 },
      ];
    },
    chairDecisionOptions() {
      return [
        { title: this.$t("gpms.proposals.chairApproveOption"), value: 1 },
        { title: this.$t("gpms.proposals.chairChangesOption"), value: 3 },
        { title: this.$t("gpms.proposals.chairRejectOption"), value: 2 },
      ];
    },
    canSubmitProposal() {
      const authStore = shared.useAuthStore?.();
      if (!authStore || !authStore.checkPermission("add", "gpms-proposals")) return false;
      const isStudent = Number(this.$state?.fk_user_type) === 2;
      return authStore.isSuperUser || isStudent;
    },
    canReviewProposals() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("edit", "gpms-proposals") : false;
    },
    publishedCriteriaSets() {
      return this.criteriaSets.filter((c) => c.is_published);
    },
    filteredProposals() {
      if (this.statusFilter === "all") return this.proposals;
      return this.proposals.filter((p) => p.status === parseInt(this.statusFilter));
    },
    proposalVersions() {
      return this.selectedProposal?.versions || [];
    },
    currentVersion() {
      if (!this.proposalVersions.length) return null;
      return (
        this.proposalVersions.find((v) => v.id === this.selectedVersionId) ||
        this.proposalVersions[this.proposalVersions.length - 1]
      );
    },
  },
  mounted() {
    this.supervisorNotes = this.$t("gpms.proposals.defaultSupervisorNotes");
    this.chairNotes = this.$t("gpms.proposals.defaultChairNotes");
    this.fetchProposals();
  },
  methods: {
    pickLocalized,
    extractList(res) {
      const d = res?.data?.data || res?.data?.results || res?.data || [];
      return Array.isArray(d) ? d : [];
    },
    async fetchProposals() {
      this.loading = true;
      try {
        const [propRes, critRes, teamRes] = await Promise.all([
          shared.api.get("gpms/proposal/"),
          shared.api.get("gpms/criteria-set/").catch(() => null),
          shared.api.get("gpms/team/").catch(() => null),
        ]);
        this.proposals = this.extractList(propRes);
        this.criteriaSets = this.extractList(critRes);
        this.teamsList = this.extractList(teamRes);

        if (this.publishedCriteriaSets.length > 0 && !this.selectedCriteriaSetId) {
          this.selectedCriteriaSetId = this.publishedCriteriaSets[0].id;
        }

        if (this.selectedProposal) {
          const refreshed = this.proposals.find((p) => p.id === this.selectedProposal.id);
          if (refreshed) this.selectProposal(refreshed);
        } else if (this.proposals.length > 0) {
          this.selectProposal(this.proposals[0]);
        }
      } catch (err) {
        console.error("Error fetching proposals", err);
        this.showToast(this.$t("gpms.proposals.fetchError"), "error");
      } finally {
        this.loading = false;
      }
    },
    selectProposal(proposal) {
      this.selectedProposal = proposal;
      const vers = proposal.versions || [];
      if (vers.length > 0) {
        this.selectedVersionId = vers[vers.length - 1].id;
      } else {
        this.selectedVersionId = null;
      }
    },
    openUploadVersionDialog() {
      this.uploadForm = {
        proposal_id: this.selectedProposal?.id || null,
        fk_team: this.selectedProposal?.fk_team || this.teamsList[0]?.id || null,
        new_title: this.selectedProposal?.title || this.$t("gpms.proposals.defaultProposalTitle"),
        pdfFile: null,
        problem_statement: this.currentVersion?.problem_statement || "",
        proposed_solution: this.currentVersion?.proposed_solution || "",
        methodology: this.currentVersion?.methodology || "",
      };
      this.uploadDialog = true;
    },
    async submitProposalVersionUpload() {
      const fileObj = Array.isArray(this.uploadForm.pdfFile)
        ? this.uploadForm.pdfFile[0]
        : this.uploadForm.pdfFile;

      if (!fileObj) {
        this.showToast(this.$t("gpms.proposals.pdfRequiredWarning"), "warning");
        return;
      }

      this.actionLoading = true;
      try {
        let targetProposalId = this.uploadForm.proposal_id;
        if (!targetProposalId) {
          const createRes = await shared.api.post("gpms/proposal/", {
            fk_team: this.uploadForm.fk_team,
            title: this.uploadForm.new_title || this.$t("gpms.proposals.defaultProposalTitle"),
          });
          targetProposalId = createRes?.data?.data?.id || createRes?.data?.id;
        }

        const fd = new FormData();
        fd.append("file", fileObj);
        fd.append("problem_statement", this.uploadForm.problem_statement || this.$t("gpms.proposals.attachedInPdf"));
        fd.append("proposed_solution", this.uploadForm.proposed_solution || this.$t("gpms.proposals.attachedInPdf"));
        fd.append("methodology", this.uploadForm.methodology || this.$t("gpms.proposals.attachedInPdf"));

        await shared.api.post(`gpms/proposal/${targetProposalId}/submit-version/`, fd, {
          headers: { "Content-Type": "multipart/form-data" },
        });

        this.showToast(this.$t("gpms.proposals.uploadSuccess"), "success");
        this.uploadDialog = false;
        await this.fetchProposals();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.proposals.uploadError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    async downloadProtectedPdf(version) {
      try {
        const res = await shared.api.get(`gpms/proposal-version/${version.id}/download-file/`, {
          responseType: "blob",
        });
        const blob = new Blob([res.data], { type: "application/pdf" });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.setAttribute("download", `proposal_v${version.version_number}.pdf`);
        document.body.appendChild(link);
        link.click();
        link.remove();
      } catch (err) {
        this.showToast(this.$t("gpms.proposals.downloadError"), "error");
      }
    },
    async submitSupervisorReview() {
      if (!this.selectedProposal || !this.currentVersion) return;
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/proposal/${this.selectedProposal.id}/supervisor-review/`, {
          version_id: this.currentVersion.id,
          decision: this.supervisorDecision,
          score: this.supervisorScore,
          criteria_set_id: this.selectedCriteriaSetId,
          review_notes: this.supervisorNotes,
        });
        this.showToast(this.$t("gpms.proposals.supervisorSaved"), "success");
        await this.fetchProposals();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.proposals.supervisorSaveError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    async submitChairDecision() {
      if (!this.selectedProposal || !this.currentVersion) return;
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/proposal/${this.selectedProposal.id}/chair-decision/`, {
          version_id: this.currentVersion.id,
          decision: this.chairDecision,
          reason: this.chairNotes,
        });
        this.showToast(this.$t("gpms.proposals.chairSaved"), "success");
        await this.fetchProposals();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.proposals.chairSaveError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    async reopenRejectedProposal() {
      if (!this.selectedProposal) return;
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/proposal/${this.selectedProposal.id}/reopen/`, {
          reason: this.$t("gpms.proposals.reopenedSuccess"),
        });
        this.showToast(this.$t("gpms.proposals.reopenedSuccess"), "success");
        await this.fetchProposals();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.proposals.reopenError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    getStatusLabel(status) {
      return getStatusMeta("proposal", Number(status), this.$t).label;
    },
    getStatusColor(status) {
      return getStatusMeta("proposal", Number(status)).color;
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
.bg-slate-50 {
  }
</style>
