<template>
  <div class="audit-log-stream gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.audit.title')"
      :description="$t('gpms.audit.description')"
      icon="mdi-shield-check-outline"
      show-refresh
      :loading="loading"
      @refresh="fetchLogs"
    />

    <!-- Summary KPI Cards -->
    <v-row class="mb-4" dense>
      <v-col cols="6" md="3">
        <v-card class="gpms-card pa-4 h-100" elevation="0">
          <div class="d-flex align-center justify-space-between ga-2">
            <div class="min-w-0">
              <div class="text-caption text-medium-emphasis font-weight-bold mb-1">{{ $t('gpms.audit.totalMovements') }}</div>
              <h2 class="gpms-kpi-value text-primary">{{ totalCount }}</h2>
              <div class="text-caption text-medium-emphasis mt-1">
                {{ $t('gpms.audit.allRecordsScope') }}
              </div>
            </div>
            <v-avatar color="primary" variant="tonal" size="42" rounded="lg" class="flex-shrink-0">
              <v-icon size="20">mdi-history</v-icon>
            </v-avatar>
          </div>
        </v-card>
      </v-col>
      <v-col cols="6" md="3">
        <v-card class="gpms-card pa-4 h-100" elevation="0">
          <div class="d-flex align-center justify-space-between ga-2">
            <div class="min-w-0">
              <div class="text-caption text-medium-emphasis font-weight-bold mb-1">{{ $t('gpms.audit.publishApprove') }}</div>
              <h2 class="gpms-kpi-value text-success">{{ getCategoryCount('PUBLISH') }}</h2>
              <div class="text-caption text-medium-emphasis mt-1">
                {{ categoryScopeCaption }}
              </div>
            </div>
            <v-avatar color="success" variant="tonal" size="42" rounded="lg" class="flex-shrink-0">
              <v-icon size="20">mdi-check-decagram-outline</v-icon>
            </v-avatar>
          </div>
        </v-card>
      </v-col>
      <v-col cols="6" md="3">
        <v-card class="gpms-card pa-4 h-100" elevation="0">
          <div class="d-flex align-center justify-space-between ga-2">
            <div class="min-w-0">
              <div class="text-caption text-medium-emphasis font-weight-bold mb-1">{{ $t('gpms.audit.updateSettings') }}</div>
              <h2 class="gpms-kpi-value text-warning">{{ getCategoryCount('UPDATE') }}</h2>
              <div class="text-caption text-medium-emphasis mt-1">
                {{ categoryScopeCaption }}
              </div>
            </div>
            <v-avatar color="warning" variant="tonal" size="42" rounded="lg" class="flex-shrink-0">
              <v-icon size="20">mdi-pencil-box-outline</v-icon>
            </v-avatar>
          </div>
        </v-card>
      </v-col>
      <v-col cols="6" md="3">
        <v-card class="gpms-card pa-4 h-100" elevation="0">
          <div class="d-flex align-center justify-space-between ga-2">
            <div class="min-w-0">
              <div class="text-caption text-medium-emphasis font-weight-bold mb-1">{{ $t('gpms.audit.reviewArbitration') }}</div>
              <h2 class="gpms-kpi-value text-info">{{ getCategoryCount('REVIEW') }}</h2>
              <div class="text-caption text-medium-emphasis mt-1">
                {{ categoryScopeCaption }}
              </div>
            </div>
            <v-avatar color="info" variant="tonal" size="42" rounded="lg" class="flex-shrink-0">
              <v-icon size="20">mdi-file-eye-outline</v-icon>
            </v-avatar>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- Search, Entity, Date Range & Category Filter Bar -->
    <div class="audit-filters mb-4">
      <v-row align="center" dense class="mb-2">
        <v-col cols="12" md="4">
          <v-text-field
            v-model="searchQuery"
            prepend-inner-icon="mdi-magnify"
            :label="$t('gpms.audit.searchLabel')"
            variant="outlined"
            density="compact"
            rounded="lg"
            hide-details
            clearable
            @keyup.enter="triggerImmediateSearch"
            @click:clear="triggerImmediateSearch"
          ></v-text-field>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-select
            v-model="selectedEntityType"
            :items="entityTypeOptions"
            item-title="title"
            item-value="value"
            :label="$t('gpms.audit.entityFilterLabel')"
            :placeholder="$t('gpms.audit.allEntitiesOption')"
            prepend-inner-icon="mdi-database-outline"
            variant="outlined"
            density="compact"
            rounded="lg"
            hide-details
            clearable
          ></v-select>
        </v-col>
        <v-col cols="6" sm="3" md="2">
          <v-text-field
            v-model="dateFrom"
            type="date"
            :label="$t('gpms.audit.dateFromLabel')"
            variant="outlined"
            density="compact"
            rounded="lg"
            hide-details
            clearable
          ></v-text-field>
        </v-col>
        <v-col cols="6" sm="3" md="2">
          <v-text-field
            v-model="dateTo"
            type="date"
            :label="$t('gpms.audit.dateToLabel')"
            variant="outlined"
            density="compact"
            rounded="lg"
            hide-details
            clearable
          ></v-text-field>
        </v-col>
        <v-col v-if="hasActiveFilters" cols="12" md="1" class="d-flex justify-end">
          <v-btn
            size="small"
            variant="tonal"
            color="secondary"
            rounded="lg"
            prepend-icon="mdi-filter-off-outline"
            class="font-weight-bold"
            @click="resetFilters"
          >
            {{ $t('gpms.audit.resetFiltersBtn') }}
          </v-btn>
        </v-col>
      </v-row>

      <v-alert
        v-if="hasInvalidDateRange"
        type="warning"
        variant="tonal"
        density="compact"
        rounded="lg"
        class="mb-2"
      >
        {{ $t('gpms.audit.dateRangeWarning') }}
      </v-alert>

      <div class="d-flex flex-wrap align-center ga-2">
        <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.audit.categoryFilterLabel') }}</span>
        <v-chip-group v-model="selectedAction" mandatory column color="primary" class="audit-chip-group">
          <v-chip value="all" variant="tonal" size="small" label class="font-weight-bold">{{ $t('gpms.common.all') }}</v-chip>
          <v-chip value="CREATE" variant="tonal" size="small" label color="primary" class="font-weight-bold">{{ $t('gpms.audit.catCreate') }}</v-chip>
          <v-chip value="UPDATE" variant="tonal" size="small" label color="warning" class="font-weight-bold">{{ $t('gpms.audit.catUpdate') }}</v-chip>
          <v-chip value="PUBLISH" variant="tonal" size="small" label color="success" class="font-weight-bold">{{ $t('gpms.audit.catPublish') }}</v-chip>
          <v-chip value="REVIEW" variant="tonal" size="small" label color="info" class="font-weight-bold">{{ $t('gpms.audit.catReview') }}</v-chip>
          <v-chip value="DELETE" variant="tonal" size="small" label color="error" class="font-weight-bold">{{ $t('gpms.audit.catDelete') }}</v-chip>
        </v-chip-group>
      </div>
    </div>

    <!-- Error / Loading / Empty -->
    <GPMSErrorState v-if="loadError" :title="$t('gpms.audit.errorTitle')" :loading="loading" @retry="fetchLogs" />

    <v-card v-else-if="loading && logs.length === 0" class="gpms-card pa-4" elevation="0">
      <v-skeleton-loader type="table-row@5"></v-skeleton-loader>
    </v-card>

    <v-card v-else-if="logs.length === 0" class="gpms-card pa-10 text-center" elevation="0">
      <v-avatar color="surface-variant" size="68" class="mb-3">
        <v-icon size="34" color="secondary">mdi-clipboard-text-search-outline</v-icon>
      </v-avatar>
      <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.audit.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.audit.emptySubtitle') }}</p>
    </v-card>

    <!-- Audit Records: Desktop Table + Responsive Mobile Cards -->
    <div v-else>
      <!-- Desktop / Tablet Landscape Table -->
      <v-card class="gpms-card overflow-hidden d-none d-md-block" elevation="0">
        <v-table hover density="comfortable">
          <thead>
            <tr class="bg-surface-variant">
              <th class="text-start font-weight-bold">{{ $t('gpms.audit.colAction') }}</th>
              <th class="text-start font-weight-bold">{{ $t('gpms.audit.colEntity') }}</th>
              <th class="text-start font-weight-bold">{{ $t('gpms.audit.colActor') }}</th>
              <th class="text-start font-weight-bold">{{ $t('gpms.audit.colReason') }}</th>
              <th class="text-start font-weight-bold">{{ $t('gpms.audit.colDateTime') }}</th>
              <th class="text-center font-weight-bold">{{ $t('gpms.audit.colDiff') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="log in logs" :key="log.id">
              <td class="py-3">
                <v-chip
                  size="small"
                  :color="getActionMeta(log.action).color"
                  variant="tonal"
                  label
                  :prepend-icon="getActionMeta(log.action).icon"
                  class="font-weight-bold"
                >
                  {{ getActionMeta(log.action).label }}
                </v-chip>
              </td>

              <td class="py-3">
                <div class="font-weight-bold text-body-2">{{ getEntityLabel(log.entity_type) }}</div>
                <div class="text-caption text-medium-emphasis">
                  {{ formatEntityTarget(log.entity_type, log.entity_id) }}
                </div>
              </td>

              <td class="py-3">
                <div class="d-flex align-center ga-2">
                  <v-avatar size="26" color="primary" variant="tonal">
                    <v-icon size="15">mdi-account-outline</v-icon>
                  </v-avatar>
                  <span class="text-body-2 font-weight-medium">{{ log.actor_name || $t('gpms.common.system') }}</span>
                </div>
              </td>

              <td class="py-3 audit-reason-cell">
                <div class="text-body-2">{{ cleanLocalizedReason(log.reason) }}</div>
              </td>

              <td class="py-3 text-no-wrap">
                <div class="text-body-2 font-weight-medium">
                  <span class="gpms-date">{{ formatDatePart(log.created_at) }}</span>
                </div>
                <div class="text-caption text-medium-emphasis">
                  <span class="gpms-date">{{ formatTimePart(log.created_at) }}</span>
                </div>
              </td>

              <td class="py-3 text-center">
                <v-btn
                  v-if="hasDiffData(log)"
                  size="small"
                  color="primary"
                  variant="tonal"
                  rounded="lg"
                  prepend-icon="mdi-compare-horizontal"
                  class="font-weight-bold"
                  @click="openDiffDialog(log)"
                >
                  {{ $t('gpms.audit.viewChangesBtn') }}
                </v-btn>
                <span v-else class="text-caption text-medium-emphasis">—</span>
              </td>
            </tr>
          </tbody>
        </v-table>
      </v-card>

      <!-- Mobile Card List (< 960px) -->
      <div class="d-flex flex-column ga-3 d-md-none">
        <v-card v-for="log in logs" :key="`m-${log.id}`" class="gpms-card pa-4" elevation="0">
          <div class="gpms-card-header mb-2">
            <v-chip
              size="small"
              :color="getActionMeta(log.action).color"
              variant="tonal"
              label
              :prepend-icon="getActionMeta(log.action).icon"
              class="font-weight-bold"
            >
              {{ getActionMeta(log.action).label }}
            </v-chip>
            <span class="text-caption text-medium-emphasis gpms-date">
              {{ formatDateTime(log.created_at) }}
            </span>
          </div>

          <div class="font-weight-bold text-body-2 text-on-surface mb-1">
            {{ getEntityLabel(log.entity_type) }}
            <span class="text-caption text-medium-emphasis font-weight-regular ms-1">
              ({{ formatEntityTarget(log.entity_type, log.entity_id) }})
            </span>
          </div>

          <p class="text-body-2 text-medium-emphasis mb-3">
            {{ cleanLocalizedReason(log.reason) }}
          </p>

          <div class="d-flex flex-wrap align-center justify-space-between ga-2 pt-2 border-t">
            <div class="d-flex align-center ga-2 text-caption text-medium-emphasis">
              <v-icon size="15" color="primary">mdi-account-outline</v-icon>
              <strong class="text-on-surface">{{ log.actor_name || $t('gpms.common.system') }}</strong>
            </div>

            <v-btn
              v-if="hasDiffData(log)"
              size="small"
              color="primary"
              variant="tonal"
              rounded="lg"
              prepend-icon="mdi-compare-horizontal"
              class="font-weight-bold"
              @click="openDiffDialog(log)"
            >
              {{ $t('gpms.audit.viewChangesBtn') }}
            </v-btn>
          </div>
        </v-card>
      </div>

      <!-- Server Pagination -->
      <div v-if="totalPages > 1" class="mt-4 d-flex align-center justify-space-between flex-wrap ga-2">
        <span class="text-caption text-medium-emphasis">
          {{ page }} / {{ totalPages }} ({{ totalCount }})
        </span>
        <v-pagination
          v-model="page"
          :length="totalPages"
          :total-visible="5"
          density="compact"
          color="primary"
          @update:model-value="fetchLogs"
        ></v-pagination>
      </div>
    </div>

    <!-- Diff Details Dialog (OpenSoft Core CustomDialog) -->
    <custom-dialog
      v-model="diffDialog"
      :title="selectedLog ? $t('gpms.audit.diffDialogTitle', { id: selectedLog.id, action: getActionMeta(selectedLog.action).label }) : ''"
      width="760"
      height="auto"
    >
      <template v-if="selectedLog">
        <v-row dense class="mb-4 gpms-inner-panel">
          <v-col cols="12" sm="6">
            <div class="text-caption text-medium-emphasis">{{ $t('gpms.audit.diffEntityLabel') }}</div>
            <div class="font-weight-bold text-body-2">
              {{ getEntityLabel(selectedLog.entity_type) }} — {{ formatEntityTarget(selectedLog.entity_type, selectedLog.entity_id) }}
            </div>
          </v-col>
          <v-col cols="12" sm="6">
            <div class="text-caption text-medium-emphasis">{{ $t('gpms.audit.diffActorTimeLabel') }}</div>
            <div class="font-weight-bold text-body-2">
              {{ selectedLog.actor_name || $t('gpms.common.system') }} ·
              <span class="gpms-date">{{ formatDateTime(selectedLog.created_at) }}</span>
            </div>
          </v-col>
          <v-col cols="12" class="mt-2">
            <div class="text-caption text-medium-emphasis">{{ $t('gpms.audit.diffReasonLabel') }}</div>
            <div class="text-body-2">{{ cleanLocalizedReason(selectedLog.reason) }}</div>
          </v-col>
        </v-row>

        <div class="text-subtitle-2 font-weight-bold mb-2">{{ $t('gpms.audit.diffTableTitle') }}</div>
        <v-table density="comfortable" class="border rounded-lg overflow-hidden">
          <thead>
            <tr class="bg-surface-variant">
              <th class="text-start font-weight-bold">{{ $t('gpms.audit.diffColField') }}</th>
              <th class="text-start font-weight-bold text-error">{{ $t('gpms.audit.diffColBefore') }}</th>
              <th class="text-start font-weight-bold text-success">{{ $t('gpms.audit.diffColAfter') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in selectedDiffRows" :key="row.field">
              <td class="font-weight-bold text-body-2">{{ row.label }}</td>
              <td class="text-body-2 text-error">{{ row.before }}</td>
              <td class="text-body-2 text-success font-weight-bold">{{ row.after }}</td>
            </tr>
          </tbody>
        </v-table>
      </template>

      <template #actions>
        <v-btn color="primary" variant="tonal" rounded="lg" class="px-6 font-weight-bold" @click="diffDialog = false">
          {{ $t('gpms.common.close') }}
        </v-btn>
      </template>
    </custom-dialog>
  </div>
</template>

<script>
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import { formatStandardDate, formatStandardDateTime, formatStandardTime } from "@/utils/gpmsI18n";
import shared from "external-components";

const SETTING_KEYS = [
  "CURRENT_ACADEMIC_YEAR",
  "CURRENT_ACADEMIC_YEAR_ID",
  "PROPOSAL_SUBMISSION_OPEN",
  "MAX_TEAM_CAPACITY_DEFAULT",
  "MAX_TEAM_MEMBERS_LIMIT",
  "MIN_TEAM_MEMBERS_LIMIT",
  "ALLOW_CROSS_SPECIALIZATION",
  "REQUIRE_SUPERVISOR_APPROVAL",
  "EVALUATION_PASSING_SCORE",
  "PROPOSAL_MAX_FILE_SIZE_MB",
  "WITHDRAWAL_WINDOW_DAYS",
  "WITHDRAWAL_LOCK_PHASE_ORDER",
];

const AUDIT_ENTITY_TYPES = [
  "SystemSetting",
  "SuggestedProject",
  "ExecutedProject",
  "ProjectTeam",
  "TeamMember",
  "TeamJoinRequest",
  "TeamWithdrawalRequest",
  "StudentSuggestion",
  "StudentProposal",
  "ProposalVersion",
  "ProposalReview",
  "CriteriaSet",
  "SelectionCriterion",
  "YearlyRoadmap",
  "TeamProgressUpdate",
  "FAQ",
  "ContactInquiry",
];

export default {
  name: "AuditLogStreamView",
  components: { GPMSErrorState, GPMSPageHeader },
  data() {
    return {
      loading: false,
      loadError: false,
      logs: [],
      page: 1,
      pageSize: 25,
      totalCount: 0,
      serverCategoryCounts: null,
      searchQuery: "",
      selectedAction: "all",
      selectedEntityType: null,
      dateFrom: "",
      dateTo: "",
      searchDebounceTimer: null,
      diffDialog: false,
      selectedLog: null,
    };
  },
  watch: {
    selectedAction() {
      this.page = 1;
      this.fetchLogs();
    },
    selectedEntityType() {
      this.page = 1;
      this.fetchLogs();
    },
    dateFrom() {
      if (this.hasInvalidDateRange) return;
      this.page = 1;
      this.fetchLogs();
    },
    dateTo() {
      if (this.hasInvalidDateRange) return;
      this.page = 1;
      this.fetchLogs();
    },
    searchQuery() {
      if (this.searchDebounceTimer) {
        clearTimeout(this.searchDebounceTimer);
      }
      this.searchDebounceTimer = setTimeout(() => {
        this.page = 1;
        this.fetchLogs();
      }, 350);
    },
  },
  computed: {
    totalPages() {
      return Math.max(1, Math.ceil((this.totalCount || this.logs.length) / this.pageSize));
    },
    entityTypeOptions() {
      return AUDIT_ENTITY_TYPES.map((code) => ({
        value: code,
        title: this.getEntityLabel(code),
      }));
    },
    hasInvalidDateRange() {
      return Boolean(this.dateFrom && this.dateTo && this.dateFrom > this.dateTo);
    },
    hasActiveFilters() {
      return Boolean(
        (this.searchQuery && this.searchQuery.trim()) ||
          this.selectedAction !== "all" ||
          this.selectedEntityType ||
          this.dateFrom ||
          this.dateTo
      );
    },
    categoryScopeCaption() {
      if (this.serverCategoryCounts) {
        return this.$t("gpms.audit.allRecordsScope");
      }
      return this.$t("gpms.audit.currentPageScope", {
        shown: this.logs.length,
        total: this.totalCount || this.logs.length,
      });
    },
    selectedDiffRows() {
      if (!this.selectedLog) return [];
      const oldObj = this.toPlainObject(this.selectedLog.old_values);
      const newObj = this.toPlainObject(this.selectedLog.new_values);
      const keys = Array.from(new Set([...Object.keys(oldObj), ...Object.keys(newObj)]));
      if (!keys.length) {
        return [{ field: "info", label: this.$t("gpms.audit.dataField"), before: "—", after: this.$t("gpms.audit.noDiffFields") }];
      }
      return keys.map((k) => ({
        field: k,
        label: this.getFieldLabel(k),
        before: this.formatHumanValue(oldObj[k]),
        after: this.formatHumanValue(newObj[k]),
      }));
    },
  },
  mounted() {
    this.fetchLogs();
  },
  beforeUnmount() {
    if (this.searchDebounceTimer) {
      clearTimeout(this.searchDebounceTimer);
      this.searchDebounceTimer = null;
    }
  },
  methods: {
    triggerImmediateSearch() {
      if (this.searchDebounceTimer) {
        clearTimeout(this.searchDebounceTimer);
        this.searchDebounceTimer = null;
      }
      this.page = 1;
      this.fetchLogs();
    },
    resetFilters() {
      if (this.searchDebounceTimer) {
        clearTimeout(this.searchDebounceTimer);
        this.searchDebounceTimer = null;
      }
      this.searchQuery = "";
      this.selectedAction = "all";
      this.selectedEntityType = null;
      this.dateFrom = "";
      this.dateTo = "";
      this.page = 1;
      this.fetchLogs();
    },
    getSettingLabel(key) {
      if (!SETTING_KEYS.includes(key)) return null;
      return this.$t(`gpms.settings.items.${key}.label`);
    },
    getFieldLabel(k) {
      const fk = `gpms.audit.fields.${k}`;
      const translated = this.$t(fk);
      if (translated && translated !== fk) return translated;
      return this.getSettingLabel(k) || k;
    },
    async fetchLogs() {
      if (this.hasInvalidDateRange) return;
      this.loading = true;
      this.loadError = false;
      try {
        const params = {
          page: this.page,
          page_size: this.pageSize,
        };
        if (this.selectedAction && this.selectedAction !== "all") {
          params.action_category = this.selectedAction;
        }
        if (this.selectedEntityType) {
          params.entity_type = this.selectedEntityType;
        }
        if (this.searchQuery && this.searchQuery.trim()) {
          params.search = this.searchQuery.trim();
        }
        if (this.dateFrom) {
          params.date_from = this.dateFrom;
        }
        if (this.dateTo) {
          params.date_to = this.dateTo;
        }
        const res = await shared.api.get("gpms/audit-log/", { params });
        const payload = res?.data || {};
        const items = payload.results || payload.data || payload || [];
        this.logs = Array.isArray(items) ? items : [];
        this.totalCount = Number(
          payload.pagination?.total_items ?? payload.count ?? this.logs.length
        );
        const aggregates = payload.category_counts || payload.aggregates || payload.summary || null;
        this.serverCategoryCounts =
          aggregates && typeof aggregates === "object" ? aggregates : null;
      } catch (err) {
        console.error("Error fetching audit logs", err);
        this.loadError = true;
      } finally {
        this.loading = false;
      }
    },
    matchesCategory(action, category) {
      const a = (action || "").toUpperCase();
      if (category === "CREATE") return a.includes("CREATE") || a.includes("SUBMIT") || a.includes("JOIN");
      if (category === "UPDATE") return a.includes("UPDATE") || a.includes("ASSIGN") || a.includes("EDIT");
      if (category === "PUBLISH") return a.includes("PUBLISH") || a.includes("APPROVE") || a.includes("COMPLETE");
      if (category === "REVIEW") return a.includes("REVIEW") || a.includes("DECISION");
      if (category === "DELETE") return a.includes("DELETE") || a.includes("REJECT") || a.includes("WITHDRAW") || a.includes("UNPUBLISH");
      return true;
    },
    getCategoryCount(category) {
      if (this.serverCategoryCounts && this.serverCategoryCounts[category] !== undefined) {
        return Number(this.serverCategoryCounts[category]) || 0;
      }
      return this.logs.filter((l) => this.matchesCategory(l.action, category)).length;
    },
    getActionMeta(act) {
      const a = (act || "").toUpperCase();
      if (a.includes("UPDATE_SETTING")) return { label: this.$t("gpms.audit.actions.UPDATE_SETTING"), color: "warning", icon: "mdi-tune-variant" };
      if (a.includes("PUBLISH_PROJECT")) return { label: this.$t("gpms.audit.actions.PUBLISH_PROJECT"), color: "success", icon: "mdi-earth" };
      if (a.includes("UNPUBLISH")) return { label: this.$t("gpms.audit.actions.UNPUBLISH"), color: "error", icon: "mdi-earth-off" };
      if (a.includes("REVIEW_PROPOSAL")) return { label: this.$t("gpms.audit.actions.REVIEW_PROPOSAL"), color: "info", icon: "mdi-file-eye-outline" };
      if (a.includes("APPROVE")) return { label: this.$t("gpms.audit.actions.APPROVE"), color: "success", icon: "mdi-check-decagram-outline" };
      if (a.includes("REJECT")) return { label: this.$t("gpms.audit.actions.REJECT"), color: "error", icon: "mdi-close-circle-outline" };
      if (a.includes("CREATE")) return { label: this.$t("gpms.audit.actions.CREATE"), color: "primary", icon: "mdi-plus-circle-outline" };
      if (a.includes("SUBMIT")) return { label: this.$t("gpms.audit.actions.SUBMIT"), color: "info", icon: "mdi-send-check-outline" };
      if (a.includes("UPDATE") || a.includes("EDIT")) return { label: this.$t("gpms.audit.actions.UPDATE"), color: "warning", icon: "mdi-pencil-outline" };
      if (a.includes("DELETE")) return { label: this.$t("gpms.audit.actions.DELETE"), color: "error", icon: "mdi-delete-outline" };
      if (a.includes("WITHDRAW")) return { label: this.$t("gpms.audit.actions.WITHDRAW"), color: "warning", icon: "mdi-account-minus-outline" };
      if (a.includes("COMPLETE")) return { label: this.$t("gpms.audit.actions.COMPLETE"), color: "success", icon: "mdi-flag-checkered" };
      return { label: this.$t("gpms.audit.actions.DEFAULT"), color: "secondary", icon: "mdi-information-outline" };
    },
    getEntityLabel(entityType) {
      const k = `gpms.audit.entities.${entityType}`;
      const translated = this.$t(k);
      if (translated && translated !== k) return translated;
      return this.$t("gpms.audit.entities.DEFAULT");
    },
    formatEntityTarget(entityType, entityId) {
      if (!entityId) return this.$t("gpms.audit.generalRecord");
      const settingLabel = entityType === "SystemSetting" ? this.getSettingLabel(entityId) : null;
      if (settingLabel) return settingLabel;
      return this.$t("gpms.audit.recordNumber", { id: entityId });
    },
    cleanLocalizedReason(reason) {
      if (!reason) return this.$t("gpms.audit.defaultReason");
      let text = String(reason);
      for (const key of SETTING_KEYS) {
        if (text.includes(key)) {
          text = text.replaceAll(key, `«${this.$t(`gpms.settings.items.${key}.label`)}»`);
        }
      }
      return text;
    },
    formatDatePart(dt) {
      return formatStandardDate(dt);
    },
    formatTimePart(dt) {
      return formatStandardTime(dt);
    },
    formatDateTime(dt) {
      return formatStandardDateTime(dt);
    },
    hasDiffData(log) {
      const o = this.toPlainObject(log?.old_values);
      const n = this.toPlainObject(log?.new_values);
      return Object.keys(o).length > 0 || Object.keys(n).length > 0;
    },
    toPlainObject(val) {
      if (!val) return {};
      if (typeof val === "object" && !Array.isArray(val)) return val;
      if (typeof val === "string") {
        try {
          const parsed = JSON.parse(val);
          return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed : { value: val };
        } catch {
          return { value: val };
        }
      }
      return { value: val };
    },
    formatHumanValue(val) {
      if (val === null || val === undefined || val === "") return "—";
      if (typeof val === "boolean") return val ? this.$t("gpms.audit.boolTrue") : this.$t("gpms.audit.boolFalse");
      if (typeof val === "object") {
        if ("year" in val) {
          const sem =
            val.semester === 1
              ? this.$t("gpms.settings.semester1")
              : val.semester === 2
              ? this.$t("gpms.settings.semester2")
              : this.$t("gpms.audit.semesterN", { n: val.semester });
          const st = val.is_active !== false ? this.$t("gpms.settings.active") : this.$t("gpms.settings.stopped");
          return `${val.year} — ${sem} (${st})`;
        }
        return Object.entries(val)
          .map(([k, v]) => `${this.getFieldLabel(k)}: ${this.formatHumanValue(v)}`)
          .join(" | ");
      }
      return String(val);
    },
    openDiffDialog(log) {
      this.selectedLog = log;
      this.diffDialog = true;
    },
  },
};
</script>

<style scoped>
.min-w-0 {
  min-width: 0;
}

.audit-reason-cell {
  max-width: 340px;
}

.audit-chip-group :deep(.v-slide-group__content) {
  flex-wrap: wrap;
  gap: 6px;
}
</style>
