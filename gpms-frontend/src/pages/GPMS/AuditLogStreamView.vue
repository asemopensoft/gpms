<template>
  <div class="audit-log-stream pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- رأس الصفحة -->
    <GPMSPageHeader
      :title="$t('gpms.audit.title')"
      :description="$t('gpms.audit.description')"
      icon="mdi-shield-check-outline"
      show-refresh
      :loading="loading"
      @refresh="fetchLogs"
    />

    <!-- بطاقات ملخص سريعة -->
    <v-row class="mb-4" dense>
      <v-col cols="6" md="3">
        <v-card class="rounded-xl border pa-4 bg-surface" elevation="0">
          <div class="d-flex align-center justify-space-between">
            <div>
              <div class="text-caption text-medium-emphasis font-weight-bold">{{ $t('gpms.audit.totalMovements') }}</div>
              <div class="text-h5 font-weight-black text-primary mt-1">{{ logs.length }}</div>
            </div>
            <v-avatar color="primary" variant="tonal" size="42" rounded="lg">
              <v-icon>mdi-history</v-icon>
            </v-avatar>
          </div>
        </v-card>
      </v-col>
      <v-col cols="6" md="3">
        <v-card class="rounded-xl border pa-4 bg-surface" elevation="0">
          <div class="d-flex align-center justify-space-between">
            <div>
              <div class="text-caption text-medium-emphasis font-weight-bold">{{ $t('gpms.audit.publishApprove') }}</div>
              <div class="text-h5 font-weight-black text-success mt-1">{{ countByCategory('PUBLISH') }}</div>
            </div>
            <v-avatar color="success" variant="tonal" size="42" rounded="lg">
              <v-icon>mdi-check-decagram-outline</v-icon>
            </v-avatar>
          </div>
        </v-card>
      </v-col>
      <v-col cols="6" md="3">
        <v-card class="rounded-xl border pa-4 bg-surface" elevation="0">
          <div class="d-flex align-center justify-space-between">
            <div>
              <div class="text-caption text-medium-emphasis font-weight-bold">{{ $t('gpms.audit.updateSettings') }}</div>
              <div class="text-h5 font-weight-black text-warning mt-1">{{ countByCategory('UPDATE') }}</div>
            </div>
            <v-avatar color="warning" variant="tonal" size="42" rounded="lg">
              <v-icon>mdi-pencil-box-outline</v-icon>
            </v-avatar>
          </div>
        </v-card>
      </v-col>
      <v-col cols="6" md="3">
        <v-card class="rounded-xl border pa-4 bg-surface" elevation="0">
          <div class="d-flex align-center justify-space-between">
            <div>
              <div class="text-caption text-medium-emphasis font-weight-bold">{{ $t('gpms.audit.reviewArbitration') }}</div>
              <div class="text-h5 font-weight-black text-info mt-1">{{ countByCategory('REVIEW') }}</div>
            </div>
            <v-avatar color="info" variant="tonal" size="42" rounded="lg">
              <v-icon>mdi-file-eye-outline</v-icon>
            </v-avatar>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- شريط البحث والتصفية -->
    <v-card class="mb-4 pa-4 rounded-xl border bg-surface" elevation="0">
      <v-row align="center" dense>
        <v-col cols="12" md="5">
          <v-text-field
            v-model="searchQuery"
            prepend-inner-icon="mdi-magnify"
            :label="$t('gpms.audit.searchLabel')"
            variant="outlined"
            density="compact"
            rounded="lg"
            hide-details
            clearable
          ></v-text-field>
        </v-col>
        <v-col cols="12" md="7" class="d-flex flex-wrap align-center ga-2">
          <span class="text-caption font-weight-bold text-medium-emphasis me-1">{{ $t('gpms.audit.categoryFilterLabel') }}</span>
          <v-chip-group v-model="selectedAction" mandatory color="primary">
            <v-chip value="all" variant="tonal" size="small" class="font-weight-bold">{{ $t('gpms.common.all') }}</v-chip>
            <v-chip value="CREATE" variant="tonal" size="small" color="primary" class="font-weight-bold">{{ $t('gpms.audit.catCreate') }}</v-chip>
            <v-chip value="UPDATE" variant="tonal" size="small" color="warning" class="font-weight-bold">{{ $t('gpms.audit.catUpdate') }}</v-chip>
            <v-chip value="PUBLISH" variant="tonal" size="small" color="success" class="font-weight-bold">{{ $t('gpms.audit.catPublish') }}</v-chip>
            <v-chip value="REVIEW" variant="tonal" size="small" color="info" class="font-weight-bold">{{ $t('gpms.audit.catReview') }}</v-chip>
            <v-chip value="DELETE" variant="tonal" size="small" color="error" class="font-weight-bold">{{ $t('gpms.audit.catDelete') }}</v-chip>
          </v-chip-group>
        </v-col>
      </v-row>
    </v-card>

    <!-- حالة الخطأ -->
    <GPMSErrorState v-if="loadError" :title="$t('gpms.audit.errorTitle')" :loading="loading" @retry="fetchLogs" />

    <!-- حالة التحميل -->
    <v-card v-else-if="loading && logs.length === 0" class="pa-4 rounded-xl border bg-surface">
      <v-skeleton-loader type="table-row@5"></v-skeleton-loader>
    </v-card>

    <!-- حالة الفراغ -->
    <v-card v-else-if="filteredLogs.length === 0" class="pa-12 text-center rounded-xl border bg-surface">
      <v-avatar color="surface-variant" size="76" class="mb-4">
        <v-icon size="38" color="secondary">mdi-clipboard-text-search-outline</v-icon>
      </v-avatar>
      <h3 class="text-h6 font-weight-bold mb-2">{{ $t('gpms.audit.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.audit.emptySubtitle') }}</p>
    </v-card>

    <!-- جدول سجل التدقيق -->
    <v-card v-else class="rounded-xl border bg-surface overflow-hidden" elevation="1">
      <v-table hover density="comfortable">
        <thead>
          <tr class="bg-surface-variant">
            <th class="text-start font-weight-black">{{ $t('gpms.audit.colAction') }}</th>
            <th class="text-start font-weight-black">{{ $t('gpms.audit.colEntity') }}</th>
            <th class="text-start font-weight-black">{{ $t('gpms.audit.colActor') }}</th>
            <th class="text-start font-weight-black">{{ $t('gpms.audit.colReason') }}</th>
            <th class="text-start font-weight-black">{{ $t('gpms.audit.colDateTime') }}</th>
            <th class="text-center font-weight-black">{{ $t('gpms.audit.colDiff') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="log in filteredLogs" :key="log.id">
            <td class="py-3">
              <v-chip
                size="small"
                :color="getActionMeta(log.action).color"
                variant="tonal"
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
                <v-avatar size="28" color="primary" variant="tonal">
                  <v-icon size="16">mdi-account-outline</v-icon>
                </v-avatar>
                <span class="text-body-2 font-weight-medium">{{ log.actor_name || $t('gpms.common.system') }}</span>
              </div>
            </td>

            <td class="py-3" style="max-width: 340px;">
              <div class="text-body-2">{{ cleanLocalizedReason(log.reason) }}</div>
            </td>

            <td class="py-3 text-no-wrap">
              <div class="text-body-2 font-weight-medium">{{ formatDatePart(log.created_at) }}</div>
              <div class="text-caption text-medium-emphasis">{{ formatTimePart(log.created_at) }}</div>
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

    <!-- نافذة عرض تفاصيل التغييرات -->
    <v-dialog v-model="diffDialog" max-width="760">
      <v-card v-if="selectedLog" class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-icon class="me-2">mdi-compare-horizontal</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ $t('gpms.audit.diffDialogTitle', { id: selectedLog.id, action: getActionMeta(selectedLog.action).label }) }}
          </v-toolbar-title>
          <v-spacer></v-spacer>
          <v-btn icon="mdi-close" :aria-label="$t('gpms.common.close')" variant="text" @click="diffDialog = false"></v-btn>
        </v-toolbar>

        <v-card-text class="pa-5">
          <v-row dense class="mb-4 pa-3 rounded-lg bg-surface-variant border">
            <v-col cols="12" sm="6">
              <div class="text-caption text-medium-emphasis">{{ $t('gpms.audit.diffEntityLabel') }}</div>
              <div class="font-weight-bold text-body-2">
                {{ getEntityLabel(selectedLog.entity_type) }} — {{ formatEntityTarget(selectedLog.entity_type, selectedLog.entity_id) }}
              </div>
            </v-col>
            <v-col cols="12" sm="6">
              <div class="text-caption text-medium-emphasis">{{ $t('gpms.audit.diffActorTimeLabel') }}</div>
              <div class="font-weight-bold text-body-2">
                {{ selectedLog.actor_name || $t('gpms.common.system') }} • {{ selectedLog.created_at }}
              </div>
            </v-col>
            <v-col cols="12" class="mt-2">
              <div class="text-caption text-medium-emphasis">{{ $t('gpms.audit.diffReasonLabel') }}</div>
              <div class="text-body-2">{{ cleanLocalizedReason(selectedLog.reason) }}</div>
            </v-col>
          </v-row>

          <div class="text-subtitle-2 font-weight-black mb-2">{{ $t('gpms.audit.diffTableTitle') }}</div>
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
        </v-card-text>

        <v-divider></v-divider>
        <v-card-actions class="pa-4 bg-surface d-flex justify-end">
          <v-btn color="primary" variant="tonal" rounded="lg" class="px-6 font-weight-bold" @click="diffDialog = false">
            {{ $t('gpms.common.close') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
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

export default {
  name: "AuditLogStreamView",
  components: { GPMSErrorState, GPMSPageHeader },
  data() {
    return {
      loading: false,
      loadError: false,
      logs: [],
      searchQuery: "",
      selectedAction: "all",
      diffDialog: false,
      selectedLog: null,
    };
  },
  computed: {
    filteredLogs() {
      return this.logs.filter((l) => {
        if (this.selectedAction !== "all" && !this.matchesCategory(l.action, this.selectedAction)) {
          return false;
        }
        if (this.searchQuery) {
          const q = this.searchQuery.toLowerCase();
          const searchable = [
            this.getActionMeta(l.action).label,
            this.getEntityLabel(l.entity_type),
            this.formatEntityTarget(l.entity_type, l.entity_id),
            l.actor_name || "",
            this.cleanLocalizedReason(l.reason),
          ]
            .join(" ")
            .toLowerCase();
          if (!searchable.includes(q)) return false;
        }
        return true;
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
  methods: {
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
      this.loading = true;
      this.loadError = false;
      try {
        const res = await shared.api.get("gpms/audit-log/", { params: { page_size: 100 } });
        const items = res?.data?.data || res?.data?.results || res?.data || [];
        this.logs = Array.isArray(items) ? items : [];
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
    countByCategory(category) {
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
      if (!dt) return "—";
      return String(dt).split(" ")[0].split("T")[0];
    },
    formatTimePart(dt) {
      if (!dt) return "";
      const parts = String(dt).replace("T", " ").split(" ");
      return parts[1] ? parts[1].slice(0, 8) : "";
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
