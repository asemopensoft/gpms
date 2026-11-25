<template>
  <div class="gpms-reports-view gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.reports.title')"
      :description="$t('gpms.reports.description')"
      icon="mdi-chart-box-outline"
      show-refresh
      :loading="loading"
      @refresh="fetchReport"
    >
      <template #actions>
        <v-btn
          variant="tonal"
          color="secondary"
          prepend-icon="mdi-printer-outline"
          rounded="lg"
          size="small"
          class="font-weight-bold gpms-no-print"
          @click="printReport"
        >
          {{ $t('gpms.reports.printBtn') }}
        </v-btn>
        <v-menu>
          <template #activator="{ props }">
            <v-btn
              v-bind="props"
              color="primary"
              variant="flat"
              prepend-icon="mdi-file-delimited-outline"
              append-icon="mdi-chevron-down"
              rounded="lg"
              size="small"
              class="font-weight-bold gpms-no-print"
              :loading="exporting"
            >
              {{ $t('gpms.reports.exportCsvBtn') }}
            </v-btn>
          </template>
          <v-list density="compact" rounded="lg">
            <v-list-item prepend-icon="mdi-account-group-outline" @click="exportCsv('teams')">
              <v-list-item-title>{{ $t('gpms.reports.exportTeamsCsv') }}</v-list-item-title>
            </v-list-item>
            <v-list-item prepend-icon="mdi-account-tie-outline" @click="exportCsv('supervisors')">
              <v-list-item-title>{{ $t('gpms.reports.exportSupervisorsCsv') }}</v-list-item-title>
            </v-list-item>
            <v-list-item prepend-icon="mdi-account-alert-outline" @click="exportCsv('unassigned')">
              <v-list-item-title>{{ $t('gpms.reports.exportUnassignedCsv') }}</v-list-item-title>
            </v-list-item>
            <v-list-item prepend-icon="mdi-medal-outline" @click="exportCsv('grades')">
              <v-list-item-title>{{ $t('gpms.reports.exportGradesCsv') }}</v-list-item-title>
            </v-list-item>
          </v-list>
        </v-menu>
      </template>
    </GPMSPageHeader>

    <GPMSErrorState
      v-if="loadError"
      :title="$t('gpms.reports.fetchError')"
      :message="loadErrorMessage"
      :loading="loading"
      @retry="fetchReport"
    />

    <v-row v-else-if="loading && !reportData">
      <v-col v-for="i in 4" :key="i" cols="6" md="3">
        <v-skeleton-loader type="article" class="rounded-lg border" />
      </v-col>
    </v-row>

    <template v-else-if="reportData">
      <!-- Executive KPI Strip -->
      <v-row dense class="mb-5">
        <v-col cols="6" sm="4" lg="2">
          <v-card class="gpms-card pa-4 h-100" elevation="0">
            <div class="d-flex align-center justify-space-between mb-2">
              <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.reports.kpiTeams') }}</span>
              <v-icon size="20" color="primary">mdi-account-group-outline</v-icon>
            </div>
            <p class="gpms-kpi-value text-primary">{{ summary.teams_total ?? 0 }}</p>
            <div class="text-caption text-medium-emphasis mt-1">
              {{ $t('gpms.reports.kpiActiveSub', { count: activeTeamsCount }) }}
            </div>
          </v-card>
        </v-col>
        <v-col cols="6" sm="4" lg="2">
          <v-card class="gpms-card pa-4 h-100" elevation="0">
            <div class="d-flex align-center justify-space-between mb-2">
              <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.reports.kpiProposals') }}</span>
              <v-icon size="20" color="info">mdi-file-document-outline</v-icon>
            </div>
            <p class="gpms-kpi-value text-info">{{ summary.proposals_total ?? 0 }}</p>
            <div class="text-caption text-medium-emphasis mt-1">
              {{ $t('gpms.reports.kpiApprovedSub', { count: summary.proposals_by_status?.final_approved ?? 0 }) }}
            </div>
          </v-card>
        </v-col>
        <v-col cols="6" sm="4" lg="2">
          <v-card class="gpms-card pa-4 h-100" elevation="0">
            <div class="d-flex align-center justify-space-between mb-2">
              <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.reports.kpiDefenses') }}</span>
              <v-icon size="20" color="warning">mdi-account-tie-voice</v-icon>
            </div>
            <p class="gpms-kpi-value text-warning">{{ summary.defense_sessions_count ?? 0 }}</p>
            <div class="text-caption text-medium-emphasis mt-1">
              {{ $t('gpms.reports.kpiCompletedSub', { count: summary.defense_sessions_completed ?? 0 }) }}
            </div>
          </v-card>
        </v-col>
        <v-col cols="6" sm="4" lg="2">
          <v-card class="gpms-card pa-4 h-100" elevation="0">
            <div class="d-flex align-center justify-space-between mb-2">
              <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.reports.kpiAvgGrade') }}</span>
              <v-icon size="20" color="success">mdi-medal-outline</v-icon>
            </div>
            <p class="gpms-kpi-value text-success">
              {{ summary.average_grade !== null && summary.average_grade !== undefined ? summary.average_grade : '—' }}
            </p>
            <div class="text-caption text-medium-emphasis mt-1">
              {{ $t('gpms.reports.kpiPassRateSub', { rate: summary.pass_rate_pct !== null && summary.pass_rate_pct !== undefined ? `${summary.pass_rate_pct}%` : '—' }) }}
            </div>
          </v-card>
        </v-col>
        <v-col cols="6" sm="4" lg="2">
          <v-card class="gpms-card pa-4 h-100" elevation="0">
            <div class="d-flex align-center justify-space-between mb-2">
              <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.reports.kpiExecuted') }}</span>
              <v-icon size="20" color="primary">mdi-archive-check-outline</v-icon>
            </div>
            <p class="gpms-kpi-value text-primary">{{ summary.executed_projects_count ?? 0 }}</p>
            <div class="text-caption text-medium-emphasis mt-1">
              {{ $t('gpms.reports.kpiRatifiedGradesSub', { count: summary.ratified_team_grades_count ?? 0 }) }}
            </div>
          </v-card>
        </v-col>
        <v-col cols="6" sm="4" lg="2">
          <v-card class="gpms-card pa-4 h-100" elevation="0">
            <div class="d-flex align-center justify-space-between mb-2">
              <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.reports.kpiAtRisk') }}</span>
              <v-icon size="20" color="error">mdi-alert-octagon-outline</v-icon>
            </div>
            <p class="gpms-kpi-value text-error">{{ delayedTeams.length }}</p>
            <div class="text-caption text-medium-emphasis mt-1">
              {{ $t('gpms.reports.kpiUnassignedSub', { count: unassignedStudents.length }) }}
            </div>
          </v-card>
        </v-col>
      </v-row>

      <!-- Analytical Tabs -->
      <v-card class="gpms-card overflow-hidden" elevation="0">
        <div class="pa-3 pb-0 border-b gpms-no-print">
          <v-tabs v-model="activeTab" color="primary" align-tabs="start" show-arrows density="comfortable">
            <v-tab value="supervisors" class="font-weight-bold">
              <v-icon start size="18">mdi-account-tie-outline</v-icon>
              {{ $t('gpms.reports.tabSupervisorWorkload') }}
              <v-chip size="x-small" color="primary" variant="tonal" label class="ms-2 font-weight-bold">
                {{ supervisorWorkload.length }}
              </v-chip>
            </v-tab>
            <v-tab value="delayed" class="font-weight-bold">
              <v-icon start size="18">mdi-alert-outline</v-icon>
              {{ $t('gpms.reports.tabDelayedTeams') }}
              <v-chip size="x-small" :color="delayedTeams.length > 0 ? 'error' : 'secondary'" variant="tonal" label class="ms-2 font-weight-bold">
                {{ delayedTeams.length }}
              </v-chip>
            </v-tab>
            <v-tab value="unassigned" class="font-weight-bold">
              <v-icon start size="18">mdi-account-school-outline</v-icon>
              {{ $t('gpms.reports.tabUnassignedStudents') }}
              <v-chip size="x-small" :color="unassignedStudents.length > 0 ? 'warning' : 'secondary'" variant="tonal" label class="ms-2 font-weight-bold">
                {{ unassignedStudents.length }}
              </v-chip>
            </v-tab>
          </v-tabs>
        </div>

        <v-card-text class="pa-4">
          <!-- TAB 1: SUPERVISOR WORKLOAD MATRIX -->
          <template v-if="activeTab === 'supervisors'">
            <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-3">
              <span class="gpms-section-heading">
                <v-icon size="18">mdi-account-tie-outline</v-icon>
                {{ $t('gpms.reports.tabSupervisorWorkload') }}
              </span>
              <v-btn
                size="small"
                variant="tonal"
                color="primary"
                prepend-icon="mdi-download"
                rounded="lg"
                class="font-weight-bold gpms-no-print"
                :loading="exporting"
                @click="exportCsv('supervisors')"
              >
                {{ $t('gpms.reports.exportSupervisorsCsv') }}
              </v-btn>
            </div>

            <div v-if="supervisorWorkload.length === 0" class="gpms-inner-panel text-center py-8 text-medium-emphasis">
              {{ $t('gpms.common.noData') }}
            </div>

            <div v-else class="gpms-table-scroll border rounded-lg">
              <v-table density="comfortable">
                <thead>
                  <tr>
                    <th>{{ $t('gpms.reports.colSupervisor') }}</th>
                    <th>{{ $t('gpms.reports.colSection') }}</th>
                    <th class="text-center">{{ $t('gpms.reports.colActiveMax') }}</th>
                    <th>{{ $t('gpms.reports.colUtilization') }}</th>
                    <th class="text-center">{{ $t('gpms.common.status') }}</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="sup in supervisorWorkload" :key="sup.employee_id">
                    <td class="font-weight-bold">{{ sup.full_name_ar }}</td>
                    <td>{{ sup.section_name || '—' }}</td>
                    <td class="text-center font-weight-bold gpms-ltr-token">
                      {{ sup.active_teams_count }} / {{ sup.max_teams_limit }}
                    </td>
                    <td class="utilization-cell">
                      <div class="d-flex align-center ga-2">
                        <div class="gpms-progress-wrap flex-grow-1">
                          <v-progress-linear
                            :model-value="Math.min(Number(sup.utilization_pct) || 0, 100)"
                            :color="sup.is_overloaded ? 'error' : Number(sup.utilization_pct) >= 75 ? 'warning' : 'success'"
                            bg-color="surface-variant"
                            height="8"
                            rounded
                          />
                        </div>
                        <span class="text-caption font-weight-bold gpms-ltr-token">{{ sup.utilization_pct }}%</span>
                      </div>
                    </td>
                    <td class="text-center">
                      <v-chip
                        size="x-small"
                        :color="sup.is_overloaded ? 'error' : 'success'"
                        variant="tonal"
                        label
                        class="font-weight-bold"
                      >
                        <v-icon start size="13">
                          {{ sup.is_overloaded ? 'mdi-alert-circle-outline' : 'mdi-check-circle-outline' }}
                        </v-icon>
                        {{ sup.is_overloaded ? $t('gpms.reports.overloadedBadge') : $t('gpms.reports.availableBadge') }}
                      </v-chip>
                    </td>
                  </tr>
                </tbody>
              </v-table>
            </div>
          </template>

          <!-- TAB 2: DELAYED & AT-RISK TEAMS -->
          <template v-else-if="activeTab === 'delayed'">
            <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-3">
              <span class="gpms-section-heading">
                <v-icon size="18">mdi-alert-outline</v-icon>
                {{ $t('gpms.reports.tabDelayedTeams') }}
              </span>
              <v-btn
                size="small"
                variant="tonal"
                color="primary"
                prepend-icon="mdi-download"
                rounded="lg"
                class="font-weight-bold gpms-no-print"
                :loading="exporting"
                @click="exportCsv('teams')"
              >
                {{ $t('gpms.reports.exportTeamsCsv') }}
              </v-btn>
            </div>

            <div v-if="delayedTeams.length === 0" class="gpms-inner-panel text-center py-8 text-success font-weight-bold">
              <v-icon size="28" color="success" class="mb-2">mdi-check-decagram</v-icon>
              <div>{{ $t('gpms.reports.noDelayedTeams') }}</div>
            </div>

            <div v-else class="gpms-table-scroll border rounded-lg">
              <v-table density="comfortable">
                <thead>
                  <tr>
                    <th>{{ $t('gpms.reports.colTeam') }}</th>
                    <th>{{ $t('gpms.reports.colProject') }}</th>
                    <th>{{ $t('gpms.reports.colSupervisor') }}</th>
                    <th>{{ $t('gpms.common.status') }}</th>
                    <th>{{ $t('gpms.reports.colReasons') }}</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="t in delayedTeams" :key="t.team_id">
                    <td>
                      <v-chip size="x-small" variant="flat" label class="gpms-id-chip">#{{ t.team_id }}</v-chip>
                    </td>
                    <td>
                      <div class="font-weight-bold">{{ t.project_title || '—' }}</div>
                      <div v-if="t.branch_name" class="text-caption text-medium-emphasis">{{ t.branch_name }}</div>
                    </td>
                    <td>{{ t.supervisor_name || '—' }}</td>
                    <td>
                      <GPMSStatusBadge domain="team" :value="t.status" :label="t.status_label" />
                    </td>
                    <td>
                      <div class="d-flex flex-column ga-1">
                        <v-chip
                          v-for="(reason, rIdx) in (t.reasons || [])"
                          :key="rIdx"
                          size="x-small"
                          color="error"
                          variant="tonal"
                          label
                          class="font-weight-medium"
                        >
                          {{ reason }}
                        </v-chip>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </v-table>
            </div>
          </template>

          <!-- TAB 3: UNASSIGNED ELIGIBLE STUDENTS -->
          <template v-else>
            <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-3">
              <span class="gpms-section-heading">
                <v-icon size="18">mdi-account-school-outline</v-icon>
                {{ $t('gpms.reports.tabUnassignedStudents') }}
              </span>
              <v-btn
                size="small"
                variant="tonal"
                color="primary"
                prepend-icon="mdi-download"
                rounded="lg"
                class="font-weight-bold gpms-no-print"
                :loading="exporting"
                @click="exportCsv('unassigned')"
              >
                {{ $t('gpms.reports.exportUnassignedCsv') }}
              </v-btn>
            </div>

            <div v-if="unassignedStudents.length === 0" class="gpms-inner-panel text-center py-8 text-success font-weight-bold">
              <v-icon size="28" color="success" class="mb-2">mdi-account-check-outline</v-icon>
              <div>{{ $t('gpms.reports.noUnassignedStudents') }}</div>
            </div>

            <div v-else class="gpms-table-scroll border rounded-lg">
              <v-table density="comfortable">
                <thead>
                  <tr>
                    <th>{{ $t('gpms.reports.colStudent') }}</th>
                    <th>{{ $t('gpms.reports.colAcademicNo') }}</th>
                    <th>{{ $t('gpms.reports.colBranch') }}</th>
                    <th>{{ $t('gpms.reports.colSection') }}</th>
                    <th>{{ $t('gpms.reports.colSpecialization') }}</th>
                    <th class="text-center">{{ $t('gpms.reports.colLevel') }}</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="stu in unassignedStudents" :key="stu.student_id">
                    <td class="font-weight-bold">{{ stu.full_name_ar }}</td>
                    <td class="gpms-ltr-token font-mono">{{ stu.academic_no || '—' }}</td>
                    <td>{{ stu.branch_name || '—' }}</td>
                    <td>{{ stu.section_name || '—' }}</td>
                    <td>{{ stu.specialization_name || '—' }}</td>
                    <td class="text-center">{{ stu.level_number || '—' }}</td>
                  </tr>
                </tbody>
              </v-table>
            </div>
          </template>
        </v-card-text>
      </v-card>
    </template>
  </div>
</template>

<script>
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import { notifyToast } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  name: "GPMSReportsView",
  components: { GPMSErrorState, GPMSPageHeader, GPMSStatusBadge },
  data() {
    return {
      loading: false,
      exporting: false,
      loadError: false,
      loadErrorMessage: "",
      activeTab: "supervisors",
      reportData: null,
    };
  },
  computed: {
    summary() {
      return this.reportData?.term_summary || {};
    },
    supervisorWorkload() {
      return Array.isArray(this.reportData?.supervisor_workload) ? this.reportData.supervisor_workload : [];
    },
    delayedTeams() {
      return Array.isArray(this.reportData?.delayed_or_at_risk_teams) ? this.reportData.delayed_or_at_risk_teams : [];
    },
    unassignedStudents() {
      return Array.isArray(this.reportData?.unassigned_students) ? this.reportData.unassigned_students : [];
    },
    activeTeamsCount() {
      const s = this.summary.teams_by_status || {};
      return (Number(s.approved) || 0) + (Number(s.in_progress) || 0);
    },
  },
  mounted() {
    this.fetchReport();
  },
  methods: {
    async fetchReport() {
      this.loading = true;
      this.loadError = false;
      this.loadErrorMessage = "";
      try {
        const res = await shared.api.get("gpms/reports/summary/");
        this.reportData = res?.data?.data || res?.data || null;
      } catch (err) {
        console.error("Failed to fetch GPMS reports summary", err);
        this.loadError = true;
        this.loadErrorMessage = err?.response?.data?.message || err?.response?.data?.detail || "";
      } finally {
        this.loading = false;
      }
    },
    async exportCsv(reportType) {
      this.exporting = true;
      try {
        const res = await shared.api.get(`gpms/reports/export-csv/?report_type=${encodeURIComponent(reportType)}`, {
          responseType: "blob",
        });
        const blob = new Blob([res.data], { type: "text/csv;charset=utf-8;" });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.setAttribute("download", `gpms_${reportType}_report.csv`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
        notifyToast(this.$t("gpms.reports.exportSuccess"), "success");
      } catch (err) {
        console.error("CSV export failed", err);
        notifyToast(err?.response?.data?.message || this.$t("gpms.reports.exportError"), "error");
      } finally {
        this.exporting = false;
      }
    },
    printReport() {
      window.print();
    },
  },
};
</script>

<style scoped>
.gpms-table-scroll {
  width: 100%;
  overflow-x: auto;
}

.utilization-cell {
  min-width: 160px;
}

@media print {
  .gpms-no-print {
    display: none;
  }
}
</style>
