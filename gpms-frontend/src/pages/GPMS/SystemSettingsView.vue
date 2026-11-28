<template>
  <div class="gpms-system-settings gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.settings.title')"
      :description="$t('gpms.settings.description')"
      icon="mdi-tune-variant"
      show-refresh
      :loading="loading"
      @refresh="retryLoad"
    >
      <template #actions>
        <v-btn
          v-if="canEditSettings"
          :color="!loadError && hasLoadedSettings && dirtyCount > 0 ? 'primary' : 'secondary'"
          :variant="!loadError && hasLoadedSettings && dirtyCount > 0 ? 'flat' : 'tonal'"
          rounded="lg"
          size="small"
          class="font-weight-bold px-4 settings-save-btn"
          prepend-icon="mdi-content-save-check-outline"
          :disabled="loadError || !hasLoadedSettings || dirtyCount === 0"
          :loading="savingAll"
          @click="saveAllChanges"
        >
          {{ $t('gpms.settings.saveAllBtn') }}
          <v-chip
            v-if="!loadError && hasLoadedSettings && dirtyCount > 0"
            size="x-small"
            color="white"
            variant="flat"
            class="ms-2 text-primary font-weight-black"
          >
            {{ dirtyCount }}
          </v-chip>
        </v-btn>
      </template>

      <!-- Scope selector integrated directly into open header -->
      <v-row align="center" dense>
        <v-col cols="12" md="5">
          <v-select
            v-model="selectedBranchId"
            :items="branchScopeOptions"
            item-title="title"
            item-value="value"
            :label="$t('gpms.settings.scopeLabel')"
            prepend-inner-icon="mdi-domain"
            variant="outlined"
            density="compact"
            rounded="lg"
            hide-details
            :disabled="loading"
            @update:model-value="onBranchChange"
          ></v-select>
        </v-col>
        <v-col cols="12" md="7">
          <div
            class="gpms-review-record text-body-2"
            :class="selectedBranchId ? 'gpms-review-record--info' : 'gpms-review-record--success'"
          >
            <v-icon size="18" :color="selectedBranchId ? 'info' : 'success'" class="flex-shrink-0">
              {{ selectedBranchId ? 'mdi-domain' : 'mdi-check-circle-outline' }}
            </v-icon>
            <div>
              <template v-if="selectedBranchId">
                <strong class="text-on-surface">{{ $t('gpms.settings.branchModeTitle') }}</strong>
                <span class="ms-1 text-medium-emphasis">{{ $t('gpms.settings.branchModeDesc', { branch: selectedBranchName }) }}</span>
              </template>
              <template v-else>
                <strong class="text-on-surface">{{ $t('gpms.settings.globalModeTitle') }}</strong>
                <span class="ms-1 text-medium-emphasis">{{ $t('gpms.settings.globalModeDesc') }}</span>
              </template>
            </div>
          </div>
        </v-col>
      </v-row>
    </GPMSPageHeader>

    <!-- Loading -->
    <v-row v-if="loading && !hasLoadedSettings && !loadError">
      <v-col cols="12" md="6" v-for="i in 4" :key="i">
        <v-skeleton-loader type="article, actions" class="rounded-lg border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <!-- Error State (NEVER display fake hardcoded defaults when fetch fails) -->
    <GPMSErrorState
      v-else-if="loadError"
      :title="$t('gpms.settings.errorTitle')"
      :message="$t('gpms.settings.fetchError')"
      :loading="loading"
      @retry="retryLoad"
    />

    <!-- Settings Sections -->
    <template v-else-if="hasLoadedSettings">
      <v-row>
        <v-col cols="12" lg="6" v-for="section in sectionsConfig" :key="section.id">
          <v-card class="gpms-card h-100 d-flex flex-column" elevation="0">
            <!-- Section Header -->
            <div class="pa-4 border-b d-flex align-center ga-3">
              <v-avatar :color="section.color" variant="tonal" size="38" rounded="lg" class="flex-shrink-0">
                <v-icon :color="section.color" size="20">{{ section.icon }}</v-icon>
              </v-avatar>
              <div class="min-w-0">
                <h2 class="text-subtitle-1 font-weight-bold mb-0">{{ $t(`gpms.settings.sections.${section.id}.title`) }}</h2>
                <div class="text-caption text-medium-emphasis">{{ $t(`gpms.settings.sections.${section.id}.subtitle`) }}</div>
              </div>
            </div>

            <!-- Section Items -->
            <v-card-text class="pa-4 flex-grow-1">
              <div
                v-for="(item, idx) in section.items"
                :key="item.key"
                :class="[
                  'setting-item py-3',
                  idx < section.items.length - 1 ? 'border-b' : '',
                  isDirty(item.key) ? 'setting-item--dirty px-3 rounded-lg' : '',
                ]"
              >
                <div class="d-flex align-start justify-space-between ga-2 mb-2 flex-wrap">
                  <div class="flex-grow-1 min-w-0">
                    <div class="d-flex align-center flex-wrap ga-2">
                      <span class="text-body-2 font-weight-bold text-on-surface">{{ $t(`gpms.settings.items.${item.key}.label`) }}</span>
                      <v-chip
                        v-if="selectedBranchId"
                        size="x-small"
                        :color="isBranchOverride(item.key) ? 'primary' : 'secondary'"
                        variant="tonal"
                        label
                        class="font-weight-bold"
                      >
                        {{ isBranchOverride(item.key) ? $t('gpms.settings.customForCollege') : $t('gpms.settings.inheritedFromGlobal') }}
                      </v-chip>
                      <v-chip
                        v-if="isDirty(item.key)"
                        size="x-small"
                        color="warning"
                        variant="tonal"
                        label
                        class="font-weight-bold"
                      >
                        {{ $t('gpms.settings.unsavedChange') }}
                      </v-chip>
                    </div>
                    <p class="text-caption text-medium-emphasis mt-1 mb-0">
                      {{ $t(`gpms.settings.items.${item.key}.help`) }}
                    </p>
                  </div>

                  <!-- Per-item Save/Undo -->
                  <div v-if="canEditSettings && isDirty(item.key)" class="d-flex align-center ga-1 flex-shrink-0">
                    <v-btn
                      size="small"
                      color="primary"
                      variant="flat"
                      rounded="lg"
                      class="font-weight-bold"
                      prepend-icon="mdi-check"
                      :loading="savingKey === item.key"
                      @click="saveSingleSetting(item)"
                    >
                      {{ $t('gpms.common.save') }}
                    </v-btn>
                    <v-btn
                      size="small"
                      variant="text"
                      icon="mdi-undo"
                      :aria-label="$t('gpms.settings.undoTitle')"
                      :title="$t('gpms.settings.undoTitle')"
                      @click="resetSingleSetting(item.key)"
                    />
                  </div>
                </div>

                <!-- 1. Boolean Switch -->
                <div v-if="item.type === 'boolean'" class="mt-2 gpms-inner-panel d-flex align-center justify-space-between py-2">
                  <span class="text-body-2 font-weight-bold" :class="draftValues[item.key] ? 'text-success' : 'text-error'">
                    <v-icon size="17" class="me-1">
                      {{ draftValues[item.key] ? 'mdi-check-circle-outline' : 'mdi-close-circle-outline' }}
                    </v-icon>
                    {{ draftValues[item.key] ? $t(`gpms.settings.items.${item.key}.trueLabel`) : $t(`gpms.settings.items.${item.key}.falseLabel`) }}
                  </span>
                  <v-switch
                    v-model="draftValues[item.key]"
                    color="success"
                    hide-details
                    density="compact"
                    inset
                    :disabled="!canEditSettings"
                  ></v-switch>
                </div>

                <!-- 2. Number Input -->
                <div v-else-if="item.type === 'number'" class="mt-2">
                  <v-text-field
                    v-model.number="draftValues[item.key]"
                    type="number"
                    :min="item.min"
                    :max="item.max"
                    :step="item.step || 1"
                    :suffix="$t(`gpms.settings.units.${item.unitKey}`)"
                    variant="outlined"
                    density="compact"
                    rounded="lg"
                    hide-details="auto"
                    :hint="$t('gpms.settings.allowedRangeHint', { min: item.min, max: item.max, unit: $t(`gpms.settings.units.${item.unitKey}`) })"
                    :disabled="!canEditSettings"
                  ></v-text-field>
                </div>

                <!-- 3. Academic Year ID Select -->
                <div v-else-if="item.type === 'academic_year_id'" class="mt-2">
                  <v-select
                    v-model="draftValues[item.key]"
                    :items="academicYearOptions"
                    item-title="title"
                    item-value="value"
                    :label="$t('gpms.settings.approvedAcademicYearLabel')"
                    variant="outlined"
                    density="compact"
                    rounded="lg"
                    hide-details
                    :disabled="!canEditSettings"
                  ></v-select>
                </div>

                <!-- 4. Active Academic Year Object -->
                <div v-else-if="item.type === 'academic_year_obj' && draftValues[item.key]" class="mt-2">
                  <v-row dense>
                    <v-col cols="12" sm="5">
                      <v-text-field
                        v-model="draftValues[item.key].year"
                        :label="$t('gpms.settings.academicYearInputLabel')"
                        variant="outlined"
                        density="compact"
                        rounded="lg"
                        hide-details
                        :disabled="!canEditSettings"
                      ></v-text-field>
                    </v-col>
                    <v-col cols="12" sm="4">
                      <v-select
                        v-model="draftValues[item.key].semester"
                        :items="semesterOptions"
                        item-title="title"
                        item-value="value"
                        :label="$t('gpms.settings.semesterLabel')"
                        variant="outlined"
                        density="compact"
                        rounded="lg"
                        hide-details
                        :disabled="!canEditSettings"
                      ></v-select>
                    </v-col>
                    <v-col cols="12" sm="3" class="d-flex align-center justify-sm-end">
                      <v-switch
                        v-model="draftValues[item.key].is_active"
                        :label="draftValues[item.key].is_active ? $t('gpms.settings.active') : $t('gpms.settings.stopped')"
                        color="success"
                        density="compact"
                        hide-details
                        inset
                        :disabled="!canEditSettings"
                      ></v-switch>
                    </v-col>
                  </v-row>
                </div>
              </div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <!-- Audit Notice -->
      <v-alert
        type="info"
        variant="tonal"
        rounded="lg"
        density="comfortable"
        class="mt-5 text-caption"
        icon="mdi-shield-check-outline"
      >
        {{ $t('gpms.settings.auditNotice') }}
      </v-alert>
    </template>
  </div>
</template>

<script>
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import { notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  name: "SystemSettingsView",
  components: { GPMSErrorState, GPMSPageHeader },
  data() {
    return {
      loading: false,
      loadError: false,
      hasLoadedSettings: false,
      savingAll: false,
      savingKey: null,
      selectedBranchId: null,
      branchesList: [],
      academicYearsList: [],
      umsCurrentAcademicYearId: null,
      umsCurrentAcademicYearLabel: "",
      rawSettings: [],
      originalValues: {},
      draftValues: {},
      sectionsConfig: [
        {
          id: "teams",
          icon: "mdi-account-group-outline",
          color: "primary",
          items: [
            { key: "MIN_TEAM_MEMBERS_LIMIT", type: "number", min: 1, max: 10, unitKey: "student", defaultVal: 2 },
            { key: "MAX_TEAM_MEMBERS_LIMIT", type: "number", min: 1, max: 15, unitKey: "student", defaultVal: 5 },
            { key: "MAX_TEAM_CAPACITY_DEFAULT", type: "number", min: 1, max: 15, unitKey: "student", defaultVal: 5 },
            { key: "ALLOW_CROSS_SPECIALIZATION", type: "boolean", defaultVal: true },
          ],
        },
        {
          id: "proposals",
          icon: "mdi-file-check-outline",
          color: "info",
          items: [
            { key: "PROPOSAL_SUBMISSION_OPEN", type: "boolean", defaultVal: true },
            { key: "REQUIRE_SUPERVISOR_APPROVAL", type: "boolean", defaultVal: true },
            { key: "PROPOSAL_MAX_FILE_SIZE_MB", type: "number", min: 1, max: 100, unitKey: "mb", defaultVal: 10 },
            { key: "EVALUATION_PASSING_SCORE", type: "number", min: 0, max: 100, unitKey: "percent", defaultVal: 60 },
          ],
        },
        {
          id: "withdrawals",
          icon: "mdi-calendar-clock-outline",
          color: "warning",
          items: [
            { key: "WITHDRAWAL_WINDOW_DAYS", type: "number", min: 0, max: 365, unitKey: "day", defaultVal: 14 },
            { key: "WITHDRAWAL_LOCK_PHASE_ORDER", type: "number", min: 1, max: 20, unitKey: "phase", defaultVal: 2 },
          ],
        },
        {
          id: "academic_year",
          icon: "mdi-school-outline",
          color: "success",
          items: [
            { key: "CURRENT_ACADEMIC_YEAR", type: "academic_year_obj", defaultVal: { year: "2026/2027", semester: 1, is_active: true } },
            { key: "CURRENT_ACADEMIC_YEAR_ID", type: "academic_year_id", defaultVal: 2026 },
          ],
        },
      ],
    };
  },
  computed: {
    semesterOptions() {
      return [
        { title: this.$t("gpms.settings.semester1"), value: 1 },
        { title: this.$t("gpms.settings.semester2"), value: 2 },
        { title: this.$t("gpms.settings.semester3"), value: 3 },
      ];
    },
    canEditSettings() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("edit", "gpms-system-settings") : false;
    },
    branchScopeOptions() {
      return [
        { title: this.$t("gpms.settings.globalScopeOption"), value: null },
        ...this.branchesList.map((b) => ({
          title: this.$t("gpms.settings.branchScopePrefix", { name: pickLocalized(b, "name", this.$i18n.locale) }),
          value: b.id,
        })),
      ];
    },
    selectedBranchName() {
      const b = this.branchesList.find((x) => x.id === this.selectedBranchId);
      return b ? pickLocalized(b, "name", this.$i18n.locale) : "";
    },
    academicYearOptions() {
      if (this.academicYearsList.length) {
        return this.academicYearsList.map((y) => ({ title: `${y.label} (${y.id})`, value: Number(y.id) }));
      }
      const currentVal = this.draftValues?.CURRENT_ACADEMIC_YEAR_ID;
      if (currentVal !== undefined && currentVal !== null) {
        return [{ title: String(currentVal), value: Number(currentVal) }];
      }
      return [];
    },
    allItemsFlat() {
      return this.sectionsConfig.flatMap((s) => s.items);
    },
    dirtyItems() {
      if (this.loadError || !this.hasLoadedSettings) return [];
      return this.allItemsFlat.filter((item) => this.isDirty(item.key));
    },
    dirtyCount() {
      return this.dirtyItems.length;
    },
  },
  mounted() {
    this.loadInitialData();
  },
  methods: {
    extractList(res) {
      const d = res?.data?.data || res?.data?.results || res?.data || [];
      return Array.isArray(d) ? d : [];
    },
    async loadInitialData() {
      this.loading = true;
      try {
        const lookRes = await shared.api.get("gpms/ums-lookups/").catch(() => null);
        const lookData = lookRes?.data?.data || {};
        this.branchesList = Array.isArray(lookData.branches) ? lookData.branches : [];
        this.academicYearsList = Array.isArray(lookData.academic_years) ? lookData.academic_years : [];
        const activeYearId = lookData.policies?.current_academic_year_id ?? this.academicYearsList[0]?.id ?? null;
        const activeYearObj = this.academicYearsList.find((y) => Number(y.id) === Number(activeYearId)) || this.academicYearsList[0];
        this.umsCurrentAcademicYearId = activeYearId;
        this.umsCurrentAcademicYearLabel = activeYearObj?.label || "";
        await this.fetchSettings();
      } finally {
        this.loading = false;
      }
    },
    async retryLoad() {
      if (!this.branchesList.length && !this.academicYearsList.length) {
        await this.loadInitialData();
      } else {
        await this.fetchSettings();
      }
    },
    async fetchSettings() {
      this.loading = true;
      this.loadError = false;
      try {
        const params = { page_size: 100 };
        if (this.selectedBranchId) {
          params.branch_id = this.selectedBranchId;
        } else {
          params.is_global = "true";
        }
        const res = await shared.api.get("gpms/system-setting/", { params });
        this.rawSettings = this.extractList(res);
        this.hydrateValues();
        this.hasLoadedSettings = true;
        this.loadError = false;
      } catch (err) {
        console.error("Error fetching settings", err);
        this.loadError = true;
        this.hasLoadedSettings = false;
        this.rawSettings = [];
        this.draftValues = {};
        this.originalValues = {};
        this.showToast(this.$t("gpms.settings.fetchError"), "error");
      } finally {
        this.loading = false;
      }
    },
    findSettingRecord(key) {
      if (this.selectedBranchId) {
        const branchRec = this.rawSettings.find(
          (r) => r.key === key && Number(r.fk_branch) === Number(this.selectedBranchId)
        );
        if (branchRec) return branchRec;
      }
      return this.rawSettings.find((r) => r.key === key && !r.fk_branch) || null;
    },
    isBranchOverride(key) {
      if (!this.selectedBranchId) return false;
      return this.rawSettings.some(
        (r) => r.key === key && Number(r.fk_branch) === Number(this.selectedBranchId)
      );
    },
    normalizeValue(item, rawVal) {
      const v = rawVal && typeof rawVal === "object" && "value" in rawVal && Object.keys(rawVal).length === 1
        ? rawVal.value
        : rawVal;

      if (item.type === "boolean") {
        if (typeof v === "boolean") return v;
        if (v === null || v === undefined) return item.defaultVal;
        return ["true", "1", "yes"].includes(String(v).toLowerCase());
      }
      if (item.type === "academic_year_id") {
        const num = Number(v);
        if (!Number.isNaN(num) && v !== null && v !== undefined && v !== "") return num;
        return this.umsCurrentAcademicYearId ?? item.defaultVal;
      }
      if (item.type === "number") {
        const num = Number(v);
        return Number.isNaN(num) ? item.defaultVal : num;
      }
      if (item.type === "academic_year_obj") {
        const fallbackLabel = this.umsCurrentAcademicYearLabel || item.defaultVal.year;
        if (v && typeof v === "object") {
          return {
            year: v.year || fallbackLabel,
            semester: Number(v.semester) || 1,
            is_active: v.is_active !== false,
          };
        }
        return { ...item.defaultVal, year: fallbackLabel };
      }
      return v ?? item.defaultVal;
    },
    hydrateValues() {
      const nextDraft = {};
      const nextOrig = {};
      for (const item of this.allItemsFlat) {
        const rec = this.findSettingRecord(item.key);
        const norm = this.normalizeValue(item, rec ? rec.value : item.defaultVal);
        nextDraft[item.key] = item.type === "academic_year_obj" ? { ...norm } : norm;
        nextOrig[item.key] = item.type === "academic_year_obj" ? { ...norm } : norm;
      }
      this.draftValues = nextDraft;
      this.originalValues = nextOrig;
    },
    isDirty(key) {
      if (this.loadError || !this.hasLoadedSettings) return false;
      return JSON.stringify(this.draftValues[key]) !== JSON.stringify(this.originalValues[key]);
    },
    resetSingleSetting(key) {
      const orig = this.originalValues[key];
      this.draftValues[key] = orig && typeof orig === "object" ? { ...orig } : orig;
    },
    onBranchChange() {
      this.fetchSettings();
    },
    validateItem(item, val) {
      const label = this.$t(`gpms.settings.items.${item.key}.label`);
      if (item.type === "number") {
        const num = Number(val);
        const unit = this.$t(`gpms.settings.units.${item.unitKey}`);
        if (Number.isNaN(num) || num < item.min || num > item.max) {
          return this.$t("gpms.settings.rangeValidation", { label, min: item.min, max: item.max, unit });
        }
      }
      if (item.key === "MIN_TEAM_MEMBERS_LIMIT" && Number(val) > Number(this.draftValues.MAX_TEAM_MEMBERS_LIMIT)) {
        return this.$t("gpms.settings.minMaxValidation");
      }
      if (item.key === "MAX_TEAM_MEMBERS_LIMIT" && Number(val) < Number(this.draftValues.MIN_TEAM_MEMBERS_LIMIT)) {
        return this.$t("gpms.settings.maxMinValidation");
      }
      if (item.type === "academic_year_obj" && (!val?.year || !String(val.year).trim())) {
        return this.$t("gpms.settings.yearRequiredValidation");
      }
      return null;
    },
    async persistItem(item) {
      const val = this.draftValues[item.key];
      const errMsg = this.validateItem(item, val);
      if (errMsg) {
        this.showToast(errMsg, "warning");
        return false;
      }
      const label = this.$t(`gpms.settings.items.${item.key}.label`);

      if (this.selectedBranchId) {
        await shared.api.post("gpms/system-setting/branch-override/", {
          key: item.key,
          value: val,
          branch_id: this.selectedBranchId,
          description: label,
        });
      } else {
        const rec = this.findSettingRecord(item.key);
        if (rec) {
          await shared.api.patch(`gpms/system-setting/${rec.id}/`, {
            value: val,
            description: rec.description || label,
          });
        } else {
          await shared.api.post("gpms/system-setting/", {
            key: item.key,
            value: val,
            description: label,
          });
        }
      }
      return true;
    },
    async saveSingleSetting(item) {
      if (this.loadError || !this.hasLoadedSettings) return;
      this.savingKey = item.key;
      const label = this.$t(`gpms.settings.items.${item.key}.label`);
      try {
        const ok = await this.persistItem(item);
        if (ok) {
          this.showToast(this.$t("gpms.settings.savedSingle", { label }), "success");
          await this.fetchSettings();
        }
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.settings.saveSingleError", { label });
        this.showToast(msg, "error");
      } finally {
        this.savingKey = null;
      }
    },
    async saveAllChanges() {
      if (this.loadError || !this.hasLoadedSettings || !this.dirtyItems.length) return;
      this.savingAll = true;
      try {
        let saved = 0;
        for (const item of this.dirtyItems) {
          const ok = await this.persistItem(item);
          if (!ok) return;
          saved++;
        }
        this.showToast(this.$t("gpms.settings.savedAll", { count: saved }), "success");
        await this.fetchSettings();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.settings.saveAllError");
        this.showToast(msg, "error");
      } finally {
        this.savingAll = false;
      }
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

.setting-item {
  transition: background-color 0.2s ease, border-color 0.2s ease;
}

.setting-item--dirty {
  background: rgba(var(--v-theme-warning), 0.06);
  border: 1px solid rgba(var(--v-theme-warning), 0.26);
}

.settings-save-btn.v-btn--disabled {
  opacity: 0.72;
}
</style>
