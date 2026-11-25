<template>
  <div class="gpms-dashboard gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.dashboard.title')"
      :description="$t('gpms.dashboard.description')"
      icon="mdi-school-outline"
      show-refresh
      :loading="loading"
      @refresh="loadDashboardData"
    >
      <template #actions>
        <v-chip
          v-if="formattedRolesLabel"
          color="primary"
          variant="tonal"
          label
          size="small"
          class="font-weight-bold gpms-wrap-chip"
        >
          <v-icon start icon="mdi-account-badge-outline" size="15" aria-hidden="true" />
          {{ $t('gpms.dashboard.rolePrefix') }}: {{ formattedRolesLabel }}
        </v-chip>
        <v-btn
          v-if="canAccess('gpms-student-portal')"
          color="primary"
          variant="tonal"
          rounded="lg"
          size="small"
          prepend-icon="mdi-compass-outline"
          class="font-weight-bold"
          @click="navigateIfAllowed('gpms-student-portal')"
        >
          {{ $t('gpms.dashboard.studentPortalBtn') }}
        </v-btn>
      </template>
    </GPMSPageHeader>

    <!-- Loading Skeleton -->
    <v-row v-if="loading && !statsLoaded">
      <v-col cols="12" sm="6" lg="3" v-for="i in 4" :key="i">
        <v-skeleton-loader type="card" class="rounded-lg border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <GPMSErrorState
      v-else-if="loadError && !statsLoaded"
      :title="$t('gpms.dashboard.errorTitle')"
      :message="$t('gpms.dashboard.errorMessage')"
      :loading="loading"
      @retry="loadDashboardData"
    />

    <template v-else>
      <!-- Role-Tailored "Needs My Action" Queue -->
      <section v-if="actionQueueItems.length" class="mb-5" :aria-label="$t('gpms.dashboard.actionQueueTitle')">
        <div class="gpms-card-header mb-3">
          <div class="d-flex align-center ga-2 min-w-0">
            <v-icon color="primary" size="20" aria-hidden="true">mdi-bell-ring-outline</v-icon>
            <h2 class="text-subtitle-1 font-weight-bold mb-0 text-on-surface gpms-wrap-text">
              {{ $t('gpms.dashboard.actionQueueTitle') }}
            </h2>
          </div>
          <v-chip size="x-small" :color="totalActionCount > 0 ? 'warning' : 'success'" variant="tonal" label class="font-weight-bold">
            {{ totalActionCount > 0 ? $t('gpms.dashboard.pendingActionTotal', { count: totalActionCount }) : $t('gpms.dashboard.allCaughtUp') }}
          </v-chip>
        </div>

        <v-row dense>
          <v-col
            v-for="item in actionQueueItems"
            :key="item.key"
            cols="12"
            sm="6"
            :lg="actionQueueColSize"
          >
            <v-card
              class="gpms-card pa-4 h-100 d-flex align-center justify-space-between ga-3"
              :class="{ 'gpms-card--interactive': item.clickable }"
              elevation="0"
              :role="item.clickable ? 'button' : undefined"
              :tabindex="item.clickable ? 0 : undefined"
              @click="item.clickable && navigateIfAllowed(item.routeName)"
              @keydown.enter="item.clickable && navigateIfAllowed(item.routeName)"
            >
              <div class="d-flex align-center ga-3 min-w-0 flex-grow-1">
                <v-avatar :color="item.count > 0 ? item.color : 'secondary'" variant="tonal" rounded="lg" size="40" class="flex-shrink-0">
                  <v-icon :icon="item.icon" size="20" aria-hidden="true" />
                </v-avatar>
                <div class="min-w-0">
                  <div class="text-body-2 font-weight-bold text-on-surface gpms-wrap-text">
                    {{ item.title }}
                  </div>
                  <div class="text-caption text-medium-emphasis gpms-wrap-text">
                    {{ item.subtitle }}
                  </div>
                </div>
              </div>
              <div class="d-flex align-center ga-1 flex-shrink-0">
                <v-chip
                  size="small"
                  :color="item.count > 0 ? item.color : 'secondary'"
                  :variant="item.count > 0 ? 'flat' : 'tonal'"
                  label
                  class="font-weight-bold gpms-ltr-token"
                >
                  {{ item.count }}
                </v-chip>
                <v-icon
                  v-if="item.clickable"
                  size="16"
                  color="medium-emphasis"
                  :icon="$i18n.locale === 'ar' ? 'mdi-chevron-left' : 'mdi-chevron-right'"
                  aria-hidden="true"
                />
              </div>
            </v-card>
          </v-col>
        </v-row>
      </section>

      <!-- Key Metric Stat Cards -->
      <v-row class="mb-5">
        <v-col
          v-for="card in visibleKpiCards"
          :key="card.key"
          cols="12"
          sm="6"
          :lg="kpiColSize"
        >
          <v-card
            class="gpms-card kpi-card h-100 pa-4 d-flex flex-column justify-space-between"
            :class="{ 'gpms-card--interactive': card.clickable }"
            elevation="0"
            :role="card.clickable ? 'button' : undefined"
            :tabindex="card.clickable ? 0 : undefined"
            @click="card.clickable && navigateIfAllowed(card.routeName)"
            @keydown.enter="card.clickable && navigateIfAllowed(card.routeName)"
          >
            <div class="d-flex justify-space-between align-start ga-3 mb-3">
              <div class="min-w-0">
                <div class="text-caption font-weight-bold text-medium-emphasis mb-2 gpms-wrap-text">
                  {{ card.title }}
                </div>
                <h2 class="gpms-kpi-value" :class="`text-${card.color}`">
                  {{ card.value }}
                </h2>
              </div>
              <v-avatar :color="card.color" variant="tonal" rounded="lg" size="46" class="flex-shrink-0">
                <v-icon :icon="card.icon" size="24" aria-hidden="true" />
              </v-avatar>
            </div>

            <div>
              <v-divider class="mb-2" />
              <div class="d-flex flex-wrap justify-space-between ga-2 text-caption font-weight-medium">
                <span :class="`text-${card.leftColor} font-weight-bold d-inline-flex align-center ga-1`">
                  <v-icon size="14" :color="card.leftColor">{{ card.leftIcon }}</v-icon>
                  {{ card.leftText }}
                </span>
                <span :class="`text-${card.rightColor} font-weight-bold d-inline-flex align-center ga-1`">
                  <v-icon size="14" :color="card.rightColor">{{ card.rightIcon }}</v-icon>
                  {{ card.rightText }}
                </span>
              </div>
            </div>
          </v-card>
        </v-col>
      </v-row>

      <!-- Two-Column Breakdown: Project Tracks & Dynamic Stage Summary -->
      <v-row>
        <!-- Tracks & Sectors Breakdown -->
        <v-col cols="12" lg="7">
          <v-card class="gpms-card pa-4 pa-sm-5 h-100" elevation="0">
            <div class="gpms-card-header mb-4">
              <div class="d-flex align-center ga-2 min-w-0">
                <v-avatar color="primary" variant="tonal" size="36" rounded="lg" class="flex-shrink-0">
                  <v-icon color="primary" size="19">mdi-chart-pie</v-icon>
                </v-avatar>
                <h3 class="text-subtitle-1 font-weight-bold mb-0 gpms-wrap-text">{{ $t('gpms.dashboard.tracksTitle') }}</h3>
              </div>
              <v-chip size="x-small" color="primary" variant="tonal" label class="font-weight-bold">
                {{ $t('gpms.dashboard.liveStatsChip') }}
              </v-chip>
            </div>

            <div v-if="computedTracks.length === 0" class="py-8 text-center text-body-2 text-medium-emphasis">
              {{ $t('gpms.common.noData') }}
            </div>

            <div v-else class="d-flex flex-column ga-4">
              <div v-for="track in computedTracks" :key="track.id || track.name" class="track-row">
                <div class="d-flex align-center justify-space-between ga-2 mb-1">
                  <div class="min-w-0">
                    <div class="font-weight-bold text-body-2 text-on-surface gpms-wrap-text">{{ track.name }}</div>
                    <div class="text-caption text-medium-emphasis gpms-wrap-text">
                      {{ $t('gpms.dashboard.trackSubtitle', { published: track.published_count, total: track.count }) }}
                    </div>
                  </div>
                  <span class="text-body-2 font-weight-black text-primary flex-shrink-0 gpms-ltr-token">
                    {{ track.count }}
                  </span>
                </div>
                <div class="gpms-progress-wrap">
                  <v-progress-linear
                    :model-value="track.percent"
                    color="primary"
                    bg-color="surface-variant"
                    height="7"
                    rounded
                  />
                </div>
              </div>
            </div>
          </v-card>
        </v-col>

        <!-- Dynamic Lifecycle Stages Summary (Actionable Navigation Cards) -->
        <v-col cols="12" lg="5">
          <v-card class="gpms-card pa-4 pa-sm-5 h-100" elevation="0">
            <div class="gpms-card-header mb-4">
              <div class="d-flex align-center ga-2 min-w-0">
                <v-avatar color="primary" variant="tonal" size="34" rounded="lg" class="flex-shrink-0">
                  <v-icon color="primary" size="18">mdi-map-marker-path</v-icon>
                </v-avatar>
                <h3 class="text-subtitle-1 font-weight-bold mb-0 gpms-wrap-text">{{ $t('gpms.dashboard.journeyTitle') }}</h3>
              </div>
              <v-btn
                v-if="canAccess('gpms-journey-steps')"
                variant="text"
                size="small"
                color="primary"
                class="font-weight-bold"
                @click="navigateIfAllowed('gpms-journey-steps')"
              >
                {{ $t('gpms.dashboard.viewFullPath') }}
              </v-btn>
            </div>

            <div class="d-flex flex-column ga-3">
              <div
                v-for="stage in lifecycleStageCards"
                :key="stage.key"
                class="stage-nav-card gpms-inner-panel d-flex align-start justify-space-between ga-3"
                :class="{ 'stage-nav-card--clickable': stage.clickable }"
                :role="stage.clickable ? 'button' : undefined"
                :tabindex="stage.clickable ? 0 : undefined"
                @click="stage.clickable && navigateIfAllowed(stage.routeName)"
                @keydown.enter="stage.clickable && navigateIfAllowed(stage.routeName)"
              >
                <div class="d-flex align-start ga-3 min-w-0 flex-grow-1">
                  <v-avatar :color="stage.color" variant="tonal" size="34" rounded="lg" class="flex-shrink-0 mt-1">
                    <v-icon :icon="stage.icon" size="18" aria-hidden="true" />
                  </v-avatar>
                  <div class="min-w-0">
                    <div class="font-weight-bold text-body-2 text-on-surface gpms-wrap-text">
                      {{ stage.title }}
                    </div>
                    <div class="text-caption text-medium-emphasis gpms-wrap-text mt-1">
                      {{ stage.summary }}
                    </div>
                  </div>
                </div>
                <v-chip
                  size="x-small"
                  :color="stage.color"
                  variant="tonal"
                  label
                  class="font-weight-bold flex-shrink-0 gpms-ltr-token"
                >
                  {{ stage.count }}
                </v-chip>
              </div>
            </div>
          </v-card>
        </v-col>
      </v-row>
    </template>
  </div>
</template>

<script>
import shared from "external-components";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import { hasCoreScreenAccess, pickLocalized } from "@/utils/gpmsI18n";

export default {
  name: "GPMSDashboardView",
  components: { GPMSPageHeader, GPMSErrorState },
  data() {
    return {
      loading: false,
      statsLoaded: false,
      loadError: false,
      stats: {
        user_context: { roles: [], role_codes: [] },
        action_queue: null,
        projects: { total: 0, draft: 0, published: 0, pending_review: 0, changes_requested: 0 },
        teams: { total: 0, forming: 0, pending_section: 0, pending_approval: 0, approved: 0, in_progress: 0, completed: 0, rejected: 0 },
        proposals: { total: 0, pending_supervisor: 0, pending_head: 0, changes_requested: 0, final_approved: 0 },
        executed_projects: { total: 0, active: 0, completed: 0 },
        pending_join_requests: 0,
        pending_withdrawal_requests: 0,
        pending_inquiries: 0,
        tracks_breakdown: [],
      },
    };
  },
  computed: {
    normalizedRoles() {
      const raw = this.stats.user_context?.roles || [];
      if (!Array.isArray(raw)) return [];
      return raw
        .map((r) => {
          if (typeof r === "string") {
            const key = `gpms.roles.roleNames.${r}`;
            const translated = this.$t(key);
            return {
              code: r,
              label: translated && translated !== key ? translated : r,
            };
          }
          if (r && typeof r === "object") {
            const code = r.code || "";
            const key = code ? `gpms.roles.roleNames.${code}` : "";
            const translated = key ? this.$t(key) : "";
            const label =
              this.$i18n.locale === "en" && translated && translated !== key
                ? translated
                : r.label || (translated && translated !== key ? translated : code);
            return { code, label };
          }
          return null;
        })
        .filter((r) => r && r.label);
    },
    formattedRolesLabel() {
      return this.normalizedRoles.map((r) => r.label).join(" / ");
    },
    primaryRoleCode() {
      if (this.stats.action_queue?.role) return this.stats.action_queue.role;
      const codes = this.stats.user_context?.role_codes || this.normalizedRoles.map((r) => r.code);
      if (this.stats.user_context?.is_central || codes.includes("R01")) return "R01";
      if (codes.includes("R02")) return "R02";
      if (codes.includes("R05")) return "R05";
      if (codes.includes("R06")) return "R06";
      if (codes.includes("R04")) return "R04";
      return codes[0] || "";
    },
    actionQueueItems() {
      const aq = this.stats.action_queue || {};
      const role = this.primaryRoleCode;
      const proj = this.stats.projects || {};
      const teams = this.stats.teams || {};
      const prop = this.stats.proposals || {};
      const exec = this.stats.executed_projects || {};
      const pendingReqs = (this.stats.pending_join_requests || 0) + (this.stats.pending_withdrawal_requests || 0);
      const items = [];

      if (role === "R06") {
        items.push(
          {
            key: "sup_teams",
            title: this.$t("gpms.dashboard.queueMyAssignedTeams"),
            subtitle: this.$t("gpms.dashboard.queueMyAssignedTeamsSub"),
            count: aq.my_teams ?? (teams.approved || 0) + (teams.in_progress || 0),
            color: "primary",
            icon: "mdi-account-group-outline",
            routeName: "gpms-teams",
            clickable: this.canAccess("gpms-teams"),
          },
          {
            key: "sup_proposals",
            title: this.$t("gpms.dashboard.queueProposalsReview"),
            subtitle: this.$t("gpms.dashboard.queueProposalsReviewSub"),
            count: aq.pending_proposals ?? prop.pending_supervisor ?? 0,
            color: "warning",
            icon: "mdi-file-document-edit-outline",
            routeName: "gpms-proposals",
            clickable: this.canAccess("gpms-proposals"),
          },
          {
            key: "sup_progress",
            title: this.$t("gpms.dashboard.queueProgressReview"),
            subtitle: this.$t("gpms.dashboard.queueProgressReviewSub"),
            count: aq.pending_progress ?? 0,
            color: "info",
            icon: "mdi-timeline-check-outline",
            routeName: "gpms-yearly-roadmaps",
            clickable: this.canAccess("gpms-yearly-roadmaps"),
          }
        );
      } else if (role === "R05") {
        items.push(
          {
            key: "chair_teams",
            title: this.$t("gpms.dashboard.queueTeamsApproval"),
            subtitle: this.$t("gpms.dashboard.queueTeamsApprovalSub"),
            count: aq.teams_awaiting_approval ?? teams.pending_approval ?? 0,
            color: "warning",
            icon: "mdi-account-check-outline",
            routeName: "gpms-teams",
            clickable: this.canAccess("gpms-teams"),
          },
          {
            key: "chair_proposals",
            title: this.$t("gpms.dashboard.queueProposalsDecision"),
            subtitle: this.$t("gpms.dashboard.queueProposalsDecisionSub"),
            count: aq.proposals_awaiting_decision ?? prop.pending_head ?? 0,
            color: "info",
            icon: "mdi-gavel",
            routeName: "gpms-proposals",
            clickable: this.canAccess("gpms-proposals"),
          },
          {
            key: "chair_requests",
            title: this.$t("gpms.dashboard.queuePendingRequests"),
            subtitle: this.$t("gpms.dashboard.queuePendingRequestsSub"),
            count: aq.pending_requests ?? pendingReqs,
            color: "error",
            icon: "mdi-inbox-arrow-down-outline",
            routeName: "gpms-join-requests",
            clickable: this.canAccess("gpms-join-requests"),
          }
        );
      } else if (role === "R04") {
        items.push(
          {
            key: "uni_section",
            title: this.$t("gpms.dashboard.queuePendingSection"),
            subtitle: this.$t("gpms.dashboard.queuePendingSectionSub"),
            count: aq.teams_pending_section ?? teams.pending_section ?? 0,
            color: "warning",
            icon: "mdi-domain",
            routeName: "gpms-teams",
            clickable: this.canAccess("gpms-teams"),
          },
          {
            key: "uni_pub",
            title: this.$t("gpms.dashboard.queuePendingPublications"),
            subtitle: this.$t("gpms.dashboard.queuePendingPublicationsSub"),
            count: aq.pending_publications ?? proj.pending_review ?? 0,
            color: "primary",
            icon: "mdi-publish",
            routeName: "gpms-suggested-projects",
            clickable: this.canAccess("gpms-suggested-projects"),
          },
          {
            key: "uni_inquiries",
            title: this.$t("gpms.dashboard.queuePendingInquiries"),
            subtitle: this.$t("gpms.dashboard.queuePendingInquiriesSub"),
            count: aq.pending_inquiries ?? this.stats.pending_inquiries ?? 0,
            color: "info",
            icon: "mdi-message-question-outline",
            routeName: "gpms-student-portal",
            clickable: this.canAccess("gpms-student-portal"),
          },
          {
            key: "uni_executed",
            title: this.$t("gpms.dashboard.queueExecutedProjects"),
            subtitle: this.$t("gpms.dashboard.queueExecutedProjectsSub"),
            count: aq.executed_projects ?? exec.total ?? 0,
            color: "success",
            icon: "mdi-archive-check-outline",
            routeName: "gpms-executed-projects",
            clickable: this.canAccess("gpms-executed-projects"),
          }
        );
      } else if (role === "R01" || role === "R02" || this.stats.user_context?.is_central) {
        items.push(
          {
            key: "admin_pub",
            title: this.$t("gpms.dashboard.queuePendingPublications"),
            subtitle: this.$t("gpms.dashboard.queuePendingPublicationsSub"),
            count: aq.pending_publications ?? proj.pending_review ?? 0,
            color: "warning",
            icon: "mdi-publish",
            routeName: "gpms-suggested-projects",
            clickable: this.canAccess("gpms-suggested-projects"),
          },
          {
            key: "admin_rev",
            title: this.$t("gpms.dashboard.queuePendingRevisions"),
            subtitle: this.$t("gpms.dashboard.queuePendingRevisionsSub"),
            count: aq.pending_revisions ?? 0,
            color: "info",
            icon: "mdi-file-compare",
            routeName: "gpms-suggested-projects",
            clickable: this.canAccess("gpms-suggested-projects"),
          },
          {
            key: "admin_inquiries",
            title: this.$t("gpms.dashboard.queuePendingInquiries"),
            subtitle: this.$t("gpms.dashboard.queuePendingInquiriesSub"),
            count: aq.pending_inquiries ?? this.stats.pending_inquiries ?? 0,
            color: "primary",
            icon: "mdi-message-question-outline",
            routeName: "gpms-student-portal",
            clickable: this.canAccess("gpms-student-portal"),
          },
          {
            key: "admin_executed",
            title: this.$t("gpms.dashboard.queueExecutedProjects"),
            subtitle: this.$t("gpms.dashboard.queueExecutedProjectsSub"),
            count: aq.executed_projects ?? exec.total ?? 0,
            color: "success",
            icon: "mdi-archive-check-outline",
            routeName: "gpms-executed-projects",
            clickable: this.canAccess("gpms-executed-projects"),
          }
        );
      } else {
        items.push(
          {
            key: "de_drafts",
            title: this.$t("gpms.dashboard.queueDraftProjects"),
            subtitle: this.$t("gpms.dashboard.queueDraftProjectsSub"),
            count: aq.draft_projects ?? proj.draft ?? 0,
            color: "primary",
            icon: "mdi-file-edit-outline",
            routeName: "gpms-suggested-projects",
            clickable: this.canAccess("gpms-suggested-projects"),
          },
          {
            key: "de_pub",
            title: this.$t("gpms.dashboard.queuePendingPublications"),
            subtitle: this.$t("gpms.dashboard.queuePendingPublicationsSub"),
            count: aq.pending_publications ?? proj.pending_review ?? 0,
            color: "warning",
            icon: "mdi-publish",
            routeName: "gpms-suggested-projects",
            clickable: this.canAccess("gpms-suggested-projects"),
          },
          {
            key: "de_changes",
            title: this.$t("gpms.dashboard.queueChangesRequested"),
            subtitle: this.$t("gpms.dashboard.queueChangesRequestedSub"),
            count: aq.changes_requested_projects ?? proj.changes_requested ?? 0,
            color: "error",
            icon: "mdi-pencil-alert-outline",
            routeName: "gpms-suggested-projects",
            clickable: this.canAccess("gpms-suggested-projects"),
          }
        );
      }

      return items;
    },
    actionQueueColSize() {
      return this.actionQueueItems.length === 3 ? 4 : 3;
    },
    totalActionCount() {
      return this.actionQueueItems.reduce((sum, item) => sum + (Number(item.count) || 0), 0);
    },
    visibleKpiCards() {
      const cards = [
        {
          key: "projects",
          routeName: "gpms-suggested-projects",
          clickable: this.canAccess("gpms-suggested-projects"),
          show: true,
          title: this.$t("gpms.dashboard.suggestedProjectsCard"),
          value: this.stats.projects?.total || 0,
          color: "primary",
          icon: "mdi-lightbulb-on-outline",
          leftIcon: "mdi-check-circle-outline",
          leftColor: "success",
          leftText: this.$t("gpms.dashboard.publishedCount", { count: this.stats.projects?.published || 0 }),
          rightIcon: "mdi-clock-outline",
          rightColor: "warning",
          rightText: this.$t("gpms.dashboard.pendingReviewCount", { count: this.stats.projects?.pending_review || 0 }),
        },
        {
          key: "teams",
          routeName: "gpms-teams",
          clickable: this.canAccess("gpms-teams"),
          show: true,
          title: this.$t("gpms.dashboard.activeTeamsCard"),
          value: this.stats.teams?.total || 0,
          color: "success",
          icon: "mdi-account-group-outline",
          leftIcon: "mdi-account-clock-outline",
          leftColor: "info",
          leftText: this.$t("gpms.dashboard.formingCount", { count: this.stats.teams?.forming || 0 }),
          rightIcon: "mdi-check-decagram-outline",
          rightColor: "success",
          rightText: this.$t("gpms.dashboard.approvedActiveCount", {
            count: (this.stats.teams?.approved || 0) + (this.stats.teams?.in_progress || 0),
          }),
        },
        {
          key: "proposals",
          routeName: "gpms-proposals",
          clickable: this.canAccess("gpms-proposals"),
          show: true,
          title: this.$t("gpms.dashboard.proposalsCard"),
          value: this.stats.proposals?.total || 0,
          color: "info",
          icon: "mdi-file-document-edit-outline",
          leftIcon: "mdi-account-search-outline",
          leftColor: "warning",
          leftText: this.$t("gpms.dashboard.supervisorReviewCount", { count: this.stats.proposals?.pending_supervisor || 0 }),
          rightIcon: "mdi-checkbox-marked-circle-outline",
          rightColor: "success",
          rightText: this.$t("gpms.dashboard.finalApprovedCount", { count: this.stats.proposals?.final_approved || 0 }),
        },
        {
          key: "requests",
          routeName: "gpms-join-requests",
          clickable: this.canAccess("gpms-join-requests"),
          show: this.canAccess("gpms-join-requests") || this.canAccess("gpms-withdrawal-requests"),
          title: this.$t("gpms.dashboard.pendingRequestsCard"),
          value: (this.stats.pending_join_requests || 0) + (this.stats.pending_withdrawal_requests || 0),
          color: "warning",
          icon: "mdi-bell-badge-outline",
          leftIcon: "mdi-account-plus-outline",
          leftColor: "warning",
          leftText: this.$t("gpms.dashboard.pendingJoinCount", { count: this.stats.pending_join_requests || 0 }),
          rightIcon: "mdi-account-minus-outline",
          rightColor: "error",
          rightText: this.$t("gpms.dashboard.pendingWithdrawCount", { count: this.stats.pending_withdrawal_requests || 0 }),
        },
      ];
      return cards.filter((c) => c.show);
    },
    kpiColSize() {
      return this.visibleKpiCards.length === 3 ? 4 : 3;
    },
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
    lifecycleStageCards() {
      const p = this.stats.projects || {};
      const t = this.stats.teams || {};
      const pr = this.stats.proposals || {};
      const ex = this.stats.executed_projects || {};
      return [
        {
          key: "stage1",
          title: this.$t("gpms.dashboard.stage1Title"),
          summary: this.$t("gpms.dashboard.stage1LiveSummary", {
            published: p.published || 0,
            pending: p.pending_review || 0,
          }),
          count: p.total || 0,
          color: "success",
          icon: "mdi-lightbulb-on-outline",
          routeName: "gpms-suggested-projects",
          clickable: this.canAccess("gpms-suggested-projects"),
        },
        {
          key: "stage2",
          title: this.$t("gpms.dashboard.stage2Title"),
          summary: this.$t("gpms.dashboard.stage2LiveSummary", {
            forming: t.forming || 0,
            pending: (t.pending_section || 0) + (t.pending_approval || 0),
          }),
          count: t.total || 0,
          color: "primary",
          icon: "mdi-account-group-outline",
          routeName: "gpms-teams",
          clickable: this.canAccess("gpms-teams"),
        },
        {
          key: "stage3",
          title: this.$t("gpms.dashboard.stage3Title"),
          summary: this.$t("gpms.dashboard.stage3LiveSummary", {
            review: (pr.pending_supervisor || 0) + (pr.pending_head || 0),
            approved: pr.final_approved || 0,
          }),
          count: pr.total || 0,
          color: "warning",
          icon: "mdi-file-document-check-outline",
          routeName: "gpms-proposals",
          clickable: this.canAccess("gpms-proposals"),
        },
        {
          key: "stage4",
          title: this.$t("gpms.dashboard.stage4Title"),
          summary: this.$t("gpms.dashboard.stage4LiveSummary", {
            active: t.in_progress || 0,
            archived: ex.total || 0,
          }),
          count: (t.in_progress || 0) + (ex.total || 0),
          color: "info",
          icon: "mdi-archive-check-outline",
          routeName: this.canAccess("gpms-executed-projects") ? "gpms-executed-projects" : "gpms-yearly-roadmaps",
          clickable: this.canAccess("gpms-executed-projects") || this.canAccess("gpms-yearly-roadmaps"),
        },
      ];
    },
  },
  mounted() {
    this.loadDashboardData();
  },
  methods: {
    canAccess(routeName) {
      const authStore = shared.useAuthStore?.();
      return hasCoreScreenAccess(this.$router, authStore, this.$state, routeName);
    },
    navigateIfAllowed(routeName) {
      if (this.canAccess(routeName)) {
        this.$router.push({ name: routeName });
      }
    },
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
.gpms-dashboard {
  width: 100%;
  max-width: 100%;
  overflow-x: clip;
  box-sizing: border-box;
}

.min-w-0 {
  min-width: 0;
}

.gpms-wrap-text {
  overflow-wrap: anywhere;
}

.gpms-wrap-chip {
  height: auto;
  min-height: 28px;
  padding-block: 4px;
  max-width: 100%;
}

.gpms-wrap-chip :deep(.v-chip__content) {
  white-space: normal;
  overflow-wrap: anywhere;
  line-height: 1.35;
}

.track-row + .track-row {
  padding-top: 12px;
  border-top: 1px solid rgba(var(--v-border-color), 0.08);
}

.stage-nav-card {
  transition: border-color 0.2s ease, background-color 0.2s ease;
}

.stage-nav-card--clickable {
  cursor: pointer;
}

.stage-nav-card--clickable:hover {
  border-color: rgba(var(--v-theme-primary), 0.36);
  background-color: rgba(var(--v-theme-primary), 0.06);
}

.stage-nav-card--clickable:focus-visible {
  outline: 2px solid rgb(var(--v-theme-primary));
  outline-offset: 2px;
}

@media (max-width: 600px) {
  .gpms-dashboard :deep(.v-row) {
    margin-inline: -6px;
  }

  .gpms-dashboard :deep(.v-row > .v-col) {
    padding-inline: 6px;
  }
}
</style>
