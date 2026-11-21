<template>
  <div class="gpms-dashboard pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.dashboard.title')"
      :description="$t('gpms.dashboard.description')"
      icon="mdi-school-outline"
      show-refresh
      :loading="loading"
      @refresh="loadDashboardData"
    >
      <template #actions>
        <v-chip v-if="stats.user_context?.roles?.length" color="primary" variant="tonal" label class="font-weight-bold">
          <v-icon start icon="mdi-account-badge-outline" size="16" aria-hidden="true" />
          {{ $t('gpms.dashboard.rolePrefix') }}: {{ stats.user_context.roles.join(' / ') }}
        </v-chip>
        <v-btn color="primary" variant="tonal" rounded="lg" prepend-icon="mdi-compass-outline" @click="$router.push({ name: 'gpms-student-portal' })">
          {{ $t('gpms.dashboard.studentPortalBtn') }}
        </v-btn>
      </template>
    </GPMSPageHeader>

    <!-- Loading Skeleton -->
    <v-row v-if="loading && !statsLoaded">
      <v-col cols="12" sm="6" lg="3" v-for="i in 4" :key="i">
        <v-skeleton-loader type="card" class="rounded-xl"></v-skeleton-loader>
      </v-col>
    </v-row>

    <GPMSErrorState
      v-else-if="loadError && !statsLoaded"
      :title="$t('gpms.dashboard.errorTitle')"
      :message="$t('gpms.dashboard.errorMessage')"
      :loading="loading"
      @retry="loadDashboardData"
    />

    <!-- Key Metric Stat Cards -->
    <v-row v-else class="mb-4">
      <!-- 1. Suggested Projects -->
      <v-col cols="12" sm="6" lg="3">
        <v-card class="stat-card stat-primary rounded-xl elevation-1 h-100 pa-4" border hover @click="$router.push({ name: 'gpms-suggested-projects' })">
          <div class="d-flex justify-space-between align-start mb-3">
            <div>
              <div class="text-caption font-weight-bold text-medium-emphasis mb-1">{{ $t('gpms.dashboard.suggestedProjectsCard') }}</div>
              <div class="text-h4 font-weight-black text-primary">{{ stats.projects?.total || 0 }}</div>
            </div>
            <v-avatar color="surface-variant" rounded="lg" size="48">
              <v-icon color="primary" size="28">mdi-lightbulb-on-outline</v-icon>
            </v-avatar>
          </div>
          <v-divider class="my-2"></v-divider>
          <div class="d-flex justify-space-between text-caption font-weight-medium">
            <span class="text-success font-weight-bold">
              <v-icon size="14" color="success">mdi-check-circle</v-icon>
              {{ $t('gpms.dashboard.publishedCount', { count: stats.projects?.published || 0 }) }}
            </span>
            <span class="text-warning font-weight-bold">
              <v-icon size="14" color="warning">mdi-clock-outline</v-icon>
              {{ $t('gpms.dashboard.pendingReviewCount', { count: stats.projects?.pending_review || 0 }) }}
            </span>
          </div>
        </v-card>
      </v-col>

      <!-- 2. Project Teams -->
      <v-col cols="12" sm="6" lg="3">
        <v-card class="stat-card stat-success rounded-xl elevation-1 h-100 pa-4" border hover @click="$router.push({ name: 'gpms-teams' })">
          <div class="d-flex justify-space-between align-start mb-3">
            <div>
              <div class="text-caption font-weight-bold text-medium-emphasis mb-1">{{ $t('gpms.dashboard.activeTeamsCard') }}</div>
              <div class="text-h4 font-weight-black text-primary">{{ stats.teams?.total || 0 }}</div>
            </div>
            <v-avatar color="surface-variant" rounded="lg" size="48">
              <v-icon color="primary" size="28">mdi-account-group-outline</v-icon>
            </v-avatar>
          </div>
          <v-divider class="my-2"></v-divider>
          <div class="d-flex justify-space-between text-caption font-weight-medium">
            <span class="text-info font-weight-bold">
              <v-icon size="14" color="info">mdi-account-clock</v-icon>
              {{ $t('gpms.dashboard.formingCount', { count: stats.teams?.forming || 0 }) }}
            </span>
            <span class="text-success font-weight-bold">
              <v-icon size="14" color="success">mdi-check-decagram</v-icon>
              {{ $t('gpms.dashboard.approvedActiveCount', { count: (stats.teams?.approved || 0) + (stats.teams?.in_progress || 0) }) }}
            </span>
          </div>
        </v-card>
      </v-col>

      <!-- 3. Proposals -->
      <v-col cols="12" sm="6" lg="3">
        <v-card class="stat-card stat-secondary rounded-xl elevation-1 h-100 pa-4" border hover @click="$router.push({ name: 'gpms-proposals' })">
          <div class="d-flex justify-space-between align-start mb-3">
            <div>
              <div class="text-caption font-weight-bold text-medium-emphasis mb-1">{{ $t('gpms.dashboard.proposalsCard') }}</div>
              <div class="text-h4 font-weight-black text-secondary">{{ stats.proposals?.total || 0 }}</div>
            </div>
            <v-avatar color="surface-variant" rounded="lg" size="48">
              <v-icon color="secondary" size="28">mdi-file-document-edit-outline</v-icon>
            </v-avatar>
          </div>
          <v-divider class="my-2"></v-divider>
          <div class="d-flex justify-space-between text-caption font-weight-medium">
            <span class="text-warning font-weight-bold">
              <v-icon size="14" color="warning">mdi-account-search</v-icon>
              {{ $t('gpms.dashboard.supervisorReviewCount', { count: stats.proposals?.pending_supervisor || 0 }) }}
            </span>
            <span class="text-success font-weight-bold">
              <v-icon size="14" color="success">mdi-checkbox-marked-circle</v-icon>
              {{ $t('gpms.dashboard.finalApprovedCount', { count: stats.proposals?.final_approved || 0 }) }}
            </span>
          </div>
        </v-card>
      </v-col>

      <!-- 4. Pending Requests -->
      <v-col cols="12" sm="6" lg="3">
        <v-card class="stat-card stat-amber rounded-xl elevation-1 h-100 pa-4" border hover @click="$router.push({ name: 'gpms-join-requests' })">
          <div class="d-flex justify-space-between align-start mb-3">
            <div>
              <div class="text-caption font-weight-bold text-medium-emphasis mb-1">{{ $t('gpms.dashboard.pendingRequestsCard') }}</div>
              <div class="text-h4 font-weight-black text-warning">
                {{ (stats.pending_join_requests || 0) + (stats.pending_withdrawal_requests || 0) }}
              </div>
            </div>
            <v-avatar color="surface-variant" rounded="lg" size="48">
              <v-icon color="warning" size="28">mdi-bell-badge-outline</v-icon>
            </v-avatar>
          </div>
          <v-divider class="my-2"></v-divider>
          <div class="d-flex justify-space-between text-caption font-weight-medium">
            <span class="text-warning font-weight-bold">
              <v-icon size="14" color="warning">mdi-account-plus</v-icon>
              {{ $t('gpms.dashboard.pendingJoinCount', { count: stats.pending_join_requests || 0 }) }}
            </span>
            <span class="text-error font-weight-bold">
              <v-icon size="14" color="error">mdi-account-minus</v-icon>
              {{ $t('gpms.dashboard.pendingWithdrawCount', { count: stats.pending_withdrawal_requests || 0 }) }}
            </span>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- Operational Shortcuts & Fast Navigation -->
    <v-card class="mb-6 rounded-xl pa-5 elevation-1" border>
      <div class="d-flex align-center justify-space-between mb-4">
        <div class="d-flex align-center ga-2">
          <v-icon color="primary">mdi-lightning-bolt-circle</v-icon>
          <h2 class="text-h6 font-weight-bold mb-0">{{ $t('gpms.dashboard.quickOpsTitle') }}</h2>
        </div>
        <span class="text-caption text-medium-emphasis">{{ $t('gpms.dashboard.quickOpsSubtitle') }}</span>
      </div>

      <v-row>
        <v-col cols="12" sm="6" md="3">
          <v-btn
            block
            size="large"
            color="primary"
            variant="tonal"
            class="rounded-lg font-weight-bold py-6 d-flex align-center justify-start ga-3"
            prepend-icon="mdi-folder-plus-outline"
            @click="$router.push({ name: 'gpms-suggested-projects' })"
          >
            <span>{{ $t('gpms.dashboard.browseProjectsBtn') }}</span>
          </v-btn>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-btn
            block
            size="large"
            color="primary"
            variant="tonal"
            class="rounded-lg font-weight-bold py-6 d-flex align-center justify-start ga-3"
            prepend-icon="mdi-account-multiple-check"
            @click="$router.push({ name: 'gpms-teams' })"
          >
            <span>{{ $t('gpms.dashboard.manageTeamsBtn') }}</span>
          </v-btn>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-btn
            block
            size="large"
            color="secondary"
            variant="tonal"
            class="rounded-lg font-weight-bold py-6 d-flex align-center justify-start ga-3"
            prepend-icon="mdi-file-check-outline"
            @click="$router.push({ name: 'gpms-proposals' })"
          >
            <span>{{ $t('gpms.dashboard.reviewProposalsBtn') }}</span>
          </v-btn>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-btn
            block
            size="large"
            color="warning"
            variant="tonal"
            class="rounded-lg font-weight-bold py-6 d-flex align-center justify-start ga-3"
            prepend-icon="mdi-lightbulb-on-outline"
            @click="$router.push({ name: 'gpms-student-suggestions' })"
          >
            <span>{{ $t('gpms.dashboard.studentIdeasBtn') }}</span>
          </v-btn>
        </v-col>
      </v-row>
    </v-card>

    <!-- Two-Column Breakdown: Project Tracks & Lifecycle Progression -->
    <v-row>
      <!-- Tracks & Sectors Breakdown -->
      <v-col cols="12" lg="7">
        <v-card class="rounded-xl pa-5 elevation-1 h-100" border>
          <div class="d-flex align-center justify-space-between mb-4">
            <div class="d-flex align-center ga-2">
              <v-icon color="primary">mdi-chart-pie</v-icon>
              <h3 class="text-subtitle-1 font-weight-bold mb-0">{{ $t('gpms.dashboard.tracksTitle') }}</h3>
            </div>
            <v-chip size="x-small" color="primary" variant="flat">{{ $t('gpms.dashboard.liveStatsChip') }}</v-chip>
          </div>

          <v-list density="compact" class="pa-0">
            <v-list-item v-for="track in computedTracks" :key="track.id || track.name" class="px-0 py-2">
              <template v-slot:prepend>
                <v-avatar color="surface-variant" size="36" class="me-3 rounded-lg">
                  <v-icon color="primary" size="20">mdi-transit-connection-variant</v-icon>
                </v-avatar>
              </template>
              <v-list-item-title class="font-weight-bold text-body-2">{{ track.name }}</v-list-item-title>
              <v-list-item-subtitle class="text-caption text-medium-emphasis">
                {{ $t('gpms.dashboard.trackSubtitle', { published: track.published_count, total: track.count }) }}
              </v-list-item-subtitle>
              <template v-slot:append>
                <div class="d-flex align-center ga-3" style="min-width: 140px;">
                  <v-progress-linear
                    :model-value="track.percent"
                    color="primary"
                    height="8"
                    rounded
                  ></v-progress-linear>
                  <span class="text-caption font-weight-bold text-medium-emphasis" style="min-width: 32px;">{{ track.count }}</span>
                </div>
              </template>
            </v-list-item>
          </v-list>
        </v-card>
      </v-col>

      <!-- Academic Journey & Milestones Summary -->
      <v-col cols="12" lg="5">
        <v-card class="rounded-xl pa-5 elevation-1 h-100" border>
          <div class="d-flex align-center justify-space-between mb-4">
            <div class="d-flex align-center ga-2">
              <v-icon color="primary">mdi-map-marker-path</v-icon>
              <h3 class="text-subtitle-1 font-weight-bold mb-0">{{ $t('gpms.dashboard.journeyTitle') }}</h3>
            </div>
            <v-btn variant="text" size="small" color="primary" @click="$router.push({ name: 'gpms-journey-steps' })">
              {{ $t('gpms.dashboard.viewFullPath') }}
            </v-btn>
          </div>

          <v-timeline density="compact" align="start" truncate-line="both">
            <v-timeline-item dot-color="success" size="x-small">
              <div class="font-weight-bold text-body-2 text-success">{{ $t('gpms.dashboard.stage1Title') }}</div>
              <div class="text-caption text-medium-emphasis">{{ $t('gpms.dashboard.stage1Desc') }}</div>
            </v-timeline-item>
            <v-timeline-item dot-color="primary" size="x-small">
              <div class="font-weight-bold text-body-2 text-primary">{{ $t('gpms.dashboard.stage2Title') }}</div>
              <div class="text-caption text-medium-emphasis">{{ $t('gpms.dashboard.stage2Desc') }}</div>
            </v-timeline-item>
            <v-timeline-item dot-color="warning" size="x-small">
              <div class="font-weight-bold text-body-2 text-warning">{{ $t('gpms.dashboard.stage3Title') }}</div>
              <div class="text-caption text-medium-emphasis">{{ $t('gpms.dashboard.stage3Desc') }}</div>
            </v-timeline-item>
            <v-timeline-item dot-color="primary" size="x-small">
              <div class="font-weight-bold text-body-2 text-primary">{{ $t('gpms.dashboard.stage4Title') }}</div>
              <div class="text-caption text-medium-emphasis">{{ $t('gpms.dashboard.stage4Desc') }}</div>
            </v-timeline-item>
          </v-timeline>
        </v-card>
      </v-col>
    </v-row>
  </div>
</template>

<script>
import shared from "external-components";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import { pickLocalized } from "@/utils/gpmsI18n";

export default {
  name: "GPMSDashboardView",
  components: { GPMSPageHeader, GPMSErrorState },
  data() {
    return {
      loading: false,
      statsLoaded: false,
      loadError: false,
      stats: {
        user_context: { roles: [] },
        projects: { total: 0, published: 0, pending_review: 0 },
        teams: { total: 0, forming: 0, pending_approval: 0, approved: 0, in_progress: 0 },
        proposals: { total: 0, pending_supervisor: 0, final_approved: 0 },
        pending_join_requests: 0,
        pending_withdrawal_requests: 0,
        pending_inquiries: 0,
        tracks_breakdown: [],
      },
    };
  },
  computed: {
    computedTracks() {
      const totalProj = Math.max(this.stats.projects?.total || 1, 1);
      if (this.stats.tracks_breakdown && this.stats.tracks_breakdown.length > 0) {
        return this.stats.tracks_breakdown.map((t) => ({
          id: t.id,
          name: pickLocalized(t, "name", this.$i18n.locale),
          count: t.projects_count || 0,
          published_count: t.published_count || 0,
          percent: Math.round(((t.projects_count || 0) / totalProj) * 100),
        }));
      }
      return [];
    },
  },
  mounted() {
    this.loadDashboardData();
  },
  methods: {
    async loadDashboardData() {
      this.loading = true;
      this.loadError = false;
      try {
        const res = await shared.api.get("gpms/dashboard/");
        if (res?.data?.data) {
          this.stats = res.data.data;
          this.statsLoaded = true;
        } else {
          this.loadError = true;
        }
      } catch (err) {
        this.loadError = true;
        console.warn("Could not load dashboard stats from API", err);
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>

<style scoped>
.header-gradient {
  background: rgb(var(--v-theme-primary));
}

.stat-card {
  transition: all 0.25s ease-in-out;
  cursor: pointer;
  }

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 20px -10px rgba(0, 0, 0, 0.15) !important;
}

.stat-primary { border-top: 4px solid #2563eb; }
.stat-success { border-top: 4px solid rgb(var(--v-theme-success)); }
.stat-secondary  { border-top: 4px solid rgb(var(--v-theme-secondary)); }
.stat-amber   { border-top: 4px solid #d97706; }
</style>
