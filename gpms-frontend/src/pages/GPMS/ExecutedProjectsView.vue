<template>
  <div class="executed-projects-view pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- Header -->
    <GPMSPageHeader
      :title="$t('gpms.executed.title')"
      :description="$t('gpms.executed.description')"
      icon="mdi-archive-star-outline"
    >
      <template #actions>
        <v-btn icon="mdi-refresh" :aria-label="$t('gpms.common.refreshData')" variant="tonal" rounded="lg" :loading="loading" @click="fetchExecuted"></v-btn>
      </template>
      <!-- Search & Filters -->
      <v-divider class="my-4"></v-divider>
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
    </GPMSPageHeader>

    <!-- Loading Skeleton -->
    <GPMSErrorState v-if="loadError" :title="$t('gpms.executed.errorTitle')" :loading="loading" @retry="fetchExecuted" />

    <v-row v-else-if="loading && projects.length === 0">
      <v-col cols="12" md="6" v-for="i in 2" :key="i">
        <v-skeleton-loader type="article, actions" class="rounded-xl border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <!-- Empty State -->
    <v-card v-else-if="filteredProjects.length === 0" class="pa-12 text-center rounded-xl border bg-surface">
      <v-avatar color="surface-variant" size="80" class="mb-4">
        <v-icon size="40" color="primary">mdi-archive-cancel-outline</v-icon>
      </v-avatar>
      <h3 class="text-h6 font-weight-bold mb-2">{{ $t('gpms.executed.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis">{{ $t('gpms.executed.emptySubtitle') }}</p>
    </v-card>

    <!-- SHOWCASE CARDS GRID -->
    <v-row v-else>
      <v-col cols="12" md="6" v-for="proj in filteredProjects" :key="proj.id">
        <v-card class="portfolio-card rounded-xl border elevation-1 h-100 d-flex flex-column bg-surface" hover>
          <!-- Card Header -->
          <div class="pa-4 pb-2 d-flex align-center justify-space-between border-b bg-surface-variant">
            <div class="d-flex align-center ga-2">
              <v-chip size="small" color="primary" variant="flat" class="font-weight-bold">
                {{ $t('gpms.executed.batchLabel', { year: proj.academic_year_name || proj.fk_academic_year_id }) }}
              </v-chip>
              <span class="text-caption font-weight-bold text-on-surface-variant">
                {{ proj.branch_name || proj.fk_branch__name_ar || '' }}
              </span>
            </div>

            <!-- Score Pill -->
            <v-chip size="small" color="success" variant="flat" class="font-weight-black">
              <v-icon start size="14">mdi-star</v-icon>
              {{ $t('gpms.executed.finalScore', { score: proj.final_score }) }}
            </v-chip>
          </div>

          <!-- Body -->
          <v-card-text class="pa-4 flex-grow-1">
            <h3 class="text-h6 font-weight-black text-on-surface mb-2">
              {{ proj.title }}
            </h3>

            <!-- Outcome Summary -->
            <div class="pa-3 rounded-lg bg-surface-variant border mb-3">
              <div class="text-caption font-weight-bold text-primary mb-1">
                <v-icon start size="14">mdi-check-all</v-icon>
                {{ $t('gpms.executed.outcomeSummaryLabel') }}
              </div>
              <p class="text-body-2 text-on-surface mb-0">
                {{ proj.outcome_summary || $t('gpms.executed.defaultOutcome') }}
              </p>
            </div>

            <!-- Team Members Snapshot -->
            <div class="mb-3" v-if="proj.team_members_snapshot && proj.team_members_snapshot.length">
              <div class="text-caption font-weight-bold text-on-surface-variant mb-1">{{ $t('gpms.executed.teamAndGrades') }}</div>
              <div class="d-flex flex-wrap ga-2">
                <v-chip
                  v-for="(member, idx) in proj.team_members_snapshot"
                  :key="idx"
                  size="small"
                  color="primary"
                  variant="tonal"
                  class="font-weight-bold"
                >
                  <v-icon start size="14" color="primary">mdi-account-school</v-icon>
                  {{ member.name }} ({{ member.grade }}%)
                </v-chip>
              </div>
            </div>

            <!-- Recommendations -->
            <div v-if="proj.recommendations" class="pa-2 rounded bg-surface-variant text-caption text-warning">
              <strong>{{ $t('gpms.executed.recommendations') }}</strong> {{ proj.recommendations }}
            </div>
          </v-card-text>

          <v-divider></v-divider>

          <div class="pa-3 bg-surface d-flex align-center justify-space-between">
            <span class="text-caption text-on-surface-variant">
              {{ $t('gpms.executed.completedAt', { date: proj.completed_at ? proj.completed_at.split(' ')[0] : '2026' }) }}
            </span>
            <v-chip size="x-small" color="success" variant="tonal" class="font-weight-bold">
              {{ $t('gpms.executed.completedApproved') }}
            </v-chip>
          </div>
        </v-card>
      </v-col>
    </v-row>
  </div>
</template>

<script>
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import GPMSWorkflowTimeline from "@/components/gpms/GPMSWorkflowTimeline.vue";
import { getStatusMeta } from "@/utils/gpmsStatus";
import shared from "external-components";

export default {
  components: { GPMSErrorState, GPMSPageHeader, GPMSStatusBadge, GPMSWorkflowTimeline },
  name: "ExecutedProjectsView",
  data() {
    return {
      loading: false,
      loadError: false,
      projects: [],
      searchQuery: "",
    };
  },
  computed: {
    filteredProjects() {
      if (!this.searchQuery) return this.projects;
      const q = this.searchQuery.toLowerCase();
      return this.projects.filter(
        (p) =>
          (p.title && p.title.toLowerCase().includes(q)) ||
          (p.outcome_summary && p.outcome_summary.toLowerCase().includes(q)) ||
          (p.fk_branch__name_ar && p.fk_branch__name_ar.toLowerCase().includes(q))
      );
    },
  },
  mounted() {
    this.fetchExecuted();
  },
  methods: {
    async fetchExecuted() {
      this.loading = true;
      this.loadError = false;
      try {
        const res = await shared.api.get("gpms/executed-project/");
        const items = res?.data?.data || res?.data?.results || res?.data || [];
        this.projects = Array.isArray(items) ? items : [];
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

<style scoped>
.portfolio-card {
  transition: all 0.2s ease-in-out;
  }

.portfolio-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 24px -8px rgba(0, 0, 0, 0.12) !important;
}
</style>

