<template>
  <div class="yearly-roadmap-view gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.roadmap.title')"
      :description="$t('gpms.roadmap.description')"
      icon="mdi-calendar-range"
      show-refresh
      :loading="loading"
      @refresh="fetchAllData"
    >
      <template #actions>
        <v-btn
          v-if="canManageRoadmap && roadmapTemplates.length > 0"
          color="primary"
          variant="tonal"
          prepend-icon="mdi-content-copy"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          @click="openCloneDialog"
        >
          {{ $t('gpms.roadmap.cloneTemplateBtn') }}
        </v-btn>
        <v-btn
          v-if="canAddProgress"
          color="primary"
          variant="flat"
          prepend-icon="mdi-progress-upload"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          :disabled="isStudentUser && !studentOwnTeam"
          @click="openProgressDialog()"
        >
          {{ $t('gpms.roadmap.uploadProgressBtn') }}
        </v-btn>
      </template>

      <v-select
        v-if="roadmaps.length > 1"
        v-model="selectedRoadmapId"
        :items="roadmapOptions"
        item-title="title"
        item-value="value"
        :label="$t('gpms.roadmap.selectRoadmapLabel')"
        prepend-inner-icon="mdi-calendar-multiselect"
        variant="outlined"
        density="compact"
        rounded="lg"
        hide-details
      ></v-select>
    </GPMSPageHeader>

    <!-- ERROR STATE -->
    <GPMSErrorState
      v-if="loadError"
      :title="$t('gpms.roadmap.errorTitle')"
      :message="$t('gpms.roadmap.fetchError')"
      :loading="loading"
      class="mb-6"
      @retry="fetchAllData"
    />

    <!-- LOADING SKELETON -->
    <template v-else-if="loading && !initialized">
      <v-row class="mb-6">
        <v-col cols="12" md="6" v-for="i in 4" :key="`phase-sk-${i}`">
          <v-skeleton-loader type="article" class="rounded-lg border"></v-skeleton-loader>
        </v-col>
      </v-row>
      <v-card class="gpms-card pa-4" elevation="0">
        <v-skeleton-loader type="list-item-three-line@3"></v-skeleton-loader>
      </v-card>
    </template>

    <!-- MAIN CONTENT -->
    <template v-else>
      <!-- PHASES EMPTY STATE -->
      <v-card v-if="sortedPhases.length === 0" class="gpms-card pa-8 text-center mb-6" elevation="0">
        <v-avatar color="surface-variant" size="64" class="mb-3">
          <v-icon size="32" color="secondary">mdi-calendar-blank-outline</v-icon>
        </v-avatar>
        <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.roadmap.emptyPhasesTitle') }}</h3>
        <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.roadmap.emptyPhasesSubtitle') }}</p>
      </v-card>

      <!-- PHASES GRID -->
      <v-row v-else class="mb-6">
        <v-col cols="12" md="6" v-for="(phase, idx) in sortedPhases" :key="phase.id">
          <v-card
            class="phase-card gpms-card h-100 pa-4 pa-md-5 d-flex flex-column"
            :class="{
              'gpms-card--active-phase': resolvePhaseState(phase) === 'current',
              'phase-card--overdue': resolvePhaseState(phase) === 'overdue',
            }"
            elevation="0"
          >
            <div class="gpms-card-header mb-3">
              <div class="d-flex align-center ga-3 min-w-0">
                <v-avatar
                  :color="getPhaseStatusColor(phase)"
                  variant="tonal"
                  size="38"
                  rounded="lg"
                  class="flex-shrink-0"
                >
                  <span class="font-weight-black font-mono">{{ phase.phase_label || ('Q' + (idx + 1)) }}</span>
                </v-avatar>
                <div class="min-w-0">
                  <div class="text-caption text-medium-emphasis font-weight-bold">
                    {{ $t('gpms.roadmap.phaseNumber', { order: phase.order || (idx + 1) }) }}
                  </div>
                  <h3 class="text-subtitle-1 font-weight-bold text-on-surface mb-0">
                    {{ pickLocalized(phase, 'title', $i18n.locale) }}
                  </h3>
                </div>
              </div>

              <v-chip
                size="small"
                :color="getPhaseStatusColor(phase)"
                :variant="resolvePhaseState(phase) === 'current' ? 'flat' : 'tonal'"
                :prepend-icon="getPhaseStatusIcon(phase)"
                label
                class="font-weight-bold flex-shrink-0"
              >
                {{ getPhaseStatusLabel(phase) }}
              </v-chip>
            </div>

            <!-- BiDi-Safe Timeframe Row -->
            <div class="gpms-meta-row mb-3">
              <span class="gpms-meta-row__label">
                <v-icon size="15" color="primary">mdi-calendar-clock</v-icon>
                {{ $t('gpms.roadmap.timeframe') }}
              </span>
              <span class="gpms-meta-row__value text-primary gpms-date-range">
                <template v-if="$i18n.locale === 'ar'">
                  <span>من</span>
                  <span class="gpms-date">{{ formatDateOrFallback(phase.start_date) }}</span>
                  <span>إلى</span>
                  <span class="gpms-date">{{ formatDateOrFallback(phase.end_date) }}</span>
                </template>
                <template v-else>
                  <span class="gpms-date">{{ formatDateOrFallback(phase.start_date) }}</span>
                  <span>–</span>
                  <span class="gpms-date">{{ formatDateOrFallback(phase.end_date) }}</span>
                </template>
              </span>
            </div>

            <div class="flex-grow-1">
              <div class="text-caption font-weight-bold text-medium-emphasis mb-1">
                {{ $t('gpms.roadmap.academicGoal') }}
              </div>
              <p class="text-body-2 text-on-surface mb-0">
                {{ phase.goal || $t('gpms.roadmap.defaultGoal') }}
              </p>
            </div>

            <div
              v-if="canAddProgress && (!isStudentUser || studentOwnTeam)"
              class="d-flex justify-end mt-3 pt-2 border-t"
            >
              <v-btn
                size="x-small"
                color="primary"
                variant="tonal"
                rounded="lg"
                prepend-icon="mdi-progress-upload"
                class="font-weight-bold"
                @click="openProgressDialog(phase.id)"
              >
                {{ $t('gpms.roadmap.uploadForPhaseBtn') }}
              </v-btn>
            </div>
          </v-card>
        </v-col>
      </v-row>

      <!-- TEAM PROGRESS UPDATES SECTION -->
      <v-card class="gpms-card pa-4 pa-md-5" elevation="0">
        <div class="gpms-card-header mb-4">
          <div class="d-flex align-center ga-2 min-w-0">
            <v-avatar color="primary" variant="tonal" size="34" rounded="lg" class="flex-shrink-0">
              <v-icon color="primary" size="18">mdi-chart-timeline-variant</v-icon>
            </v-avatar>
            <h2 class="text-subtitle-1 font-weight-bold mb-0">{{ $t('gpms.roadmap.progressLogTitle') }}</h2>
          </div>
          <v-chip size="small" color="primary" variant="tonal" label class="font-weight-bold">
            {{ $t('gpms.roadmap.updatesCount', { count: progressUpdates.length }) }}
          </v-chip>
        </div>

        <v-alert v-if="progressUpdates.length === 0" type="info" variant="tonal" density="compact" rounded="lg">
          {{ $t('gpms.roadmap.noUpdatesNotice') }}
        </v-alert>

        <v-row v-else>
          <v-col cols="12" md="6" v-for="up in progressUpdates" :key="up.id">
            <v-card class="gpms-card pa-4 h-100 d-flex flex-column" elevation="0">
              <div class="gpms-card-header mb-2">
                <div class="font-weight-bold text-body-1 text-on-surface min-w-0">
                  {{ up.project_title || $t('gpms.teams.teamBadge', { id: up.fk_team }) }}
                </div>
                <div class="d-flex align-center flex-wrap ga-1 flex-shrink-0">
                  <v-chip
                    v-if="up.is_late"
                    size="x-small"
                    color="warning"
                    variant="tonal"
                    label
                    prepend-icon="mdi-clock-alert-outline"
                    class="font-weight-bold"
                  >
                    {{ $t('gpms.roadmap.lateSubmission') }}
                  </v-chip>
                  <GPMSStatusBadge domain="progressUpdate" :value="up.status" :label="up.status_label" />
                </div>
              </div>

              <div class="text-caption text-medium-emphasis font-weight-bold mb-2">
                {{ $t('gpms.roadmap.phaseAndProgress', { label: up.phase_label, title: up.phase_title, percent: up.progress_percent }) }}
              </div>

              <div class="gpms-progress-wrap mb-3">
                <v-progress-linear
                  :model-value="up.progress_percent"
                  :color="Number(up.status) === 2 ? 'success' : Number(up.status) === 4 ? 'error' : 'primary'"
                  bg-color="surface-variant"
                  height="7"
                  rounded
                />
              </div>

              <p class="text-body-2 text-medium-emphasis mb-2">{{ up.description }}</p>

              <!-- Deliverables list -->
              <div v-if="normalizeDeliverables(up.deliverables).length > 0" class="mb-3">
                <div class="text-caption font-weight-bold text-medium-emphasis mb-1">
                  {{ $t('gpms.roadmap.deliverablesHeading') }}
                </div>
                <div class="d-flex flex-wrap ga-1">
                  <v-chip
                    v-for="(item, dIdx) in normalizeDeliverables(up.deliverables)"
                    :key="`deliv-${up.id}-${dIdx}`"
                    size="x-small"
                    color="primary"
                    variant="tonal"
                    label
                    class="text-wrap"
                  >
                    {{ item }}
                  </v-chip>
                </div>
              </div>

              <!-- Submitter + Attachment -->
              <div class="d-flex flex-wrap align-center justify-space-between ga-2 text-caption text-medium-emphasis mb-2 mt-auto">
                <div class="d-flex align-center ga-1 min-w-0">
                  <v-icon size="14">mdi-account-outline</v-icon>
                  <span class="text-truncate">
                    {{ $t('gpms.roadmap.submittedByMeta', { name: up.submitted_by_name || $t('gpms.common.unspecified') }) }}
                  </span>
                  <span v-if="up.created_at" class="gpms-date ms-1">· {{ formatDateOrFallback(up.created_at) }}</span>
                </div>

                <v-btn
                  v-if="up.attachment"
                  size="x-small"
                  color="primary"
                  variant="tonal"
                  rounded="lg"
                  prepend-icon="mdi-download"
                  class="font-weight-bold"
                  :loading="downloadingId === up.id"
                  @click="downloadAttachment(up)"
                >
                  {{ $t('gpms.roadmap.downloadAttachmentBtn') }}
                </v-btn>
              </div>

              <div v-if="up.supervisor_feedback" class="gpms-inner-panel text-caption mb-2">
                <strong class="text-on-surface">{{ $t('gpms.roadmap.supervisorNotes', { reviewer: up.reviewed_by_name }) }}</strong>
                <span class="ms-1 text-medium-emphasis">{{ up.supervisor_feedback }}</span>
              </div>

              <div v-if="[1, 3].includes(Number(up.status)) && canReviewProgress" class="d-flex justify-end flex-wrap ga-2 mt-2 pt-2 border-t">
                <v-btn size="small" color="success" variant="flat" rounded="lg" prepend-icon="mdi-check" @click="openReviewDialog(up, 2)">
                  {{ $t('gpms.roadmap.approveShortBtn') }}
                </v-btn>
                <v-btn size="small" color="warning" variant="tonal" rounded="lg" prepend-icon="mdi-pencil-outline" @click="openReviewDialog(up, 3)">
                  {{ $t('gpms.roadmap.requestCompletionBtn') }}
                </v-btn>
                <v-btn size="small" color="error" variant="outlined" rounded="lg" prepend-icon="mdi-close" @click="openReviewDialog(up, 4)">
                  {{ $t('gpms.roadmap.rejectBtn') }}
                </v-btn>
              </div>
            </v-card>
          </v-col>
        </v-row>
      </v-card>
    </template>

    <!-- SUBMIT PROGRESS UPDATE DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="progressDialog"
      :title="$t('gpms.roadmap.dialogTitle')"
      width="620"
      height="auto"
    >
      <v-alert
        v-if="isStudentUser && !studentOwnTeam"
        type="warning"
        variant="tonal"
        density="compact"
        rounded="lg"
        class="mb-4"
      >
        {{ $t('gpms.roadmap.noStudentTeamWarning') }}
      </v-alert>

      <v-select
        v-model="progressForm.fk_team"
        :items="selectableTeams"
        :item-title="(t) => t.project_title || $t('gpms.teams.teamBadge', { id: t.id })"
        item-value="id"
        :label="$t('gpms.roadmap.teamLabel')"
        :readonly="isStudentUser"
        :disabled="isStudentUser"
        :hint="isStudentUser && studentOwnTeam ? $t('gpms.roadmap.teamLockedHint') : ''"
        :persistent-hint="Boolean(isStudentUser && studentOwnTeam)"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      ></v-select>

      <v-select
        v-model="progressForm.fk_yearly_roadmap_phase"
        :items="sortedPhases"
        :item-title="(p) => `${p.phase_label ? p.phase_label + ' — ' : ''}${pickLocalized(p, 'title', $i18n.locale)}`"
        item-value="id"
        :label="$t('gpms.roadmap.phaseLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      ></v-select>

      <v-row dense class="mb-1">
        <v-col cols="12" sm="6">
          <v-select
            v-model="progressForm.deliverable_type"
            :items="deliverableTypeOptions"
            item-title="title"
            item-value="value"
            :label="$t('gpms.roadmap.deliverableTypeLabel')"
            variant="outlined"
            density="compact"
            rounded="lg"
            clearable
          ></v-select>
        </v-col>
        <v-col cols="12" sm="6">
          <v-text-field
            v-model.number="progressForm.progress_percent"
            :label="$t('gpms.roadmap.progressPercentLabel')"
            type="number"
            min="0"
            max="100"
            suffix="%"
            variant="outlined"
            density="compact"
            rounded="lg"
          ></v-text-field>
        </v-col>
      </v-row>

      <v-textarea
        v-model="progressForm.description"
        :label="$t('gpms.roadmap.progressDescLabel')"
        variant="outlined"
        density="compact"
        rows="3"
        rounded="lg"
        class="mb-3"
      ></v-textarea>

      <v-textarea
        v-model="progressForm.deliverables_text"
        :label="$t('gpms.roadmap.deliverablesLabel')"
        :placeholder="$t('gpms.roadmap.deliverablesPlaceholder')"
        variant="outlined"
        density="compact"
        rows="2"
        rounded="lg"
        class="mb-3"
      ></v-textarea>

      <v-file-input
        v-model="progressForm.attachment"
        :label="$t('gpms.roadmap.attachmentLabel')"
        :hint="$t('gpms.roadmap.attachmentHint')"
        persistent-hint
        accept=".pdf,.doc,.docx,.png,.jpg,.jpeg,.zip"
        prepend-icon=""
        prepend-inner-icon="mdi-paperclip"
        variant="outlined"
        density="compact"
        rounded="lg"
        show-size
        clearable
      ></v-file-input>

      <template #actions>
        <v-btn variant="text" @click="progressDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn
          color="primary"
          variant="flat"
          rounded="lg"
          class="font-weight-bold px-6"
          :disabled="isStudentUser && !studentOwnTeam"
          :loading="saving"
          @click="submitProgressUpdate"
        >
          {{ $t('gpms.roadmap.sendProgressBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- SUPERVISOR REVIEW DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="reviewDialog"
      :title="$t('gpms.roadmap.reviewDialogTitle')"
      width="580"
      height="auto"
    >
      <template v-if="reviewTarget">
        <div class="gpms-inner-panel mb-4">
          <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-1">
            <strong class="text-body-2 text-on-surface">
              {{ reviewTarget.project_title || $t('gpms.teams.teamBadge', { id: reviewTarget.fk_team }) }}
            </strong>
            <v-chip
              v-if="reviewTarget.is_late"
              size="x-small"
              color="warning"
              variant="tonal"
              label
              prepend-icon="mdi-clock-alert-outline"
              class="font-weight-bold"
            >
              {{ $t('gpms.roadmap.lateSubmission') }}
            </v-chip>
          </div>
          <div class="text-caption text-medium-emphasis">
            {{ $t('gpms.roadmap.phaseAndProgress', { label: reviewTarget.phase_label, title: reviewTarget.phase_title, percent: reviewTarget.progress_percent }) }}
          </div>
          <p class="text-body-2 text-medium-emphasis mt-2 mb-0">{{ reviewTarget.description }}</p>
        </div>

        <div class="text-caption font-weight-bold text-medium-emphasis mb-2">
          {{ $t('gpms.roadmap.reviewDecisionLabel') }}
        </div>
        <div class="d-flex flex-wrap ga-2 mb-4">
          <v-btn
            size="small"
            color="success"
            :variant="reviewForm.status === 2 ? 'flat' : 'tonal'"
            rounded="lg"
            prepend-icon="mdi-check-circle-outline"
            class="font-weight-bold"
            @click="reviewForm.status = 2"
          >
            {{ $t('gpms.roadmap.approveShortBtn') }}
          </v-btn>
          <v-btn
            size="small"
            color="warning"
            :variant="reviewForm.status === 3 ? 'flat' : 'tonal'"
            rounded="lg"
            prepend-icon="mdi-pencil-outline"
            class="font-weight-bold"
            @click="reviewForm.status = 3"
          >
            {{ $t('gpms.roadmap.requestCompletionBtn') }}
          </v-btn>
          <v-btn
            size="small"
            color="error"
            :variant="reviewForm.status === 4 ? 'flat' : 'tonal'"
            rounded="lg"
            prepend-icon="mdi-close-circle-outline"
            class="font-weight-bold"
            @click="reviewForm.status = 4"
          >
            {{ $t('gpms.roadmap.rejectBtn') }}
          </v-btn>
        </div>

        <v-textarea
          v-model="reviewForm.supervisor_feedback"
          :label="`${$t('gpms.roadmap.feedbackLabel')} *`"
          :placeholder="$t('gpms.roadmap.feedbackRequiredPlaceholder')"
          :error-messages="reviewFeedbackError"
          variant="outlined"
          density="compact"
          rows="4"
          rounded="lg"
          @update:model-value="reviewFeedbackError = ''"
        ></v-textarea>
      </template>

      <template #actions>
        <v-btn variant="text" @click="reviewDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn
          :color="reviewForm.status === 2 ? 'success' : reviewForm.status === 4 ? 'error' : 'warning'"
          variant="flat"
          rounded="lg"
          class="font-weight-bold px-6"
          :loading="reviewing"
          @click="submitReview"
        >
          {{ $t('gpms.roadmap.submitReviewBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- CLONE ROADMAP TEMPLATE DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="cloneDialog"
      :title="$t('gpms.roadmap.cloneTemplateBtn')"
      width="520"
      height="auto"
    >
      <v-select
        v-model="cloneForm.template_id"
        :items="roadmapTemplates"
        :item-title="(t) => pickLocalized(t, 'title', $i18n.locale)"
        item-value="id"
        :label="$t('gpms.roadmap.templateLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      ></v-select>
      <v-select
        v-model="cloneForm.fk_academic_year_id"
        :items="academicYearOptions"
        item-title="title"
        item-value="value"
        :label="$t('gpms.settings.approvedAcademicYearLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        hide-details
      ></v-select>

      <template #actions>
        <v-btn variant="text" @click="cloneDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn
          color="primary"
          variant="flat"
          rounded="lg"
          class="font-weight-bold px-5"
          :disabled="!cloneForm.template_id || !cloneForm.fk_academic_year_id"
          :loading="saving"
          @click="submitCloneRoadmap"
        >
          {{ $t('gpms.common.save') }}
        </v-btn>
      </template>
    </custom-dialog>
  </div>
</template>

<script>
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import { formatStandardDate, notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

const ALLOWED_ATTACHMENT_EXTS = [".pdf", ".doc", ".docx", ".png", ".jpg", ".jpeg", ".zip"];
const MAX_ATTACHMENT_BYTES = 15 * 1024 * 1024;
const DELIVERABLE_TYPE_KEYS = [
  "progress_report",
  "prototype",
  "source_code",
  "design_doc",
  "documentation",
  "other",
];

export default {
  name: "YearlyRoadmapGanttView",
  components: { GPMSErrorState, GPMSPageHeader, GPMSStatusBadge },
  data() {
    return {
      loading: false,
      initialized: false,
      loadError: false,
      saving: false,
      reviewing: false,
      downloadingId: null,
      roadmaps: [],
      selectedRoadmapId: null,
      roadmapTemplates: [],
      phases: [],
      progressUpdates: [],
      teamsList: [],
      academicYearsList: [],
      currentUser: null,
      policies: {},
      progressDialog: false,
      progressForm: {
        fk_team: null,
        fk_yearly_roadmap_phase: null,
        deliverable_type: "progress_report",
        progress_percent: 80,
        description: "",
        deliverables_text: "",
        attachment: null,
      },
      reviewDialog: false,
      reviewTarget: null,
      reviewForm: {
        status: 2,
        supervisor_feedback: "",
      },
      reviewFeedbackError: "",
      cloneDialog: false,
      cloneForm: {
        template_id: null,
        fk_academic_year_id: null,
      },
    };
  },
  computed: {
    isStudentUser() {
      const authStore = shared.useAuthStore?.();
      if (authStore?.isSuperUser || this.currentUser?.is_central) return false;
      return Boolean(this.currentUser?.student_profile) || Number(this.$state?.fk_user_type) === 2;
    },
    studentOwnTeam() {
      if (!this.teamsList.length) return null;
      const activeStatuses = [4, 5];
      const byRepActive = this.teamsList.find(
        (t) => t.is_current_user_representative && activeStatuses.includes(Number(t.status))
      );
      if (byRepActive) return byRepActive;

      const byRepAny = this.teamsList.find(
        (t) => t.is_current_user_representative && ![7, 8].includes(Number(t.status))
      );
      if (byRepAny) return byRepAny;

      const byMemberActive = this.teamsList.find(
        (t) => t.is_current_user_member && activeStatuses.includes(Number(t.status))
      );
      if (byMemberActive) return byMemberActive;

      const byMemberAny = this.teamsList.find(
        (t) => t.is_current_user_member && ![7, 8].includes(Number(t.status))
      );
      if (byMemberAny) return byMemberAny;

      const studentId = this.currentUser?.student_profile?.student_id;
      if (studentId) {
        return (
          this.teamsList.find(
            (t) =>
              ![7, 8].includes(Number(t.status)) &&
              Array.isArray(t.members) &&
              t.members.some((m) => Number(m.fk_student_id) === Number(studentId) && Number(m.status) === 1)
          ) || null
        );
      }
      return null;
    },
    selectableTeams() {
      if (this.isStudentUser) {
        return this.studentOwnTeam ? [this.studentOwnTeam] : [];
      }
      return this.teamsList;
    },
    canAddProgress() {
      const authStore = shared.useAuthStore?.();
      if (!authStore || !authStore.checkPermission("add", "gpms-team-progress-updates")) return false;
      return authStore.isSuperUser || this.isStudentUser;
    },
    canReviewProgress() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("edit", "gpms-team-progress-updates") : false;
    },
    canManageRoadmap() {
      const authStore = shared.useAuthStore?.();
      return authStore
        ? authStore.checkPermission("add", "gpms-yearly-roadmaps") || authStore.isSuperUser
        : false;
    },
    roadmapOptions() {
      return this.roadmaps.map((r) => ({
        value: r.id,
        title: `${r.template_name || r.template_title || this.$t("gpms.roadmap.title")} — ${r.academic_year_name || r.fk_academic_year_id}${r.branch_name ? ` (${r.branch_name})` : ""}`,
      }));
    },
    academicYearOptions() {
      return this.academicYearsList.map((y) => ({
        title: `${y.label} (${y.id})`,
        value: Number(y.id),
      }));
    },
    deliverableTypeOptions() {
      return DELIVERABLE_TYPE_KEYS.map((key) => ({
        value: key,
        title: this.$t(`gpms.roadmap.deliverableTypes.${key}`),
      }));
    },
    sortedPhases() {
      let source = this.phases;
      if (this.selectedRoadmapId) {
        const byRoadmap = this.phases.filter(
          (p) => Number(p.fk_yearly_roadmap) === Number(this.selectedRoadmapId)
        );
        if (byRoadmap.length) source = byRoadmap;
      }
      return [...source].sort((a, b) => (a.order || 0) - (b.order || 0));
    },
  },
  mounted() {
    this.fetchAllData();
  },
  methods: {
    pickLocalized,
    formatDateOrFallback(value) {
      const formatted = formatStandardDate(value);
      return formatted === "—" ? this.$t("gpms.common.unspecified") : formatted;
    },
    extractList(res) {
      const d = res?.data?.data || res?.data?.results || res?.data || [];
      return Array.isArray(d) ? d : [];
    },
    normalizeDeliverables(raw) {
      if (!raw) return [];
      if (Array.isArray(raw)) {
        return raw
          .map((item) => {
            if (typeof item === "string") return item.trim();
            if (item && typeof item === "object") {
              return item.title || item.label || item.name || JSON.stringify(item);
            }
            return String(item || "").trim();
          })
          .filter(Boolean);
      }
      if (typeof raw === "string") {
        return raw
          .split(/\r?\n|,/)
          .map((s) => s.trim())
          .filter(Boolean);
      }
      return [];
    },
    async fetchAllData() {
      this.loading = true;
      this.loadError = false;
      try {
        const [rmRes, tplRes, phRes, upRes, tmRes, lookRes] = await Promise.allSettled([
          shared.api.get("gpms/yearly-roadmap/"),
          shared.api.get("gpms/roadmap-template/"),
          shared.api.get("gpms/yearly-roadmap-phase/"),
          shared.api.get("gpms/team-progress-update/"),
          shared.api.get("gpms/team/"),
          shared.api.get("gpms/ums-lookups/"),
        ]);

        const phasesFailed = phRes.status === "rejected";
        const roadmapsFailed = rmRes.status === "rejected";
        if (phasesFailed && roadmapsFailed) {
          this.loadError = true;
          this.showToast(this.$t("gpms.roadmap.fetchError"), "error");
          return;
        }

        this.roadmaps = rmRes.status === "fulfilled" ? this.extractList(rmRes.value) : [];
        this.roadmapTemplates = tplRes.status === "fulfilled" ? this.extractList(tplRes.value) : [];
        this.phases = phRes.status === "fulfilled" ? this.extractList(phRes.value) : [];
        this.progressUpdates = upRes.status === "fulfilled" ? this.extractList(upRes.value) : [];
        this.teamsList = tmRes.status === "fulfilled" ? this.extractList(tmRes.value) : [];

        if (lookRes.status === "fulfilled") {
          const lookData = lookRes.value?.data?.data || {};
          this.academicYearsList = Array.isArray(lookData.academic_years) ? lookData.academic_years : [];
          this.currentUser = lookData.current_user || null;
          this.policies = lookData.policies || {};
        }

        if (this.roadmaps.length && !this.roadmaps.some((r) => Number(r.id) === Number(this.selectedRoadmapId))) {
          this.selectedRoadmapId = this.roadmaps[0].id;
        }
        this.initialized = true;
      } catch (err) {
        console.error("Error fetching roadmap data", err);
        this.loadError = true;
        this.showToast(this.$t("gpms.roadmap.fetchError"), "error");
      } finally {
        this.loading = false;
      }
    },
    openCloneDialog() {
      const preferredYear =
        Number(this.policies?.current_academic_year_id) ||
        (this.academicYearsList[0] ? Number(this.academicYearsList[0].id) : null);
      this.cloneForm = {
        template_id: this.roadmapTemplates[0]?.id || null,
        fk_academic_year_id: preferredYear,
      };
      this.cloneDialog = true;
    },
    async submitCloneRoadmap() {
      if (!this.cloneForm.template_id || !this.cloneForm.fk_academic_year_id) {
        this.showToast(this.$t("gpms.roadmap.cloneValidationRequired"), "warning");
        return;
      }
      this.saving = true;
      try {
        await shared.api.post(`gpms/roadmap-template/${this.cloneForm.template_id}/clone-to-yearly/`, {
          fk_academic_year_id: Number(this.cloneForm.fk_academic_year_id),
        });
        this.showToast(this.$t("gpms.common.savedSuccess"), "success");
        this.cloneDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.roadmap.uploadError");
        this.showToast(msg, "error");
      } finally {
        this.saving = false;
      }
    },
    openProgressDialog(phaseId = null) {
      let defaultTeamId = null;
      if (this.isStudentUser) {
        defaultTeamId = this.studentOwnTeam?.id || null;
      } else {
        const activeTeam = this.teamsList.find((t) => [4, 5].includes(Number(t.status)));
        defaultTeamId = activeTeam?.id || this.teamsList[0]?.id || null;
      }

      const currentPhase = this.sortedPhases.find((p) => this.resolvePhaseState(p) === "current");
      this.progressForm = {
        fk_team: defaultTeamId,
        fk_yearly_roadmap_phase: phaseId || currentPhase?.id || this.sortedPhases[0]?.id || null,
        deliverable_type: "progress_report",
        progress_percent: 80,
        description: "",
        deliverables_text: "",
        attachment: null,
      };
      this.progressDialog = true;
    },
    extractSelectedFile(fileModel) {
      if (!fileModel) return null;
      if (Array.isArray(fileModel)) return fileModel[0] || null;
      return fileModel;
    },
    validateAttachment(fileObj) {
      if (!fileObj) return true;
      const name = String(fileObj.name || "").toLowerCase();
      const hasValidExt = ALLOWED_ATTACHMENT_EXTS.some((ext) => name.endsWith(ext));
      if (!hasValidExt) {
        this.showToast(this.$t("gpms.roadmap.invalidFileType"), "warning");
        return false;
      }
      if (fileObj.size > MAX_ATTACHMENT_BYTES) {
        this.showToast(this.$t("gpms.roadmap.fileTooLarge"), "warning");
        return false;
      }
      return true;
    },
    async submitProgressUpdate() {
      if (
        !this.progressForm.fk_team ||
        !this.progressForm.fk_yearly_roadmap_phase ||
        !String(this.progressForm.description || "").trim()
      ) {
        this.showToast(this.$t("gpms.roadmap.validationRequired"), "warning");
        return;
      }

      const fileObj = this.extractSelectedFile(this.progressForm.attachment);
      if (!this.validateAttachment(fileObj)) return;

      const deliverablesList = [];
      if (this.progressForm.deliverable_type) {
        deliverablesList.push(
          this.$t(`gpms.roadmap.deliverableTypes.${this.progressForm.deliverable_type}`)
        );
      }
      const extraLines = String(this.progressForm.deliverables_text || "")
        .split(/\r?\n/)
        .map((line) => line.trim())
        .filter(Boolean);
      deliverablesList.push(...extraLines);

      const percent = Math.max(0, Math.min(100, Number(this.progressForm.progress_percent) || 0));

      this.saving = true;
      try {
        if (fileObj) {
          const fd = new FormData();
          fd.append("fk_team", String(this.progressForm.fk_team));
          fd.append("fk_yearly_roadmap_phase", String(this.progressForm.fk_yearly_roadmap_phase));
          fd.append("progress_percent", String(percent));
          fd.append("description", String(this.progressForm.description).trim());
          fd.append("deliverables", JSON.stringify(deliverablesList));
          fd.append("attachment", fileObj);
          await shared.api.post("gpms/team-progress-update/", fd, {
            headers: { "Content-Type": "multipart/form-data" },
          });
        } else {
          await shared.api.post("gpms/team-progress-update/", {
            fk_team: this.progressForm.fk_team,
            fk_yearly_roadmap_phase: this.progressForm.fk_yearly_roadmap_phase,
            progress_percent: percent,
            description: String(this.progressForm.description).trim(),
            deliverables: deliverablesList,
          });
        }

        this.showToast(this.$t("gpms.roadmap.uploadSuccess"), "success");
        this.progressDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.roadmap.uploadError");
        this.showToast(msg, "error");
      } finally {
        this.saving = false;
      }
    },
    resolveAttachmentUrl(rawUrl) {
      const base = shared.api?.defaults?.baseURL || window.location.origin;
      try {
        return new URL(rawUrl, base).href;
      } catch {
        return rawUrl;
      }
    },
    extractFilename(rawUrl, fallback) {
      try {
        const pathname = new URL(rawUrl, window.location.origin).pathname;
        const segment = pathname.split("/").filter(Boolean).pop();
        return segment ? decodeURIComponent(segment) : fallback;
      } catch {
        return fallback;
      }
    },
    async downloadAttachment(up) {
      if (!up?.attachment) return;
      this.downloadingId = up.id;
      let objectUrl = null;
      try {
        const targetUrl = this.resolveAttachmentUrl(up.attachment);
        const res = await shared.api.get(targetUrl, { responseType: "blob" });
        const contentType = res.headers?.["content-type"] || res.data?.type || "application/octet-stream";
        const blob = new Blob([res.data], { type: contentType });
        objectUrl = window.URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = objectUrl;
        link.setAttribute("download", this.extractFilename(up.attachment, `progress_update_${up.id}`));
        document.body.appendChild(link);
        link.click();
        link.remove();
      } catch (err) {
        console.error("Error downloading progress attachment", err);
        this.showToast(this.$t("gpms.roadmap.downloadError"), "error");
      } finally {
        this.downloadingId = null;
        if (objectUrl) {
          setTimeout(() => window.URL.revokeObjectURL(objectUrl), 1000);
        }
      }
    },
    openReviewDialog(up, initialStatus = 2) {
      this.reviewTarget = up;
      this.reviewForm = {
        status: initialStatus,
        supervisor_feedback: "",
      };
      this.reviewFeedbackError = "";
      this.reviewDialog = true;
    },
    async submitReview() {
      if (!this.reviewTarget) return;
      const feedback = String(this.reviewForm.supervisor_feedback || "").trim();
      if (!feedback) {
        this.reviewFeedbackError = this.$t("gpms.roadmap.feedbackRequiredError");
        this.showToast(this.$t("gpms.roadmap.feedbackRequiredError"), "warning");
        return;
      }
      this.reviewing = true;
      try {
        await shared.api.post(`gpms/team-progress-update/${this.reviewTarget.id}/review/`, {
          status: this.reviewForm.status,
          supervisor_feedback: feedback,
        });
        this.showToast(this.$t("gpms.roadmap.reviewSaved"), "success");
        this.reviewDialog = false;
        this.reviewTarget = null;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.roadmap.reviewError");
        this.showToast(msg, "error");
      } finally {
        this.reviewing = false;
      }
    },
    resolvePhaseState(phase) {
      const approvedForPhase = this.progressUpdates.some(
        (u) => Number(u.fk_yearly_roadmap_phase) === Number(phase.id) && Number(u.status) === 2
      );
      if (approvedForPhase) return "completed";

      const today = new Date().toISOString().slice(0, 10);
      const start = phase.start_date ? String(phase.start_date).slice(0, 10) : null;
      const end = phase.end_date ? String(phase.end_date).slice(0, 10) : null;

      if (end && today > end) return "overdue";
      if (start && end && today >= start && today <= end) return "current";
      if (start && !end && today >= start) return "current";
      return "upcoming";
    },
    getPhaseStatusLabel(phase) {
      const state = this.resolvePhaseState(phase);
      if (state === "completed") return this.$t("gpms.roadmap.phaseCompleted");
      if (state === "overdue") return this.$t("gpms.roadmap.phaseOverdue");
      if (state === "current") return this.$t("gpms.roadmap.phaseCurrent");
      return this.$t("gpms.roadmap.phaseUpcoming");
    },
    getPhaseStatusColor(phase) {
      const state = this.resolvePhaseState(phase);
      if (state === "completed") return "success";
      if (state === "overdue") return "warning";
      if (state === "current") return "primary";
      return "secondary";
    },
    getPhaseStatusIcon(phase) {
      const state = this.resolvePhaseState(phase);
      if (state === "completed") return "mdi-check-circle-outline";
      if (state === "overdue") return "mdi-clock-alert-outline";
      if (state === "current") return "mdi-play-circle-outline";
      return "mdi-calendar-clock-outline";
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

.phase-card--overdue {
  border-inline-start: 3px solid rgb(var(--v-theme-warning));
}
</style>
