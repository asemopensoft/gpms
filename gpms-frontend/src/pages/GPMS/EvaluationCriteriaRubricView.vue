<template>
  <div class="evaluation-criteria-rubric gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.criteria.title')"
      :description="$t('gpms.criteria.description')"
      icon="mdi-format-list-checks"
      show-refresh
      :loading="loading"
      @refresh="fetchData"
    >
      <template #actions>
        <v-btn
          v-if="canAddSet"
          color="primary"
          variant="tonal"
          prepend-icon="mdi-folder-plus-outline"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          @click="openCreateSetDialog"
        >
          {{ $t('gpms.criteria.newSetBtn') }}
        </v-btn>
        <v-tooltip
          v-if="canAddCriterion"
          :disabled="canAddToCurrentSet"
          location="bottom"
        >
          <template #activator="{ props }">
            <span v-bind="props" class="d-inline-block">
              <v-btn
                color="primary"
                variant="flat"
                prepend-icon="mdi-plus"
                rounded="lg"
                size="small"
                class="font-weight-bold"
                :disabled="!canAddToCurrentSet"
                @click="openCreateCriterion"
              >
                {{ $t('gpms.criteria.addCriterionBtn') }}
              </v-btn>
            </span>
          </template>
          <span>{{ !currentSet ? $t('gpms.criteria.noSetGuard') : $t('gpms.criteria.publishedSetLockedHint') }}</span>
        </v-tooltip>
      </template>

      <!-- Branch, Track & Output Type Filters -->
      <v-row dense align="center" class="mb-2">
        <v-col cols="12" sm="6" md="4">
          <v-select
            v-model="filterBranchId"
            :items="branchesList"
            :item-title="(b) => pickLocalized(b, 'name', $i18n.locale)"
            item-value="id"
            :label="$t('gpms.criteria.filterBranch')"
            variant="outlined"
            density="compact"
            rounded="lg"
            hide-details
            clearable
            prepend-inner-icon="mdi-domain"
            @update:modelValue="fetchData"
          >
            <template #prepend-item>
              <v-list-item :title="$t('gpms.criteria.allColleges')" @click="filterBranchId = null; fetchData()">
                <template #prepend><v-icon color="primary">mdi-earth</v-icon></template>
              </v-list-item>
              <v-divider></v-divider>
            </template>
          </v-select>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-select
            v-model="filterTrackId"
            :items="tracksList"
            :item-title="(tr) => pickLocalized(tr, 'name', $i18n.locale)"
            item-value="id"
            :label="$t('gpms.criteria.filterTrack')"
            variant="outlined"
            density="compact"
            rounded="lg"
            hide-details
            clearable
            prepend-inner-icon="mdi-road-variant"
            @update:modelValue="fetchData"
          ></v-select>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-select
            v-model="filterOutputTypeId"
            :items="outputTypesList"
            :item-title="(ot) => pickLocalized(ot, 'name', $i18n.locale)"
            item-value="id"
            :label="$t('gpms.criteria.filterOutputType')"
            variant="outlined"
            density="compact"
            rounded="lg"
            hide-details
            clearable
            prepend-inner-icon="mdi-shape-outline"
            @update:modelValue="fetchData"
          ></v-select>
        </v-col>
        <v-col cols="12" sm="6" md="2" class="d-flex align-center justify-md-end">
          <v-chip
            :color="hasActiveFilters ? 'primary' : 'secondary'"
            variant="tonal"
            size="small"
            label
            class="font-weight-bold"
            :prepend-icon="hasActiveFilters ? 'mdi-filter-check' : 'mdi-earth'"
          >
            {{ hasActiveFilters ? $t('gpms.criteria.setsCount', { count: currentSetsCount }) : $t('gpms.common.general') }}
          </v-chip>
        </v-col>
      </v-row>

      <!-- Sets Tabs -->
      <v-tabs
        v-if="criteriaSets.length > 0"
        v-model="selectedSetId"
        color="primary"
        align-tabs="start"
        show-arrows
        density="comfortable"
        class="mb-3"
      >
        <v-tab v-for="set in criteriaSets" :key="set.id" :value="set.id" class="font-weight-bold">
          <v-icon start size="18">mdi-folder-check-outline</v-icon>
          <span>{{ pickLocalized(set, 'name', $i18n.locale) }}</span>
          <v-chip size="x-small" :color="set.is_published ? 'success' : 'secondary'" variant="tonal" label class="ms-2">
            {{ set.is_published ? $t('gpms.criteria.publishedLabel') : $t('gpms.common.draft') }}
          </v-chip>
          <v-chip
            v-if="set.fk_branch"
            size="x-small"
            color="primary"
            variant="tonal"
            label
            class="ms-1"
            :title="$t('gpms.criteria.collegeScopeTitle', { id: set.fk_branch })"
          >
            <v-icon size="11" start>mdi-domain</v-icon>{{ $t('gpms.criteria.collegeBadge') }}
          </v-chip>
          <v-chip
            v-if="outputTypeLabel(set)"
            size="x-small"
            color="info"
            variant="tonal"
            label
            class="ms-1"
          >
            <v-icon size="11" start>mdi-shape-outline</v-icon>{{ outputTypeLabel(set) }}
          </v-chip>
        </v-tab>
      </v-tabs>

      <!-- Weight Gauge & Validation Banner (VQA-019: full-width 100% progress bar) -->
      <div
        v-if="!loadError && currentSet"
        class="weight-banner pa-4 rounded-lg border"
        :class="totalWeight === 100 ? 'weight-banner--balanced' : 'weight-banner--unbalanced'"
      >
        <div class="gpms-card-header mb-3">
          <div class="d-flex align-center ga-3 min-w-0">
            <v-avatar :color="totalWeight === 100 ? 'success' : 'warning'" variant="tonal" size="40" rounded="lg" class="flex-shrink-0">
              <v-icon :color="totalWeight === 100 ? 'success' : 'warning'" size="22">
                {{ totalWeight === 100 ? 'mdi-check-decagram-outline' : 'mdi-alert-outline' }}
              </v-icon>
            </v-avatar>
            <div class="min-w-0">
              <div class="font-weight-bold text-body-1" :class="totalWeight === 100 ? 'text-success' : 'text-warning'">
                {{ totalWeight === 100 ? $t('gpms.criteria.weightBalanced') : $t('gpms.criteria.weightUnbalanced', { total: totalWeight }) }}
              </div>
              <div class="text-caption text-medium-emphasis">
                {{ $t('gpms.criteria.weightHelp') }}
              </div>
            </div>
          </div>

          <div class="d-flex align-center ga-3 flex-shrink-0">
            <span class="text-subtitle-1 font-weight-black" :class="totalWeight === 100 ? 'text-success' : 'text-warning'">
              {{ totalWeight }}%
            </span>
            <v-btn
              v-if="canPublishSet && currentSet && !currentSet.is_published"
              color="success"
              variant="flat"
              size="small"
              rounded="lg"
              prepend-icon="mdi-publish"
              class="font-weight-bold"
              :disabled="totalWeight !== 100"
              :loading="saving"
              @click="publishCurrentSet"
            >
              {{ $t('gpms.criteria.publishSetBtn') }}
            </v-btn>
          </div>
        </div>

        <div class="gpms-progress-wrap">
          <v-progress-linear
            :model-value="Math.min(Math.max(totalWeight, 0), 100)"
            :color="totalWeight === 100 ? 'success' : 'warning'"
            bg-color="surface-variant"
            height="10"
            rounded
          />
        </div>
      </div>
    </GPMSPageHeader>

    <!-- ERROR / LOADING / EMPTY / CRITERIA CARDS -->
    <GPMSErrorState
      v-if="loadError"
      :title="$t('gpms.criteria.fetchError')"
      :loading="loading"
      @retry="fetchData"
    />

    <v-row v-else-if="loading && criteriaSets.length === 0">
      <v-col cols="12" md="6" v-for="i in 4" :key="i">
        <v-skeleton-loader type="article" class="rounded-lg border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <v-card v-else-if="criteriaSets.length === 0" class="gpms-card pa-10 text-center" elevation="0">
      <v-avatar color="surface-variant" size="72" class="mb-3">
        <v-icon size="36" color="primary">mdi-folder-outline</v-icon>
      </v-avatar>
      <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.criteria.emptySetsTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-4">{{ $t('gpms.criteria.emptySetsSubtitle') }}</p>
      <div class="d-flex flex-wrap justify-center ga-2">
        <v-btn
          v-if="hasActiveFilters"
          variant="tonal"
          color="primary"
          prepend-icon="mdi-filter-off-outline"
          rounded="lg"
          @click="resetFilters"
        >
          {{ $t('gpms.criteria.resetFiltersBtn') }}
        </v-btn>
        <v-btn
          v-if="canAddSet"
          color="primary"
          variant="flat"
          prepend-icon="mdi-folder-plus-outline"
          rounded="lg"
          class="font-weight-bold"
          @click="openCreateSetDialog"
        >
          {{ $t('gpms.criteria.newSetBtn') }}
        </v-btn>
      </div>
    </v-card>

    <v-card v-else-if="currentSetCriteria.length === 0" class="gpms-card pa-10 text-center" elevation="0">
      <v-avatar color="surface-variant" size="72" class="mb-3">
        <v-icon size="36" color="primary">mdi-format-list-checks</v-icon>
      </v-avatar>
      <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.criteria.emptyCriteriaTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-4">{{ $t('gpms.criteria.emptyCriteriaSubtitle') }}</p>
      <v-btn
        v-if="canAddCriterion && canAddToCurrentSet"
        color="primary"
        variant="flat"
        prepend-icon="mdi-plus"
        rounded="lg"
        class="font-weight-bold"
        @click="openCreateCriterion"
      >
        {{ $t('gpms.criteria.addCriterionBtn') }}
      </v-btn>
    </v-card>

    <v-row v-else>
      <v-col cols="12" md="6" v-for="(crit, idx) in currentSetCriteria" :key="crit.id">
        <v-card class="criterion-card gpms-card pa-4 h-100 d-flex flex-column" elevation="0">
          <div class="gpms-card-header mb-2">
            <div class="gpms-card-header__start">
              <v-chip size="x-small" variant="flat" label class="gpms-id-chip">
                {{ $t('gpms.criteria.criterionBadge', { order: crit.order || (idx + 1) }) }}
              </v-chip>
              <h3 class="text-subtitle-1 font-weight-bold text-on-surface mb-0">
                {{ pickLocalized(crit, 'name', $i18n.locale) }}
              </h3>
            </div>

            <v-chip size="small" color="primary" variant="tonal" label class="font-weight-black flex-shrink-0">
              {{ $t('gpms.criteria.weightLabel', { weight: crit.weight }) }}
            </v-chip>
          </div>

          <v-card-text class="pa-0 py-2 flex-grow-1">
            <p class="text-body-2 text-medium-emphasis mb-3">
              {{ crit.description || $t('gpms.criteria.noDescription') }}
            </p>

            <div v-if="parseQuestions(crit.questions).length" class="gpms-inner-panel">
              <div class="gpms-section-heading text-caption mb-1">
                <v-icon size="14" class="text-medium-emphasis">mdi-help-circle-outline</v-icon>
                <span>{{ $t('gpms.criteria.guidanceQuestions') }}</span>
              </div>
              <ul class="gpms-tips-list text-caption text-on-surface">
                <li v-for="(q, qidx) in parseQuestions(crit.questions)" :key="qidx">{{ q }}</li>
              </ul>
            </div>
          </v-card-text>

          <template v-if="(canEditCriterion || canDeleteCriterion) && !currentSet?.is_published">
            <v-divider class="my-2" />
            <div class="d-flex align-center justify-end ga-1 pt-1">
              <v-btn
                v-if="canEditCriterion"
                icon="mdi-pencil-outline"
                :aria-label="$t('gpms.common.edit')"
                size="small"
                variant="text"
                color="primary"
                @click="openEditCriterion(crit)"
              />
              <v-btn
                v-if="canDeleteCriterion"
                icon="mdi-delete-outline"
                :aria-label="$t('gpms.common.delete')"
                size="small"
                variant="text"
                color="error"
                @click="confirmDelete(crit)"
              />
            </div>
          </template>
        </v-card>
      </v-col>
    </v-row>

    <!-- CREATE CRITERIA SET DIALOG (Core CustomDialog — VQA-016) -->
    <custom-dialog
      v-model="setDialog"
      :title="$t('gpms.criteria.newSetDialogTitle')"
      width="560"
      height="auto"
    >
      <v-text-field
        v-model="newSetName"
        :label="$t('gpms.criteria.setNameArLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      ></v-text-field>
      <v-select
        v-model="newSetOutputTypeId"
        :items="outputTypesList"
        :item-title="(ot) => pickLocalized(ot, 'name', $i18n.locale)"
        item-value="id"
        :label="$t('gpms.criteria.setOutputTypeLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        clearable
        class="mb-3"
        prepend-inner-icon="mdi-shape-outline"
        :hint="$t('gpms.criteria.setOutputTypeHint')"
        persistent-hint
      ></v-select>
      <v-select
        v-model="newSetBranchId"
        :items="branchesList"
        :item-title="(b) => pickLocalized(b, 'name', $i18n.locale)"
        item-value="id"
        :label="$t('gpms.criteria.setBranchLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        clearable
        class="mb-3"
        prepend-inner-icon="mdi-domain"
        :hint="$t('gpms.criteria.setBranchHint')"
        persistent-hint
      ></v-select>
      <v-select
        v-model="newSetTrackId"
        :items="tracksList"
        :item-title="(tr) => pickLocalized(tr, 'name', $i18n.locale)"
        item-value="id"
        :label="$t('gpms.criteria.setTrackLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        clearable
        prepend-inner-icon="mdi-road-variant"
        :hint="$t('gpms.criteria.setTrackHint')"
        persistent-hint
      ></v-select>

      <template #actions>
        <v-btn variant="text" @click="setDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="saving" @click="createNewSet">
          {{ $t('gpms.criteria.createSetBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- CREATE / EDIT CRITERION DIALOG (Core CustomDialog — VQA-016) -->
    <custom-dialog
      v-model="formDialog"
      :title="isEditing ? $t('gpms.criteria.editCriterionTitle') : $t('gpms.criteria.createCriterionTitle')"
      width="600"
      height="auto"
    >
      <v-text-field
        v-model="formData.name_ar"
        :label="$t('gpms.criteria.criterionNameArLabel')"
        variant="outlined"
        density="compact"
        class="mb-3"
        rounded="lg"
      ></v-text-field>

      <v-text-field
        v-model="formData.name_en"
        :label="$t('gpms.criteria.criterionNameEnLabel')"
        variant="outlined"
        density="compact"
        class="mb-3"
        rounded="lg"
      ></v-text-field>

      <v-row dense>
        <v-col cols="12" sm="6">
          <v-text-field
            v-model.number="formData.weight"
            :label="$t('gpms.criteria.weightPercentLabel')"
            type="number"
            min="1"
            max="100"
            variant="outlined"
            density="compact"
            class="mb-3"
            rounded="lg"
          ></v-text-field>
        </v-col>
        <v-col cols="12" sm="6">
          <v-text-field
            v-model.number="formData.order"
            :label="$t('gpms.criteria.orderInFormLabel')"
            type="number"
            variant="outlined"
            density="compact"
            class="mb-3"
            rounded="lg"
          ></v-text-field>
        </v-col>
      </v-row>

      <v-textarea
        v-model="formData.description"
        :label="$t('gpms.criteria.criterionDescLabel')"
        variant="outlined"
        density="compact"
        rows="3"
        class="mb-4"
        rounded="lg"
      ></v-textarea>

      <!-- Guiding Questions Editor (SelectionCriterion.questions: string[]) -->
      <div class="gpms-inner-panel">
        <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-2">
          <div class="d-flex align-center ga-1 text-caption font-weight-bold text-on-surface">
            <v-icon size="16" color="primary">mdi-help-circle-outline</v-icon>
            <span>{{ $t('gpms.criteria.questionsEditorTitle') }}</span>
          </div>
          <v-btn
            size="x-small"
            color="primary"
            variant="tonal"
            prepend-icon="mdi-plus"
            rounded="lg"
            @click="addQuestionRow"
          >
            {{ $t('gpms.criteria.addQuestionBtn') }}
          </v-btn>
        </div>

        <p v-if="formData.questions.length === 0" class="text-caption text-medium-emphasis mb-0">
          {{ $t('gpms.criteria.questionsEmptyHint') }}
        </p>

        <div
          v-for="(q, qIdx) in formData.questions"
          :key="qIdx"
          class="d-flex align-center ga-2 mb-2"
        >
          <v-text-field
            v-model="formData.questions[qIdx]"
            :label="$t('gpms.criteria.questionItemLabel', { index: qIdx + 1 })"
            variant="outlined"
            density="compact"
            rounded="lg"
            hide-details
            class="flex-grow-1"
          ></v-text-field>
          <v-btn
            icon="mdi-delete-outline"
            :aria-label="$t('gpms.criteria.removeQuestionAria')"
            size="small"
            variant="text"
            color="error"
            @click="removeQuestionRow(qIdx)"
          />
        </div>
      </div>

      <template #actions>
        <v-btn variant="text" @click="formDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="saving" @click="saveCriterion">
          {{ $t('gpms.criteria.saveCriterionBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- Core Global ConfirmDialog -->
    <ConfirmDialog
      v-model="deleteDialog"
      type="delete"
      :message="$t('gpms.criteria.deleteConfirmMsg')"
      :confirmBtn="performDelete"
    />
  </div>
</template>

<script>
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import { notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  components: { GPMSErrorState, GPMSPageHeader },
  name: "EvaluationCriteriaRubricView",
  data() {
    return {
      loading: false,
      loadError: false,
      saving: false,
      criteriaSets: [],
      criteriaList: [],
      selectedSetId: null,
      setDialog: false,
      newSetName: "",
      newSetOutputTypeId: null,
      formDialog: false,
      isEditing: false,
      formData: {
        id: null,
        fk_set: null,
        name_ar: "",
        name_en: "",
        weight: 25,
        order: 1,
        description: "",
        questions: [],
      },
      deleteDialog: false,
      deleteTarget: null,
      filterBranchId: null,
      filterTrackId: null,
      filterOutputTypeId: null,
      branchesList: [],
      tracksList: [],
      outputTypesList: [],
      newSetBranchId: null,
      newSetTrackId: null,
    };
  },
  computed: {
    canAddSet() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("add", "gpms-criteria-sets") : false;
    },
    canPublishSet() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("edit", "gpms-criteria-sets") : false;
    },
    canAddCriterion() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("add", "gpms-selection-criteria") : false;
    },
    canEditCriterion() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("edit", "gpms-selection-criteria") : false;
    },
    canDeleteCriterion() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("delete", "gpms-selection-criteria") : false;
    },
    currentSet() {
      return this.criteriaSets.find((s) => s.id === this.selectedSetId) || null;
    },
    canAddToCurrentSet() {
      return Boolean(this.currentSet && !this.currentSet.is_published);
    },
    hasActiveFilters() {
      return Boolean(this.filterBranchId || this.filterTrackId || this.filterOutputTypeId);
    },
    currentSetCriteria() {
      if (!this.selectedSetId) return [];
      return this.criteriaList.filter((c) => c.fk_set === this.selectedSetId);
    },
    totalWeight() {
      return Math.round(
        this.currentSetCriteria.reduce((sum, c) => sum + (parseFloat(c.weight) || 0), 0) * 100
      ) / 100;
    },
    currentSetsCount() {
      return this.criteriaSets.length;
    },
    currentScopeLabel() {
      if (this.filterBranchId && this.filterTrackId) return this.$t("gpms.criteria.filterBranch");
      if (this.filterBranchId) return this.$t("gpms.criteria.collegeBadge");
      if (this.filterTrackId) return this.$t("gpms.criteria.filterTrack");
      if (this.filterOutputTypeId) return this.$t("gpms.criteria.filterOutputType");
      return this.$t("gpms.criteria.allColleges");
    },
  },
  mounted() {
    this.fetchData();
    this.fetchBranches();
    this.fetchTracks();
    this.fetchOutputTypes();
  },
  methods: {
    pickLocalized,
    outputTypeLabel(set) {
      if (!set) return "";
      const match = this.outputTypesList.find((ot) => ot.id === set.fk_output_type);
      return match ? pickLocalized(match, "name", this.$i18n.locale) : (set.output_type_name || "");
    },
    parseQuestions(raw) {
      if (!raw) return [];
      if (Array.isArray(raw)) {
        return raw.map((q) => String(q ?? "").trim()).filter(Boolean);
      }
      const str = String(raw).trim();
      if (!str) return [];
      if (str.startsWith("[")) {
        try {
          const parsed = JSON.parse(str);
          if (Array.isArray(parsed)) {
            return parsed.map((q) => String(q ?? "").trim()).filter(Boolean);
          }
        } catch {
          // fallback to line split
        }
      }
      return str.split(/\r?\n/).map((line) => line.trim()).filter(Boolean);
    },
    addQuestionRow() {
      this.formData.questions.push("");
    },
    removeQuestionRow(index) {
      this.formData.questions.splice(index, 1);
    },
    resetFilters() {
      this.filterBranchId = null;
      this.filterTrackId = null;
      this.filterOutputTypeId = null;
      this.fetchData();
    },
    openCreateSetDialog() {
      this.newSetName = "";
      this.newSetOutputTypeId = this.filterOutputTypeId || null;
      this.newSetBranchId = this.filterBranchId || null;
      this.newSetTrackId = this.filterTrackId || null;
      this.setDialog = true;
    },
    async fetchBranches() {
      try {
        const res = await shared.api.get("gpms/ums-lookups/");
        const branches = res?.data?.data?.branches || [];
        this.branchesList = Array.isArray(branches) ? branches : [];
      } catch {
        this.branchesList = [];
      }
    },
    async fetchTracks() {
      try {
        const res = await shared.api.get("gpms/project-track/");
        const data = res?.data?.data || res?.data?.results || res?.data || [];
        this.tracksList = Array.isArray(data) ? data : [];
      } catch {
        this.tracksList = [];
      }
    },
    async fetchOutputTypes() {
      try {
        const res = await shared.api.get("gpms/output-type/");
        const data = res?.data?.data || res?.data?.results || res?.data || [];
        this.outputTypesList = Array.isArray(data) ? data : [];
      } catch {
        this.outputTypesList = [];
      }
    },
    async fetchData() {
      this.loading = true;
      this.loadError = false;
      try {
        const params = {};
        if (this.filterBranchId) params.branch_id = this.filterBranchId;
        if (this.filterTrackId) params.track_id = this.filterTrackId;
        if (this.filterOutputTypeId) params.output_type_id = this.filterOutputTypeId;

        const [resSets, resCrit] = await Promise.all([
          shared.api.get("gpms/criteria-set/", { params }),
          shared.api.get("gpms/selection-criterion/"),
        ]);
        const s = resSets?.data?.data || resSets?.data?.results || resSets?.data || [];
        const c = resCrit?.data?.data || resCrit?.data?.results || resCrit?.data || [];
        this.criteriaSets = Array.isArray(s) ? s : [];
        this.criteriaList = Array.isArray(c) ? c : [];
        if (this.criteriaSets.length > 0 && !this.selectedSetId) {
          this.selectedSetId = this.criteriaSets[0].id;
        } else if (this.criteriaSets.length > 0) {
          const still = this.criteriaSets.find((item) => item.id === this.selectedSetId);
          if (!still) this.selectedSetId = this.criteriaSets[0].id;
        } else {
          this.selectedSetId = null;
        }
      } catch (err) {
        console.error("Error fetching criteria", err);
        this.loadError = true;
      } finally {
        this.loading = false;
      }
    },
    async createNewSet() {
      if (!this.newSetName || !this.newSetName.trim()) {
        this.showToast(this.$t("gpms.criteria.setNameRequired"), "warning");
        return;
      }
      this.saving = true;
      try {
        const payload = {
          name_ar: this.newSetName.trim(),
          version: 1,
        };
        if (this.newSetOutputTypeId) payload.fk_output_type = this.newSetOutputTypeId;
        if (this.newSetBranchId) payload.fk_branch = this.newSetBranchId;
        if (this.newSetTrackId) payload.fk_track = this.newSetTrackId;

        const res = await shared.api.post("gpms/criteria-set/", payload);
        const created = res?.data?.data || res?.data;
        const scopeMsg = this.newSetBranchId ? this.$t("gpms.criteria.collegeScopeSuffix") : this.$t("gpms.criteria.generalScopeSuffix");
        this.showToast(this.$t("gpms.criteria.setCreatedSuccess", { scope: scopeMsg }), "success");
        this.setDialog = false;
        this.newSetName = "";
        this.newSetOutputTypeId = null;
        this.newSetBranchId = null;
        this.newSetTrackId = null;
        await this.fetchData();
        if (created?.id) this.selectedSetId = created.id;
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.criteria.setCreateError");
        this.showToast(msg, "error");
      } finally {
        this.saving = false;
      }
    },
    async publishCurrentSet() {
      if (!this.selectedSetId) return;
      this.saving = true;
      try {
        await shared.api.patch(`gpms/criteria-set/${this.selectedSetId}/publish/`, {});
        this.showToast(this.$t("gpms.criteria.setPublishedSuccess"), "success");
        await this.fetchData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.criteria.setPublishError");
        this.showToast(msg, "error");
      } finally {
        this.saving = false;
      }
    },
    openCreateCriterion() {
      if (!this.currentSet) {
        this.showToast(this.$t("gpms.criteria.noSetGuard"), "warning");
        return;
      }
      if (this.currentSet.is_published) {
        this.showToast(this.$t("gpms.criteria.publishedSetLockedHint"), "warning");
        return;
      }
      this.isEditing = false;
      this.formData = {
        id: null,
        fk_set: this.selectedSetId,
        name_ar: "",
        name_en: "",
        weight: Math.max(0, 100 - this.totalWeight) || 25,
        order: this.currentSetCriteria.length + 1,
        description: "",
        questions: [],
      };
      this.formDialog = true;
    },
    openEditCriterion(crit) {
      this.isEditing = true;
      this.formData = {
        id: crit.id,
        fk_set: crit.fk_set,
        name_ar: crit.name_ar,
        name_en: crit.name_en || "",
        weight: crit.weight,
        order: crit.order || 1,
        description: crit.description || "",
        questions: this.parseQuestions(crit.questions),
      };
      this.formDialog = true;
    },
    async saveCriterion() {
      if (!this.formData.fk_set) {
        this.showToast(this.$t("gpms.criteria.noSetGuard"), "warning");
        return;
      }
      if (!this.formData.name_ar || !this.formData.weight) {
        this.showToast(this.$t("gpms.criteria.criterionValidation"), "warning");
        return;
      }
      this.saving = true;
      try {
        const payload = {
          fk_set: this.formData.fk_set,
          name_ar: this.formData.name_ar.trim(),
          name_en: (this.formData.name_en || "").trim(),
          weight: this.formData.weight,
          order: this.formData.order || 0,
          description: (this.formData.description || "").trim(),
          questions: (this.formData.questions || [])
            .map((q) => String(q ?? "").trim())
            .filter(Boolean),
        };
        if (this.isEditing) {
          await shared.api.patch(`gpms/selection-criterion/${this.formData.id}/`, payload);
          this.showToast(this.$t("gpms.criteria.criterionUpdated"), "success");
        } else {
          await shared.api.post("gpms/selection-criterion/", payload);
          this.showToast(this.$t("gpms.criteria.criterionCreated"), "success");
        }
        this.formDialog = false;
        await this.fetchData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.criteria.criterionSaveError");
        this.showToast(msg, "error");
      } finally {
        this.saving = false;
      }
    },
    confirmDelete(crit) {
      this.deleteTarget = crit;
      this.deleteDialog = true;
    },
    async performDelete() {
      const crit = this.deleteTarget;
      if (!crit) return;
      try {
        await shared.api.delete(`gpms/selection-criterion/${crit.id}/`);
        this.showToast(this.$t("gpms.criteria.criterionDeleted"), "info");
        await this.fetchData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.criteria.criterionDeleteError");
        this.showToast(msg, "error");
      } finally {
        this.deleteTarget = null;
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

.evaluation-criteria-rubric .weight-banner {
  background: rgba(var(--v-theme-on-surface), 0.02);
}

.evaluation-criteria-rubric .weight-banner.weight-banner--balanced {
  border-color: rgba(var(--v-theme-success), 0.35);
}

.evaluation-criteria-rubric .weight-banner.weight-banner--unbalanced {
  border-color: rgba(var(--v-theme-warning), 0.45);
}
</style>
