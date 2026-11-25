<template>
  <div class="supervision-meetings-view gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.meetings.title')"
      :description="$t('gpms.meetings.description')"
      icon="mdi-calendar-account"
      show-refresh
      :loading="loading"
      @refresh="fetchAllData"
    >
      <template #actions>
        <v-btn
          v-if="canManageMeetings"
          color="primary"
          variant="flat"
          prepend-icon="mdi-calendar-plus"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          @click="openMeetingDialog()"
        >
          {{ $t('gpms.meetings.newMeetingBtn') }}
        </v-btn>
      </template>

      <v-row dense align="center">
        <v-col cols="12" sm="5">
          <v-select
            v-model="teamFilter"
            :items="teamFilterOptions"
            item-title="title"
            item-value="value"
            :label="$t('gpms.meetings.filterByTeam')"
            variant="outlined"
            density="compact"
            hide-details
            rounded="lg"
          />
        </v-col>
        <v-col cols="12" sm="4">
          <v-text-field
            v-model="searchQuery"
            prepend-inner-icon="mdi-magnify"
            :label="$t('gpms.meetings.searchLabel')"
            variant="outlined"
            density="compact"
            hide-details
            clearable
            rounded="lg"
          />
        </v-col>
        <v-col cols="12" sm="3">
          <v-switch
            v-model="atRiskOnly"
            :label="$t('gpms.meetings.atRiskOnlyToggle')"
            color="error"
            density="compact"
            hide-details
            inset
          />
        </v-col>
      </v-row>
    </GPMSPageHeader>

    <GPMSErrorState
      v-if="loadError"
      :title="$t('gpms.meetings.fetchError')"
      :loading="loading"
      @retry="fetchAllData"
    />

    <v-row v-else-if="loading && meetings.length === 0">
      <v-col v-for="i in 3" :key="i" cols="12" md="6">
        <v-skeleton-loader type="article, actions" class="rounded-lg border" />
      </v-col>
    </v-row>

    <v-card v-else-if="filteredMeetings.length === 0" class="gpms-card pa-10 text-center" elevation="0">
      <v-avatar color="surface-variant" size="72" class="mb-3">
        <v-icon size="36" color="primary">mdi-calendar-account</v-icon>
      </v-avatar>
      <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.meetings.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-4">
        {{ isStudentUser ? $t('gpms.meetings.emptyStudentSubtitle') : $t('gpms.meetings.emptySubtitle') }}
      </p>
      <v-btn
        v-if="canManageMeetings"
        color="primary"
        variant="flat"
        prepend-icon="mdi-calendar-plus"
        rounded="lg"
        class="font-weight-bold"
        @click="openMeetingDialog()"
      >
        {{ $t('gpms.meetings.newMeetingBtn') }}
      </v-btn>
    </v-card>

    <v-row v-else>
      <v-col v-for="meeting in filteredMeetings" :key="meeting.id" cols="12" lg="6">
        <v-card class="gpms-card h-100 d-flex flex-column overflow-hidden" elevation="0">
          <div class="pa-4 pb-3 gpms-card-top">
            <div class="gpms-card-header">
              <div class="gpms-card-header__start">
                <v-chip size="small" variant="flat" label class="gpms-id-chip">
                  {{ $t('gpms.meetings.meetingNumberChip', { number: meeting.meeting_number || meeting.id }) }}
                </v-chip>
                <v-chip size="small" color="primary" variant="tonal" label class="font-weight-bold gpms-date">
                  <v-icon start size="14">mdi-calendar</v-icon>
                  {{ formatStandardDate(meeting.meeting_date) }}
                </v-chip>
              </div>
              <v-chip
                v-if="meeting.is_at_risk"
                size="small"
                color="error"
                variant="flat"
                label
                prepend-icon="mdi-alert-octagon-outline"
                class="font-weight-bold"
              >
                {{ $t('gpms.meetings.atRiskBadge') }}
              </v-chip>
            </div>
            <h3 class="text-subtitle-1 font-weight-bold text-on-surface mt-2 mb-0">
              {{ meeting.topic || $t('gpms.meetings.untitledMeeting') }}
            </h3>
            <div class="text-caption text-medium-emphasis mt-1">
              {{ meeting.project_title || meeting.team_label }}
              <span v-if="meeting.supervisor_name"> · {{ meeting.supervisor_name }}</span>
            </div>
          </div>

          <v-card-text class="pa-4 flex-grow-1 d-flex flex-column ga-3">
            <!-- At-Risk Alert Banner -->
            <div v-if="meeting.is_at_risk" class="gpms-review-record gpms-review-record--error">
              <v-icon size="18" color="error" class="flex-shrink-0 mt-1">mdi-alert-circle-outline</v-icon>
              <div class="min-w-0">
                <div class="text-caption font-weight-bold text-error mb-1">{{ $t('gpms.meetings.atRiskWarningTitle') }}</div>
                <div class="text-body-2">{{ meeting.at_risk_reason || $t('gpms.meetings.atRiskDefaultReason') }}</div>
              </div>
            </div>

            <!-- Minutes -->
            <div v-if="meeting.minutes" class="gpms-inner-panel">
              <div class="text-caption font-weight-bold text-primary mb-1">
                <v-icon size="14" class="me-1">mdi-text-box-outline</v-icon>
                {{ $t('gpms.meetings.minutesLabel') }}
              </div>
              <div class="text-body-2 text-on-surface">{{ meeting.minutes }}</div>
            </div>

            <!-- Action Items -->
            <div v-if="meeting.action_items" class="gpms-review-record gpms-review-record--info">
              <v-icon size="18" color="info" class="flex-shrink-0 mt-1">mdi-checkbox-marked-circle-outline</v-icon>
              <div class="min-w-0">
                <div class="text-caption font-weight-bold text-info mb-1">{{ $t('gpms.meetings.actionItemsLabel') }}</div>
                <div class="text-body-2">{{ meeting.action_items }}</div>
              </div>
            </div>

            <!-- Per-student Attendance Chips -->
            <div class="mt-auto">
              <div class="text-caption font-weight-bold text-medium-emphasis mb-2">
                <v-icon size="14" class="me-1">mdi-account-check-outline</v-icon>
                {{ $t('gpms.meetings.attendanceLabel') }}
              </div>
              <div v-if="!(meeting.attendances || []).length" class="text-caption text-medium-emphasis">
                {{ $t('gpms.meetings.noAttendanceRecorded') }}
              </div>
              <div v-else class="d-flex flex-wrap ga-2">
                <v-chip
                  v-for="att in visibleAttendances(meeting)"
                  :key="att.id || att.fk_student_id"
                  size="small"
                  :color="getAttendanceMeta(att.status).color"
                  variant="tonal"
                  label
                  class="font-weight-medium"
                >
                  <v-icon start size="14">{{ getAttendanceMeta(att.status).icon }}</v-icon>
                  <span>{{ att.student_name }}</span>
                  <span class="ms-1 font-weight-bold">({{ getAttendanceMeta(att.status).label }})</span>
                </v-chip>
              </div>
            </div>
          </v-card-text>

          <template v-if="canManageMeetings">
            <v-divider />
            <div class="pa-3 d-flex align-center justify-end ga-2">
              <v-btn
                color="primary"
                variant="tonal"
                size="small"
                rounded="lg"
                prepend-icon="mdi-pencil-outline"
                class="font-weight-bold"
                @click="openMeetingDialog(meeting)"
              >
                {{ $t('gpms.common.edit') }}
              </v-btn>
            </div>
          </template>
        </v-card>
      </v-col>
    </v-row>

    <!-- CREATE / EDIT MEETING DIALOG -->
    <custom-dialog
      v-model="meetingDialog"
      :title="editingMeetingId ? $t('gpms.meetings.editDialogTitle') : $t('gpms.meetings.createDialogTitle')"
      width="680"
      height="auto"
    >
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">
        {{ dialogError }}
      </v-alert>

      <v-row dense>
        <v-col cols="12" sm="6">
          <v-select
            v-model="meetingForm.fk_team"
            :items="eligibleTeams"
            item-title="displayLabel"
            item-value="id"
            :label="$t('gpms.meetings.selectTeamLabel')"
            :disabled="!!editingMeetingId"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
            @update:model-value="loadTeamMembersForAttendance"
          />
        </v-col>
        <v-col cols="6" sm="3">
          <v-text-field
            v-model="meetingForm.meeting_date"
            :label="$t('gpms.meetings.dateLabel')"
            type="date"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
        <v-col cols="6" sm="3">
          <v-text-field
            v-model.number="meetingForm.meeting_number"
            :label="$t('gpms.meetings.meetingNumberLabel')"
            type="number"
            min="1"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
      </v-row>

      <v-text-field
        v-model="meetingForm.topic"
        :label="$t('gpms.meetings.topicLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />

      <v-textarea
        v-model="meetingForm.minutes"
        :label="$t('gpms.meetings.minutesLabel')"
        variant="outlined"
        density="compact"
        rows="3"
        rounded="lg"
        class="mb-3"
      />

      <v-textarea
        v-model="meetingForm.action_items"
        :label="$t('gpms.meetings.actionItemsLabel')"
        variant="outlined"
        density="compact"
        rows="2"
        rounded="lg"
        class="mb-3"
      />

      <!-- At-Risk Flag -->
      <div class="gpms-inner-panel mb-4">
        <v-switch
          v-model="meetingForm.is_at_risk"
          :label="$t('gpms.meetings.flagAtRiskLabel')"
          color="error"
          density="compact"
          hide-details
          inset
        />
        <v-textarea
          v-if="meetingForm.is_at_risk"
          v-model="meetingForm.at_risk_reason"
          :label="$t('gpms.meetings.atRiskReasonLabel')"
          variant="outlined"
          density="compact"
          rows="2"
          rounded="lg"
          class="mt-3"
          hide-details
        />
      </div>

      <!-- Team Members Attendance -->
      <div class="mb-2">
        <div class="text-subtitle-2 font-weight-bold text-primary mb-2">
          <v-icon size="16" class="me-1">mdi-account-multiple-check-outline</v-icon>
          {{ $t('gpms.meetings.attendanceSectionTitle') }}
        </div>

        <div v-if="membersLoading" class="py-3 text-center text-caption text-medium-emphasis">
          <v-progress-circular indeterminate size="18" width="2" color="primary" class="me-2" />
          {{ $t('gpms.common.loadingData') }}
        </div>

        <div v-else-if="meetingForm.attendances.length === 0" class="gpms-inner-panel text-caption text-medium-emphasis text-center">
          {{ $t('gpms.meetings.selectTeamForAttendanceHint') }}
        </div>

        <div v-else class="d-flex flex-column ga-2">
          <div
            v-for="row in meetingForm.attendances"
            :key="row.fk_student_id"
            class="gpms-inner-panel d-flex align-center justify-space-between flex-wrap ga-2 py-2"
          >
            <div class="min-w-0">
              <div class="font-weight-bold text-body-2">{{ row.student_name }}</div>
              <div v-if="row.academic_no" class="text-caption text-medium-emphasis gpms-ltr-token">{{ row.academic_no }}</div>
            </div>
            <v-btn-toggle
              v-model="row.status"
              mandatory
              density="compact"
              variant="outlined"
              rounded="lg"
            >
              <v-btn :value="1" size="x-small" color="success">{{ $t('gpms.meetings.attendanceStatus.1') }}</v-btn>
              <v-btn :value="2" size="x-small" color="error">{{ $t('gpms.meetings.attendanceStatus.2') }}</v-btn>
              <v-btn :value="3" size="x-small" color="warning">{{ $t('gpms.meetings.attendanceStatus.3') }}</v-btn>
            </v-btn-toggle>
          </div>
        </div>
      </div>

      <template #actions>
        <v-btn variant="text" @click="meetingDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitMeeting">
          {{ $t('gpms.common.save') }}
        </v-btn>
      </template>
    </custom-dialog>
  </div>
</template>

<script>
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import { formatStandardDate, notifyToast } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  name: "SupervisionMeetingsView",
  components: { GPMSErrorState, GPMSPageHeader },
  data() {
    return {
      loading: false,
      loadError: false,
      actionLoading: false,
      membersLoading: false,
      meetings: [],
      teams: [],
      roleCodes: [],
      isStudentUser: false,
      currentStudentId: null,
      teamFilter: "all",
      searchQuery: "",
      atRiskOnly: false,
      meetingDialog: false,
      editingMeetingId: null,
      dialogError: "",
      meetingForm: {
        fk_team: null,
        meeting_date: "",
        meeting_number: null,
        topic: "",
        minutes: "",
        action_items: "",
        is_at_risk: false,
        at_risk_reason: "",
        attendances: [],
      },
    };
  },
  computed: {
    canManageMeetings() {
      if (this.isStudentUser) return false;
      const allowed = ["R01", "R02", "R04", "R05", "R06"];
      if (this.roleCodes.some((r) => allowed.includes(r))) return true;
      const authStore = shared.useAuthStore?.();
      return !!(authStore?.isSuperUser || authStore?.checkPermission?.("add", "gpms-supervision-meetings"));
    },
    eligibleTeams() {
      return (this.teams || [])
        .filter((t) => [4, 5, 6].includes(Number(t.status)))
        .map((t) => ({
          ...t,
          displayLabel: `#${t.id} — ${t.project_title || ""}`,
        }));
    },
    teamFilterOptions() {
      const seen = new Map();
      for (const m of this.meetings || []) {
        if (!seen.has(m.fk_team)) {
          seen.set(m.fk_team, m.team_label || `#${m.fk_team}`);
        }
      }
      for (const t of this.eligibleTeams) {
        if (!seen.has(t.id)) {
          seen.set(t.id, t.displayLabel);
        }
      }
      const list = [{ value: "all", title: this.$t("gpms.meetings.allTeamsOption") }];
      for (const [id, label] of seen.entries()) {
        list.push({ value: id, title: label });
      }
      return list;
    },
    filteredMeetings() {
      const q = (this.searchQuery || "").trim().toLowerCase();
      return (this.meetings || []).filter((m) => {
        if (this.teamFilter !== "all" && Number(m.fk_team) !== Number(this.teamFilter)) return false;
        if (this.atRiskOnly && !m.is_at_risk) return false;
        if (!q) return true;
        return (
          (m.topic || "").toLowerCase().includes(q) ||
          (m.minutes || "").toLowerCase().includes(q) ||
          (m.project_title || "").toLowerCase().includes(q) ||
          (m.supervisor_name || "").toLowerCase().includes(q)
        );
      });
    },
  },
  mounted() {
    this.fetchAllData();
  },
  methods: {
    formatStandardDate,
    visibleAttendances(meeting) {
      const list = Array.isArray(meeting?.attendances) ? meeting.attendances : [];
      if (this.isStudentUser && this.currentStudentId) {
        const own = list.filter((a) => Number(a.fk_student_id) === Number(this.currentStudentId));
        return own.length ? own : list;
      }
      return list;
    },
    getAttendanceMeta(status) {
      const map = {
        1: { color: "success", icon: "mdi-check-circle-outline", label: this.$t("gpms.meetings.attendanceStatus.1") },
        2: { color: "error", icon: "mdi-close-circle-outline", label: this.$t("gpms.meetings.attendanceStatus.2") },
        3: { color: "warning", icon: "mdi-clock-alert-outline", label: this.$t("gpms.meetings.attendanceStatus.3") },
      };
      return map[Number(status)] || { color: "secondary", icon: "mdi-help-circle-outline", label: this.$t("gpms.common.unspecified") };
    },
    extractApiError(err, fallback) {
      const data = err?.response?.data;
      if (!data) return fallback;
      if (typeof data === "string") return data;
      if (typeof data.message === "string" && data.message.trim()) return data.message;
      if (typeof data.detail === "string" && data.detail.trim()) return data.detail;
      const errObj = data.errors && typeof data.errors === "object" ? data.errors : data;
      if (errObj && typeof errObj === "object") {
        for (const val of Object.values(errObj)) {
          if (Array.isArray(val) && typeof val[0] === "string") return val[0];
          if (typeof val === "string" && val.trim()) return val;
        }
      }
      return fallback;
    },
    async fetchAllData() {
      this.loading = true;
      this.loadError = false;
      try {
        const [mRes, tRes, lookRes] = await Promise.all([
          shared.api.get("gpms/supervision-meeting/"),
          shared.api.get("gpms/team/").catch(() => null),
          shared.api.get("gpms/ums-lookups/").catch(() => null),
        ]);
        const mItems = mRes?.data?.data || mRes?.data?.results || mRes?.data || [];
        const tItems = tRes?.data?.data || tRes?.data?.results || tRes?.data || [];
        this.meetings = Array.isArray(mItems) ? mItems : [];
        this.teams = Array.isArray(tItems) ? tItems : [];

        const lookData = lookRes?.data?.data;
        if (lookData) {
          this.roleCodes = lookData.current_user?.role_codes || [];
          const stu = lookData.current_user?.student_profile;
          this.isStudentUser = !!stu && !lookData.current_user?.is_central;
          this.currentStudentId = stu?.student_id || null;
        }
      } catch (err) {
        console.error("Failed to fetch supervision meetings", err);
        this.loadError = true;
      } finally {
        this.loading = false;
      }
    },
    async loadTeamMembersForAttendance(teamId, existingAttendances = []) {
      if (!teamId) {
        this.meetingForm.attendances = [];
        return;
      }
      this.membersLoading = true;
      try {
        let members = [];
        const cached = this.teams.find((t) => Number(t.id) === Number(teamId));
        if (Array.isArray(cached?.members) && cached.members.length > 0) {
          members = cached.members.filter((m) => Number(m.status) === 1);
        }
        if (members.length === 0) {
          const res = await shared.api.get(`gpms/team/${teamId}/`).catch(() => null);
          const payload = res?.data?.data || res?.data;
          if (Array.isArray(payload?.members)) {
            members = payload.members.filter((m) => Number(m.status) === 1);
          }
        }
        const existingMap = new Map(
          (existingAttendances || []).map((a) => [Number(a.fk_student_id), a])
        );
        this.meetingForm.attendances = members.map((m) => {
          const prev = existingMap.get(Number(m.fk_student_id));
          return {
            fk_team_member: m.id,
            fk_student_id: m.fk_student_id,
            student_name: m.student_name || `#${m.fk_student_id}`,
            academic_no: m.academic_no || "",
            status: prev ? Number(prev.status) : 1,
            note: prev?.note || "",
          };
        });
      } finally {
        this.membersLoading = false;
      }
    },
    async openMeetingDialog(meeting = null) {
      this.dialogError = "";
      if (meeting) {
        this.editingMeetingId = meeting.id;
        this.meetingForm = {
          fk_team: meeting.fk_team,
          meeting_date: formatStandardDate(meeting.meeting_date) !== "—" ? formatStandardDate(meeting.meeting_date) : "",
          meeting_number: meeting.meeting_number || null,
          topic: meeting.topic || "",
          minutes: meeting.minutes || "",
          action_items: meeting.action_items || "",
          is_at_risk: !!meeting.is_at_risk,
          at_risk_reason: meeting.at_risk_reason || "",
          attendances: [],
        };
        this.meetingDialog = true;
        await this.loadTeamMembersForAttendance(meeting.fk_team, meeting.attendances || []);
      } else {
        this.editingMeetingId = null;
        const defaultTeamId = this.teamFilter !== "all" ? this.teamFilter : this.eligibleTeams[0]?.id || null;
        this.meetingForm = {
          fk_team: defaultTeamId,
          meeting_date: new Date().toISOString().slice(0, 10),
          meeting_number: null,
          topic: "",
          minutes: "",
          action_items: "",
          is_at_risk: false,
          at_risk_reason: "",
          attendances: [],
        };
        this.meetingDialog = true;
        if (defaultTeamId) {
          await this.loadTeamMembersForAttendance(defaultTeamId, []);
        }
      }
    },
    async submitMeeting() {
      if (!this.meetingForm.fk_team || !this.meetingForm.meeting_date || !this.meetingForm.topic.trim()) {
        this.dialogError = this.$t("gpms.meetings.requiredFieldsWarning");
        return;
      }
      this.actionLoading = true;
      this.dialogError = "";
      try {
        const payload = {
          fk_team: this.meetingForm.fk_team,
          meeting_date: this.meetingForm.meeting_date,
          topic: this.meetingForm.topic.trim(),
          minutes: this.meetingForm.minutes.trim(),
          action_items: this.meetingForm.action_items.trim(),
          is_at_risk: !!this.meetingForm.is_at_risk,
          at_risk_reason: this.meetingForm.is_at_risk ? this.meetingForm.at_risk_reason.trim() : "",
          attendances: (this.meetingForm.attendances || []).map((a) => ({
            fk_team_member: a.fk_team_member,
            fk_student_id: a.fk_student_id,
            status: a.status,
            note: a.note || "",
          })),
        };
        if (this.meetingForm.meeting_number) {
          payload.meeting_number = Number(this.meetingForm.meeting_number);
        }
        if (this.editingMeetingId) {
          await shared.api.patch(`gpms/supervision-meeting/${this.editingMeetingId}/`, payload);
        } else {
          await shared.api.post("gpms/supervision-meeting/", payload);
        }
        notifyToast(this.$t("gpms.meetings.savedSuccess"), "success");
        this.meetingDialog = false;
        await this.fetchAllData();
      } catch (err) {
        this.dialogError = this.extractApiError(err, this.$t("gpms.common.saveError"));
      } finally {
        this.actionLoading = false;
      }
    },
  },
};
</script>

<style scoped>
.min-w-0 {
  min-width: 0;
}
</style>
