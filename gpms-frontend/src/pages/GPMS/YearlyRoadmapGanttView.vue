<template>
  <div class="yearly-roadmap-view pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- Header -->
    <GPMSPageHeader
      :title="$t('gpms.roadmap.title')"
      :description="$t('gpms.roadmap.description')"
      icon="mdi-calendar-range"
    >
      <template #actions>
        <v-btn
          v-if="canAddProgress"
          color="primary"
          variant="flat"
          prepend-icon="mdi-progress-upload"
          rounded="lg"
          class="font-weight-bold"
          @click="openProgressDialog"
        >
          {{ $t('gpms.roadmap.uploadProgressBtn') }}
        </v-btn>
        <v-btn icon="mdi-refresh" :aria-label="$t('gpms.common.refreshData')" variant="tonal" rounded="lg" :loading="loading" @click="fetchAllData"></v-btn>
      </template>
    </GPMSPageHeader>

    <!-- PHASES GANTT / TIMELINE GRID -->
    <v-row class="mb-6">
      <v-col cols="12" md="6" v-for="(phase, idx) in sortedPhases" :key="phase.id">
        <v-card class="phase-card rounded-xl border elevation-1 h-100 pa-5 bg-surface d-flex flex-column" hover>
          <div class="d-flex align-center justify-space-between mb-3">
            <div class="d-flex align-center ga-2">
              <v-avatar color="surface-variant" size="38" rounded="lg">
                <span class="font-weight-black text-primary font-mono">{{ phase.phase_label || ('Q' + (idx + 1)) }}</span>
              </v-avatar>
              <div>
                <span class="text-caption text-medium-emphasis font-weight-bold">{{ $t('gpms.roadmap.phaseNumber', { order: phase.order || (idx + 1) }) }}</span>
                <h3 class="text-subtitle-1 font-weight-black text-on-surface mb-0">{{ pickLocalized(phase, 'title', $i18n.locale) }}</h3>
              </div>
            </div>

            <v-chip size="small" :color="getPhaseStatusColor(phase)" variant="flat" class="font-weight-bold">
              {{ getPhaseStatusLabel(phase) }}
            </v-chip>
          </div>

          <div class="pa-3 rounded-lg bg-surface-variant border mb-3 d-flex align-center justify-space-between">
            <div class="d-flex align-center ga-2 text-caption font-weight-bold text-on-surface-variant">
              <v-icon size="16" color="primary">mdi-calendar-clock</v-icon>
              <span>{{ $t('gpms.roadmap.timeframe') }}</span>
            </div>
            <span class="text-caption font-mono font-weight-black text-primary">
              {{ phase.start_date || '2026-09-01' }} ➔ {{ phase.end_date || '2026-12-31' }}
            </span>
          </div>

          <div class="flex-grow-1 mb-3">
            <div class="text-caption font-weight-bold text-medium-emphasis mb-1">{{ $t('gpms.roadmap.academicGoal') }}</div>
            <p class="text-body-2 text-on-surface-variant mb-0">
              {{ phase.goal || $t('gpms.roadmap.defaultGoal') }}
            </p>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- TEAM PROGRESS UPDATES SECTION -->
    <v-card class="rounded-xl border elevation-1 pa-5 bg-surface">
      <div class="d-flex align-center justify-space-between mb-4">
        <div class="d-flex align-center ga-2">
          <v-icon color="primary">mdi-chart-timeline-variant</v-icon>
          <h2 class="text-h6 font-weight-black mb-0">{{ $t('gpms.roadmap.progressLogTitle') }}</h2>
        </div>
        <v-chip size="small" color="primary" variant="tonal" class="font-weight-bold">
          {{ $t('gpms.roadmap.updatesCount', { count: progressUpdates.length }) }}
        </v-chip>
      </div>

      <v-alert v-if="progressUpdates.length === 0" type="info" variant="tonal" density="compact">
        {{ $t('gpms.roadmap.noUpdatesNotice') }}
      </v-alert>

      <v-row v-else>
        <v-col cols="12" md="6" v-for="up in progressUpdates" :key="up.id">
          <v-card class="rounded-xl border pa-4 h-100" variant="outlined">
            <div class="d-flex align-center justify-space-between mb-2">
              <div class="font-weight-bold text-body-1">{{ up.project_title || $t('gpms.teams.teamBadge', { id: up.fk_team }) }}</div>
              <GPMSStatusBadge domain="progressUpdate" :value="up.status" :label="up.status_label" />
            </div>
            <div class="text-caption text-primary font-weight-bold mb-2">
              {{ $t('gpms.roadmap.phaseAndProgress', { label: up.phase_label, title: up.phase_title, percent: up.progress_percent }) }}
            </div>
            <v-progress-linear :model-value="up.progress_percent" color="primary" height="8" rounded class="mb-3"></v-progress-linear>
            <p class="text-body-2 text-on-surface-variant mb-2">{{ up.description }}</p>

            <div v-if="up.supervisor_feedback" class="pa-2 rounded bg-surface-variant text-caption text-primary mb-2">
              <strong>{{ $t('gpms.roadmap.supervisorNotes', { reviewer: up.reviewed_by_name }) }}</strong> {{ up.supervisor_feedback }}
            </div>

            <div v-if="up.status === 1 && canReviewProgress" class="d-flex justify-end ga-2 mt-2">
              <v-btn size="x-small" color="success" variant="flat" @click="reviewUpdate(up, 2)">
                {{ $t('gpms.roadmap.approveProgressBtn') }}
              </v-btn>
              <v-btn size="x-small" color="warning" variant="outlined" @click="reviewUpdate(up, 3)">
                {{ $t('gpms.roadmap.requestCompletionBtn') }}
              </v-btn>
            </div>
          </v-card>
        </v-col>
      </v-row>
    </v-card>

    <!-- SUBMIT PROGRESS UPDATE DIALOG -->
    <v-dialog v-model="progressDialog" max-width="580">
      <v-card class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-toolbar-title class="font-weight-bold text-subtitle-1">{{ $t('gpms.roadmap.dialogTitle') }}</v-toolbar-title>
        </v-toolbar>
        <v-card-text class="pa-6">
          <v-select
            v-model="progressForm.fk_team"
            :items="teamsList"
            item-title="project_title"
            item-value="id"
            :label="$t('gpms.roadmap.teamLabel')"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          ></v-select>
          <v-select
            v-model="progressForm.fk_yearly_roadmap_phase"
            :items="sortedPhases"
            :item-title="(p) => pickLocalized(p, 'title', $i18n.locale)"
            item-value="id"
            :label="$t('gpms.roadmap.phaseLabel')"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          ></v-select>
          <v-text-field
            v-model.number="progressForm.progress_percent"
            :label="$t('gpms.roadmap.progressPercentLabel')"
            type="number"
            min="0"
            max="100"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          ></v-text-field>
          <v-textarea
            v-model="progressForm.description"
            :label="$t('gpms.roadmap.progressDescLabel')"
            variant="outlined"
            density="compact"
            rows="3"
            rounded="lg"
          ></v-textarea>
        </v-card-text>
        <v-divider></v-divider>
        <v-card-actions class="pa-4 d-flex justify-end ga-2">
          <v-btn variant="plain" @click="progressDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn color="primary" variant="flat" class="font-weight-bold px-6" :loading="saving" @click="submitProgressUpdate">
            {{ $t('gpms.roadmap.sendProgressBtn') }}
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
import { pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  components: { GPMSPageHeader, GPMSStatusBadge, GPMSWorkflowTimeline },
  name: "YearlyRoadmapGanttView",
  data() {
    return {
      loading: false,
      saving: false,
      phases: [],
      progressUpdates: [],
      teamsList: [],
      progressDialog: false,
      progressForm: {
        fk_team: null,
        fk_yearly_roadmap_phase: null,
        progress_percent: 80,
        description: "",
      },
      snackbar: { show: false, text: "", color: "success" },
    };
  },
  computed: {
    canAddProgress() {
      const authStore = shared.useAuthStore?.();
      if (!authStore || !authStore.checkPermission("add", "gpms-team-progress-updates")) return false;
      const isStudent = Number(this.$state?.fk_user_type) === 2;
      return authStore.isSuperUser || isStudent;
    },
    canReviewProgress() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("edit", "gpms-team-progress-updates") : false;
    },
    sortedPhases() {
      return [...this.phases].sort((a, b) => (a.order || 0) - (b.order || 0));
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
        const [phRes, upRes, tmRes] = await Promise.all([
          shared.api.get("gpms/yearly-roadmap-phase/"),
          shared.api.get("gpms/team-progress-update/").catch(() => null),
          shared.api.get("gpms/team/").catch(() => null),
        ]);
        this.phases = this.extractList(phRes);
        this.progressUpdates = this.extractList(upRes);
        this.teamsList = this.extractList(tmRes);
      } catch (err) {
        console.error("Error fetching roadmap data", err);
        this.showToast(this.$t("gpms.roadmap.fetchError"), "error");
      } finally {
        this.loading = false;
      }
    },
    openProgressDialog() {
      this.progressForm = {
        fk_team: this.teamsList[0]?.id || null,
        fk_yearly_roadmap_phase: this.sortedPhases[0]?.id || null,
        progress_percent: 85,
        description: "",
      };
      this.progressDialog = true;
    },
    async submitProgressUpdate() {
      if (!this.progressForm.fk_team || !this.progressForm.fk_yearly_roadmap_phase || !this.progressForm.description) {
        this.showToast(this.$t("gpms.roadmap.validationRequired"), "warning");
        return;
      }
      this.saving = true;
      try {
        await shared.api.post("gpms/team-progress-update/", this.progressForm);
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
    async reviewUpdate(up, status) {
      try {
        await shared.api.post(`gpms/team-progress-update/${up.id}/review/`, {
          status,
          supervisor_feedback: status === 2 ? this.$t("gpms.roadmap.reviewSaved") : this.$t("gpms.roadmap.requestCompletionBtn"),
        });
        this.showToast(this.$t("gpms.roadmap.reviewSaved"), "success");
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.roadmap.reviewError");
        this.showToast(msg, "error");
      }
    },
    getPhaseStatusLabel(phase) {
      if (phase.order === 1) return this.$t("gpms.roadmap.phaseCompleted");
      if (phase.order === 2) return this.$t("gpms.roadmap.phaseCurrent");
      return this.$t("gpms.roadmap.phaseUpcoming");
    },
    getPhaseStatusColor(phase) {
      if (phase.order === 1) return "success";
      if (phase.order === 2) return "primary";
      return "on-surface-variant";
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
.phase-card {
  transition: all 0.2s ease-in-out;
  }

.phase-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 24px -8px rgba(0, 0, 0, 0.12) !important;
}

.font-mono {
  font-family: monospace;
}
</style>
