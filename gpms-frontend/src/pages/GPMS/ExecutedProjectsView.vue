<template>
  <div class="executed-projects-view gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.executed.title')"
      :description="$t('gpms.executed.description')"
      icon="mdi-archive-star-outline"
      show-refresh
      :loading="loading"
      @refresh="fetchExecuted"
    >
      <v-row dense class="align-center">
        <v-col cols="12" md="6">
          <v-text-field
            v-model="searchQuery"
            prepend-inner-icon="mdi-magnify"
            :label="$t('gpms.executed.searchPlaceholder')"
            variant="outlined"
            density="compact"
            hide-details
            clearable
            rounded="lg"
          ></v-text-field>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-select
            v-model="selectedTrackId"
            :items="trackFilterOptions"
            item-title="label"
            item-value="id"
            :label="$t('gpms.executed.filterTrack')"
            prepend-inner-icon="mdi-routes"
            variant="outlined"
            density="compact"
            hide-details
            clearable
            rounded="lg"
          ></v-select>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-select
            v-model="selectedYearId"
            :items="yearFilterOptions"
            item-title="label"
            item-value="id"
            :label="$t('gpms.executed.filterAcademicYear')"
            prepend-inner-icon="mdi-calendar-range"
            variant="outlined"
            density="compact"
            hide-details
            clearable
            rounded="lg"
          ></v-select>
        </v-col>
      </v-row>
    </GPMSPageHeader>

    <!-- Error / Loading / Empty -->
    <GPMSErrorState v-if="loadError" :title="$t('gpms.executed.errorTitle')" :loading="loading" @retry="fetchExecuted" />

    <v-row v-else-if="loading && projects.length === 0">
      <v-col cols="12" md="6" v-for="i in 2" :key="i">
        <v-skeleton-loader type="article, actions" class="rounded-lg border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <v-card v-else-if="filteredProjects.length === 0" class="gpms-card pa-10 text-center" elevation="0">
      <v-avatar color="surface-variant" size="72" class="mb-3">
        <v-icon size="36" color="primary">mdi-archive-cancel-outline</v-icon>
      </v-avatar>
      <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.executed.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.executed.emptySubtitle') }}</p>
    </v-card>

    <!-- SHOWCASE CARDS GRID -->
    <v-row v-else>
      <v-col cols="12" md="6" v-for="proj in filteredProjects" :key="proj.id">
        <v-card class="portfolio-card gpms-card h-100 d-flex flex-column overflow-hidden" elevation="0">
          <!-- Card Header -->
          <div class="pa-4 pb-3 gpms-card-top">
            <div class="gpms-card-header">
              <div class="gpms-card-header__start">
                <v-chip size="small" variant="flat" label class="gpms-id-chip">
                  {{ $t('gpms.executed.batchLabel', { year: proj.academic_year_name || proj.fk_academic_year_id }) }}
                </v-chip>
                <span v-if="proj.branch_name || proj.fk_branch__name_ar" class="text-caption font-weight-medium text-medium-emphasis">
                  {{ proj.branch_name || proj.fk_branch__name_ar }}
                </span>
              </div>

              <v-chip
                v-if="proj.final_score !== null && proj.final_score !== undefined"
                size="small"
                color="success"
                variant="tonal"
                label
                class="font-weight-black flex-shrink-0"
              >
                <v-icon start size="14">mdi-star</v-icon>
                {{ $t('gpms.executed.finalScore', { score: proj.final_score }) }}
              </v-chip>
            </div>
            <div v-if="getProjectTrackLabel(proj)" class="mt-2">
              <v-chip size="x-small" color="primary" variant="tonal" label prepend-icon="mdi-routes" class="font-weight-medium">
                {{ getProjectTrackLabel(proj) }}
              </v-chip>
            </div>
          </div>

          <!-- Body -->
          <v-card-text class="pa-4 flex-grow-1">
            <h3 class="text-subtitle-1 font-weight-bold text-on-surface mb-3">
              {{ proj.title }}
            </h3>

            <!-- Outcome Summary -->
            <div class="gpms-inner-panel mb-3">
              <div class="text-caption font-weight-bold text-primary mb-1 d-flex align-center ga-1">
                <v-icon size="14" color="primary">mdi-check-all</v-icon>
                <span>{{ $t('gpms.executed.outcomeSummaryLabel') }}</span>
              </div>
              <p class="text-body-2 text-on-surface mb-0">
                {{ proj.outcome_summary || $t('gpms.executed.defaultOutcome') }}
              </p>
            </div>

            <!-- Methodologies -->
            <div v-if="Array.isArray(proj.methodologies) && proj.methodologies.length" class="mb-3">
              <div class="text-caption font-weight-bold text-medium-emphasis mb-1">
                {{ $t('gpms.executed.methodologiesLabel') }}
              </div>
              <div class="d-flex flex-wrap ga-1">
                <v-chip
                  v-for="(method, idx) in proj.methodologies"
                  :key="idx"
                  size="x-small"
                  color="secondary"
                  variant="tonal"
                  label
                  class="font-weight-medium"
                >
                  {{ method }}
                </v-chip>
              </div>
            </div>

            <!-- Team Members Snapshot -->
            <div class="mb-3" v-if="proj.team_members_snapshot && proj.team_members_snapshot.length">
              <div class="text-caption font-weight-bold text-medium-emphasis mb-2">{{ $t('gpms.executed.teamAndGrades') }}</div>
              <div class="d-flex flex-wrap ga-2">
                <v-chip
                  v-for="(member, idx) in proj.team_members_snapshot"
                  :key="idx"
                  size="small"
                  color="primary"
                  variant="tonal"
                  label
                  class="font-weight-medium"
                >
                  <v-icon start size="14">{{ member.is_representative ? 'mdi-crown' : 'mdi-account-school' }}</v-icon>
                  {{ formatMemberLabel(member) }}
                </v-chip>
              </div>
            </div>

            <!-- Recommendations -->
            <div v-if="proj.recommendations" class="gpms-review-record gpms-review-record--warning text-caption">
              <v-icon size="15" color="warning" class="flex-shrink-0">mdi-lightbulb-outline</v-icon>
              <div>
                <strong class="text-on-surface">{{ $t('gpms.executed.recommendations') }}</strong>
                <span class="ms-1 text-medium-emphasis">{{ proj.recommendations }}</span>
              </div>
            </div>
          </v-card-text>

          <v-divider />

          <!-- Footer (VQA-023: Unified BiDi-safe ISO YYYY-MM-DD Date) -->
          <div class="pa-3 d-flex align-center justify-space-between flex-wrap ga-2">
            <span class="text-caption text-medium-emphasis">
              {{ $t('gpms.executed.completedAt', { date: '' }).trim() }}
              <span class="gpms-date">{{ formatCompletedDate(proj.completed_at) }}</span>
            </span>
            <div class="d-flex align-center ga-2">
              <v-btn
                v-if="proj.summary_file"
                size="small"
                color="primary"
                variant="tonal"
                rounded="lg"
                prepend-icon="mdi-file-download-outline"
                class="font-weight-bold"
                :loading="downloadingId === proj.id"
                @click="downloadSummaryFile(proj)"
              >
                {{ $t('gpms.common.download') }}
              </v-btn>
              <v-chip size="x-small" color="success" variant="tonal" label class="font-weight-bold">
                {{ $t('gpms.executed.completedApproved') }}
              </v-chip>
            </div>
          </div>
        </v-card>
      </v-col>
    </v-row>
  </div>
</template>

<script>
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import { formatStandardDate, notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  components: { GPMSErrorState, GPMSPageHeader },
  name: "ExecutedProjectsView",
  data() {
    return {
      loading: false,
      loadError: false,
      downloadingId: null,
      projects: [],
      tracksList: [],
      academicYearsList: [],
      suggestedProjectsMap: {},
      searchQuery: "",
      selectedTrackId: null,
      selectedYearId: null,
    };
  },
  computed: {
    trackFilterOptions() {
      const seen = new Map();
      for (const tr of this.tracksList || []) {
        if (tr && tr.id !== undefined && tr.id !== null) {
          seen.set(Number(tr.id), {
            id: Number(tr.id),
            label: pickLocalized(tr, "name", this.$i18n.locale) || tr.name_ar || tr.name_en || `#${tr.id}`,
          });
        }
      }
      for (const proj of this.projects) {
        const tid = this.getProjectTrackId(proj);
        if (tid && !seen.has(Number(tid))) {
          seen.set(Number(tid), {
            id: Number(tid),
            label: this.getProjectTrackLabel(proj) || `#${tid}`,
          });
        }
      }
      return Array.from(seen.values());
    },
    yearFilterOptions() {
      const seen = new Map();
      for (const yr of this.academicYearsList || []) {
        if (yr && yr.id !== undefined && yr.id !== null) {
          seen.set(Number(yr.id), {
            id: Number(yr.id),
            label: String(yr.label || yr.name || yr.id),
          });
        }
      }
      for (const proj of this.projects) {
        if (proj.fk_academic_year_id !== undefined && proj.fk_academic_year_id !== null) {
          const yid = Number(proj.fk_academic_year_id);
          if (!seen.has(yid)) {
            seen.set(yid, {
              id: yid,
              label: String(proj.academic_year_name || yid),
            });
          }
        }
      }
      return Array.from(seen.values());
    },
    filteredProjects() {
      return this.projects.filter((p) => {
        if (this.selectedTrackId !== null && this.selectedTrackId !== undefined) {
          const projTrackId = this.getProjectTrackId(p);
          if (Number(projTrackId) !== Number(this.selectedTrackId)) {
            return false;
          }
        }
        if (this.selectedYearId !== null && this.selectedYearId !== undefined) {
          if (Number(p.fk_academic_year_id) !== Number(this.selectedYearId)) {
            return false;
          }
        }
        if (!this.searchQuery) return true;
        const q = this.searchQuery.toLowerCase();
        const membersText = Array.isArray(p.team_members_snapshot)
          ? p.team_members_snapshot
              .map((m) => `${m.full_name_ar || m.student_name || m.name || ""} ${m.academic_no || ""}`)
              .join(" ")
              .toLowerCase()
          : "";
        const trackLabel = (this.getProjectTrackLabel(p) || "").toLowerCase();
        return (
          (p.title && p.title.toLowerCase().includes(q)) ||
          (p.outcome_summary && p.outcome_summary.toLowerCase().includes(q)) ||
          (p.branch_name && p.branch_name.toLowerCase().includes(q)) ||
          (p.section_name && p.section_name.toLowerCase().includes(q)) ||
          (p.academic_year_name && String(p.academic_year_name).toLowerCase().includes(q)) ||
          trackLabel.includes(q) ||
          membersText.includes(q)
        );
      });
    },
  },
  mounted() {
    this.fetchExecuted();
  },
  methods: {
    getProjectTrackId(proj) {
      if (!proj) return null;
      if (proj.fk_track !== undefined && proj.fk_track !== null) {
        return typeof proj.fk_track === "object" ? proj.fk_track.id : proj.fk_track;
      }
      if (proj.track_id !== undefined && proj.track_id !== null) {
        return proj.track_id;
      }
      const sp = this.suggestedProjectsMap[Number(proj.fk_suggested_project)];
      if (sp && sp.fk_track !== undefined && sp.fk_track !== null) {
        return typeof sp.fk_track === "object" ? sp.fk_track.id : sp.fk_track;
      }
      return null;
    },
    getProjectTrackLabel(proj) {
      if (!proj) return "";
      const isEn = this.$i18n.locale === "en";
      if (isEn && proj.track_name_en) return proj.track_name_en;
      if (proj.track_name) return proj.track_name;
      const tid = this.getProjectTrackId(proj);
      if (tid) {
        const trackObj = (this.tracksList || []).find((t) => Number(t.id) === Number(tid));
        if (trackObj) {
          return pickLocalized(trackObj, "name", this.$i18n.locale) || trackObj.name_ar || trackObj.name_en || "";
        }
      }
      const sp = this.suggestedProjectsMap[Number(proj.fk_suggested_project)];
      if (sp) {
        return isEn ? sp.track_name_en || sp.track_name || "" : sp.track_name || sp.track_name_en || "";
      }
      return "";
    },
    formatMemberLabel(member) {
      if (!member) return "";
      const displayName =
        member.full_name_ar ||
        member.student_name ||
        member.name ||
        (member.student_id ? `#${member.student_id}` : this.$t("gpms.common.unspecified"));
      if (member.grade !== undefined && member.grade !== null && member.grade !== "") {
        return `${displayName} (${member.grade}%)`;
      }
      if (member.academic_no) {
        return `${displayName} (${member.academic_no})`;
      }
      return displayName;
    },
    formatCompletedDate(val) {
      const formatted = formatStandardDate(val);
      return formatted === "—" ? this.$t("gpms.common.unspecified") : formatted;
    },
    extractFilename(summaryFile, projId, contentType) {
      if (typeof summaryFile === "string" && summaryFile.trim()) {
        const cleaned = summaryFile.split("?")[0].split("#")[0];
        const parts = cleaned.split("/");
        const candidate = parts[parts.length - 1];
        if (candidate && candidate.includes(".")) {
          try {
            return decodeURIComponent(candidate);
          } catch {
            return candidate;
          }
        }
      }
      if (contentType && contentType.includes("pdf")) {
        return `executed_project_${projId}_summary.pdf`;
      }
      return `executed_project_${projId}_summary`;
    },
    resolveMediaRequestUrl(fileUrl) {
      if (!fileUrl || typeof fileUrl !== "string") return "";
      if (/^https?:\/\//i.test(fileUrl)) {
        return fileUrl;
      }
      const base = shared.api?.defaults?.baseURL || "";
      if (base && fileUrl.startsWith("/")) {
        try {
          const origin = new URL(base, window.location.origin).origin;
          return `${origin}${fileUrl}`;
        } catch {
          return fileUrl;
        }
      }
      return fileUrl;
    },
    async downloadSummaryFile(proj) {
      if (!proj?.summary_file) return;
      this.downloadingId = proj.id;
      let objectUrl = null;
      try {
        const targetUrl = this.resolveMediaRequestUrl(proj.summary_file);
        const res = await shared.api.get(targetUrl, { responseType: "blob" });
        const contentType = res?.headers?.["content-type"] || res?.data?.type || "application/octet-stream";
        const blob = res?.data instanceof Blob ? res.data : new Blob([res.data], { type: contentType });
        objectUrl = window.URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = objectUrl;
        link.setAttribute("download", this.extractFilename(proj.summary_file, proj.id, contentType));
        document.body.appendChild(link);
        link.click();
        link.remove();
      } catch (err) {
        console.error("Error downloading executed project summary file", err);
        notifyToast(this.$t("gpms.executed.downloadError"), "error");
      } finally {
        if (objectUrl) {
          setTimeout(() => window.URL.revokeObjectURL(objectUrl), 1500);
        }
        this.downloadingId = null;
      }
    },
    async fetchExecuted() {
      this.loading = true;
      this.loadError = false;
      try {
        const [execRes, tracksRes, lookRes, suggestedRes] = await Promise.all([
          shared.api.get("gpms/executed-project/"),
          shared.api.get("gpms/project-track/").catch(() => null),
          shared.api.get("gpms/ums-lookups/").catch(() => null),
          shared.api.get("gpms/suggested-project/").catch(() => null),
        ]);
        const items = execRes?.data?.data || execRes?.data?.results || execRes?.data || [];
        this.projects = Array.isArray(items) ? items : [];

        const tracks = tracksRes?.data?.data || tracksRes?.data?.results || tracksRes?.data || [];
        this.tracksList = Array.isArray(tracks) ? tracks : [];

        const lookData = lookRes?.data?.data;
        if (lookData && Array.isArray(lookData.academic_years)) {
          this.academicYearsList = lookData.academic_years;
        }

        const suggestedItems = suggestedRes?.data?.data || suggestedRes?.data?.results || suggestedRes?.data || [];
        const map = {};
        if (Array.isArray(suggestedItems)) {
          for (const sp of suggestedItems) {
            if (sp && sp.id !== undefined && sp.id !== null) {
              map[Number(sp.id)] = sp;
            }
          }
        }
        this.suggestedProjectsMap = map;
      } catch (err) {
        console.error("Error fetching executed projects", err);
        this.loadError = true;
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>
