<template>
  <div class="evaluation-criteria-rubric pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- Header -->
    <GPMSPageHeader
      :title="$t('gpms.criteria.title')"
      :description="$t('gpms.criteria.description')"
      icon="mdi-format-list-checks"
    >
      <template #actions>
        <v-btn v-if="canAddSet" color="primary" variant="tonal" prepend-icon="mdi-folder-plus-outline" rounded="lg" class="font-weight-bold" @click="setDialog = true">
          {{ $t('gpms.criteria.newSetBtn') }}
        </v-btn>
        <v-btn v-if="canAddCriterion" color="primary" prepend-icon="mdi-plus" rounded="lg" class="font-weight-bold" @click="openCreateCriterion">
          {{ $t('gpms.criteria.addCriterionBtn') }}
        </v-btn>
        <v-btn icon="mdi-refresh" :aria-label="$t('gpms.common.refreshData')" variant="tonal" rounded="lg" :loading="loading" @click="fetchData"></v-btn>
      </template>
      <!-- Sets Tabs -->
      <v-divider class="my-4"></v-divider>

      <!-- P1: Branch & Track Filters -->
      <v-row dense class="mb-3">
        <v-col cols="12" sm="5">
          <v-select
            v-model="filterBranchId"
            :items="branchesList"
            :item-title="(b) => pickLocalized(b, 'name', $i18n.locale)"
            item-value="id"
            :label="$t('gpms.criteria.filterBranch')"
            variant="outlined"
            density="compact"
            rounded="lg"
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
        <v-col cols="12" sm="5">
          <v-select
            v-model="filterTrackId"
            :items="tracksList"
            :item-title="(tr) => pickLocalized(tr, 'name', $i18n.locale)"
            item-value="id"
            :label="$t('gpms.criteria.filterTrack')"
            variant="outlined"
            density="compact"
            rounded="lg"
            clearable
            prepend-inner-icon="mdi-road-variant"
            @update:modelValue="fetchData"
          ></v-select>
        </v-col>
        <v-col cols="12" sm="2" class="d-flex align-center">
          <v-chip
            v-if="filterBranchId || filterTrackId"
            color="primary"
            variant="tonal"
            size="small"
            class="font-weight-bold"
            prepend-icon="mdi-filter-check"
          >
            {{ $t('gpms.criteria.setsCount', { count: currentSetsCount }) }}
          </v-chip>
          <v-chip
            v-else
            color="secondary"
            variant="tonal"
            size="small"
            prepend-icon="mdi-earth"
          >
            {{ $t('gpms.common.general') }}
          </v-chip>
        </v-col>
      </v-row>

      <v-tabs v-model="selectedSetId" color="primary" align-tabs="start" class="mb-2">
        <v-tab v-for="set in criteriaSets" :key="set.id" :value="set.id" class="font-weight-bold">
          <v-icon start>mdi-folder-check-outline</v-icon>
          {{ pickLocalized(set, 'name', $i18n.locale) }}
          <v-chip size="x-small" :color="set.is_published ? 'success' : 'grey'" class="ms-2">
            {{ set.is_published ? $t('gpms.criteria.publishedLabel') : $t('gpms.common.draft') }}
          </v-chip>
          <v-chip
            v-if="set.fk_branch"
            size="x-small"
            color="primary"
            variant="tonal"
            class="ms-1"
            :title="$t('gpms.criteria.collegeScopeTitle', { id: set.fk_branch })"
          >
            <v-icon size="10" start>mdi-domain</v-icon>{{ $t('gpms.criteria.collegeBadge') }}
          </v-chip>
          <v-chip
            v-else
            size="x-small"
            color="secondary"
            variant="tonal"
            class="ms-1"
          >
            <v-icon size="10" start>mdi-earth</v-icon>{{ $t('gpms.common.general') }}
          </v-chip>
        </v-tab>
      </v-tabs>

      <!-- Weight Gauge & Validation Banner -->
      <div class="pa-4 rounded-xl border mt-3 d-flex flex-column flex-md-row align-md-center justify-space-between ga-4" :class="totalWeight === 100 ? 'bg-surface-variant border-green' : 'bg-surface-variant border-warning'">
        <div class="d-flex align-center ga-3">
          <v-avatar :color="totalWeight === 100 ? 'success' : 'warning'" size="44">
            <v-icon color="white" size="24">{{ totalWeight === 100 ? 'mdi-check-decagram' : 'mdi-alert' }}</v-icon>
          </v-avatar>
          <div>
            <div class="font-weight-black text-body-1" :class="totalWeight === 100 ? 'text-success' : 'text-warning'">
              {{ totalWeight === 100 ? $t('gpms.criteria.weightBalanced') : $t('gpms.criteria.weightUnbalanced', { total: totalWeight }) }}
            </div>
            <span class="text-caption text-medium-emphasis">
              {{ $t('gpms.criteria.weightHelp') }}
            </span>
          </div>
        </div>

        <div class="d-flex align-center ga-3" style="min-width: 240px;">
          <v-progress-linear
            :model-value="totalWeight"
            :color="totalWeight === 100 ? 'success' : 'warning'"
            height="10"
            rounded
            class="flex-grow-1"
          ></v-progress-linear>

          <v-btn
            v-if="canPublishSet && currentSet && !currentSet.is_published"
            color="success"
            variant="flat"
            size="small"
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
    </GPMSPageHeader>

    <!-- CRITERIA CARDS -->
    <v-row v-if="loading && criteriaList.length === 0">
      <v-col cols="12" md="6" v-for="i in 4" :key="i">
        <v-skeleton-loader type="article" class="rounded-xl border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <v-row v-else>
      <v-col cols="12" md="6" v-for="(crit, idx) in currentSetCriteria" :key="crit.id">
        <v-card class="criterion-card rounded-xl border elevation-1 pa-4 h-100 d-flex flex-column bg-surface" hover>
          <div class="d-flex align-start justify-space-between mb-2">
            <div class="d-flex align-center ga-2">
              <v-chip size="small" color="primary" variant="flat" class="font-weight-bold">
                {{ $t('gpms.criteria.criterionBadge', { order: crit.order || (idx + 1) }) }}
              </v-chip>
              <h3 class="text-subtitle-1 font-weight-black text-on-surface mb-0">{{ pickLocalized(crit, 'name', $i18n.locale) }}</h3>
            </div>

            <v-chip size="default" color="primary" variant="tonal" class="font-weight-black">
              {{ $t('gpms.criteria.weightLabel', { weight: crit.weight }) }}
            </v-chip>
          </div>

          <v-card-text class="pa-0 py-2 flex-grow-1">
            <p class="text-body-2 text-on-surface-variant mb-3">
              {{ crit.description || $t('gpms.criteria.noDescription') }}
            </p>

            <div v-if="crit.questions && crit.questions.length" class="pa-3 rounded-lg bg-surface-variant border">
              <div class="text-caption font-weight-bold text-primary mb-1">
                <v-icon start size="14">mdi-help-circle-outline</v-icon>
                {{ $t('gpms.criteria.guidanceQuestions') }}
              </div>
              <ul class="text-caption text-on-surface-variant ps-4 mb-0">
                <li v-for="(q, qidx) in crit.questions" :key="qidx">{{ q }}</li>
              </ul>
            </div>
          </v-card-text>

          <v-divider class="my-2"></v-divider>

          <div class="d-flex align-center justify-end ga-1 pt-1">
            <v-btn v-if="canEditCriterion" icon="mdi-pencil-outline" :aria-label="$t('gpms.common.edit')" size="small" variant="text" color="primary" @click="openEditCriterion(crit)"></v-btn>
            <v-btn v-if="canDeleteCriterion" icon="mdi-delete-outline" :aria-label="$t('gpms.common.delete')" size="small" variant="text" color="error" @click="confirmDelete(crit)"></v-btn>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- CREATE CRITERIA SET DIALOG -->
    <v-dialog v-model="setDialog" max-width="560">
      <v-card class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-toolbar-title class="font-weight-bold text-subtitle-1">{{ $t('gpms.criteria.newSetDialogTitle') }}</v-toolbar-title>
        </v-toolbar>
        <v-card-text class="pa-6">
          <v-text-field
            v-model="newSetName"
            :label="$t('gpms.criteria.setNameArLabel')"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          ></v-text-field>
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
        </v-card-text>
        <v-divider></v-divider>
        <v-card-actions class="pa-4 d-flex justify-end ga-2">
          <v-btn variant="plain" @click="setDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn color="primary" variant="flat" class="font-weight-bold px-6" :loading="saving" @click="createNewSet">
            {{ $t('gpms.criteria.createSetBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- CREATE / EDIT CRITERION DIALOG -->
    <v-dialog v-model="formDialog" max-width="600">
      <v-card class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-icon class="me-2">{{ isEditing ? 'mdi-pencil' : 'mdi-plus' }}</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ isEditing ? $t('gpms.criteria.editCriterionTitle') : $t('gpms.criteria.createCriterionTitle') }}
          </v-toolbar-title>
          <v-spacer></v-spacer>
          <v-btn icon="mdi-close" :aria-label="$t('gpms.common.close')" variant="text" @click="formDialog = false"></v-btn>
        </v-toolbar>

        <v-card-text class="pa-6">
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
            class="mb-3"
            rounded="lg"
          ></v-textarea>
        </v-card-text>

        <v-divider></v-divider>
        <v-card-actions class="pa-4 bg-surface d-flex justify-end ga-2">
          <v-btn variant="plain" @click="formDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn color="primary" variant="flat" class="font-weight-bold px-6" :loading="saving" @click="saveCriterion">
            {{ $t('gpms.criteria.saveCriterionBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- NOTIFICATION SNACKBAR -->
    <ConfirmDialog v-model="deleteDialog" type="delete" :message="$t('gpms.criteria.deleteConfirmMsg')" :confirmBtn="performDelete" />

    <v-snackbar v-model="snackbar.show" :color="snackbar.color" timeout="3500" location="bottom start">
      {{ snackbar.text }}
      <template v-slot:actions>
        <v-btn icon="mdi-close" :aria-label="$t('gpms.common.close')" variant="text" @click="snackbar.show = false"></v-btn>
      </template>
    </v-snackbar>
  </div>
</template>

<script>
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import GPMSWorkflowTimeline from "@/components/gpms/GPMSWorkflowTimeline.vue";
import { pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";
const { ConfirmDialog } = shared;

export default {
  components: { GPMSPageHeader, GPMSStatusBadge, GPMSWorkflowTimeline, ConfirmDialog },
  name: "EvaluationCriteriaRubricView",
  data() {
    return {
      loading: false,
      saving: false,
      criteriaSets: [],
      criteriaList: [],
      selectedSetId: null,
      setDialog: false,
      newSetName: "",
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
      },
      snackbar: { show: false, text: "", color: "success" },
      deleteDialog: false,
      deleteTarget: null,
      filterBranchId: null,
      filterTrackId: null,
      branchesList: [],
      tracksList: [],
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
    currentSetCriteria() {
      if (!this.selectedSetId) return this.criteriaList;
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
    // P1: label showing current scope of displayed sets
    currentScopeLabel() {
      if (this.filterBranchId && this.filterTrackId) return this.$t("gpms.criteria.filterBranch");
      if (this.filterBranchId) return this.$t("gpms.criteria.collegeBadge");
      if (this.filterTrackId) return this.$t("gpms.criteria.filterTrack");
      return this.$t("gpms.criteria.allColleges");
    },
  },
  mounted() {
    this.fetchData();
    this.fetchBranches();
    this.fetchTracks();
  },
  methods: {
    pickLocalized,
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
    async fetchData() {
      this.loading = true;
      try {
        const params = {};
        if (this.filterBranchId) params.branch_id = this.filterBranchId;
        if (this.filterTrackId) params.track_id = this.filterTrackId;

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
          const still = this.criteriaSets.find((s) => s.id === this.selectedSetId);
          if (!still) this.selectedSetId = this.criteriaSets[0].id;
        } else {
          this.selectedSetId = null;
        }
      } catch (err) {
        console.error("Error fetching criteria", err);
        this.showToast(this.$t("gpms.criteria.fetchError"), "error");
      } finally {
        this.loading = false;
      }
    },
    async createNewSet() {
      if (!this.newSetName) return;
      this.saving = true;
      try {
        const payload = {
          name_ar: this.newSetName,
          version: 1,
          is_published: false,
        };
        if (this.newSetBranchId) payload.fk_branch = this.newSetBranchId;
        if (this.newSetTrackId) payload.fk_track = this.newSetTrackId;

        const res = await shared.api.post("gpms/criteria-set/", payload);
        const created = res?.data?.data || res?.data;
        const scopeMsg = this.newSetBranchId ? this.$t("gpms.criteria.collegeScopeSuffix") : this.$t("gpms.criteria.generalScopeSuffix");
        this.showToast(this.$t("gpms.criteria.setCreatedSuccess", { scope: scopeMsg }), "success");
        this.setDialog = false;
        this.newSetName = "";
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
      this.isEditing = false;
      this.formData = {
        id: null,
        fk_set: this.selectedSetId,
        name_ar: "",
        name_en: "",
        weight: Math.max(0, 100 - this.totalWeight) || 25,
        order: this.currentSetCriteria.length + 1,
        description: "",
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
      };
      this.formDialog = true;
    },
    async saveCriterion() {
      if (!this.formData.name_ar || !this.formData.weight) {
        this.showToast(this.$t("gpms.criteria.criterionValidation"), "warning");
        return;
      }
      this.saving = true;
      try {
        if (this.isEditing) {
          await shared.api.patch(`gpms/selection-criterion/${this.formData.id}/`, this.formData);
          this.showToast(this.$t("gpms.criteria.criterionUpdated"), "success");
        } else {
          await shared.api.post("gpms/selection-criterion/", this.formData);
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
      this.snackbar.text = text;
      this.snackbar.color = color;
      this.snackbar.show = true;
    },
  },
};
</script>

<style scoped>
.criterion-card {
  transition: all 0.2s ease-in-out;
  }

.criterion-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 24px -8px rgba(0, 0, 0, 0.12) !important;
}
</style>
