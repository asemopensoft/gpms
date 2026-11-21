<template>
  <div class="academic-journey-stepper pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- Header Card -->
    <GPMSPageHeader
      :title="$t('gpms.journey.title')"
      :description="$t('gpms.journey.description')"
      icon="mdi-map-marker-path"
    >
      <template #actions>
        <v-btn v-if="canAddStep" color="primary" prepend-icon="mdi-plus" rounded="lg" class="font-weight-bold" @click="openCreateDialog">
          {{ $t('gpms.journey.addStepBtn') }}
        </v-btn>
        <v-btn icon="mdi-refresh" :aria-label="$t('gpms.common.refreshData')" variant="tonal" rounded="lg" :loading="loading" @click="fetchSteps"></v-btn>
      </template>
    </GPMSPageHeader>

    <!-- Loading Skeleton -->
    <v-row v-if="loading && steps.length === 0">
      <v-col cols="12" v-for="i in 4" :key="i">
        <v-skeleton-loader type="article" class="rounded-xl border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <!-- Visual Interactive Timeline -->
    <div v-else class="timeline-container px-2 px-md-8">
      <v-timeline align="start" side="end" line-color="surface-variant" line-thickness="3">
        <v-timeline-item
          v-for="(step, idx) in sortedSteps"
          :key="step.id"
          :dot-color="step.is_published ? 'primary' : 'grey'"
          size="large"
          fill-dot
        >
          <template v-slot:icon>
            <span class="text-subtitle-2 font-weight-black text-white">{{ step.order || (idx + 1) }}</span>
          </template>

          <v-card class="step-card rounded-xl border elevation-1 mb-6 pa-5 bg-surface" hover>
            <div class="d-flex flex-column flex-md-row align-md-center justify-space-between ga-3 mb-3">
              <div class="d-flex align-center ga-3">
                <v-avatar color="surface-variant" rounded="lg" size="40">
                  <v-icon color="primary" size="22">{{ step.icon || 'mdi-flag-checkered' }}</v-icon>
                </v-avatar>
                <div>
                  <h3 class="text-h6 font-weight-black text-on-surface mb-0">{{ pickLocalized(step, 'title', $i18n.locale) }}</h3>
                  <span class="text-caption font-mono text-medium-emphasis" v-if="step.title_en && $i18n.locale === 'ar'">{{ step.title_en }}</span>
                </div>
              </div>

              <div class="d-flex align-center ga-2">
                <v-chip size="small" color="primary" variant="tonal" class="font-weight-bold">
                  <v-icon start size="14">mdi-clock-outline</v-icon>
                  {{ step.duration || $t('gpms.journey.defaultDuration') }}
                </v-chip>
                <v-chip size="small" :color="step.is_published ? 'success' : 'grey'" variant="flat" class="font-weight-bold">
                  {{ step.is_published ? $t('gpms.journey.publishedBadge') : $t('gpms.common.draft') }}
                </v-chip>
              </div>
            </div>

            <!-- Short Description -->
            <p class="text-body-2 text-on-surface-variant mb-3">
              {{ step.short_description || $t('gpms.journey.noShortDesc') }}
            </p>

            <!-- Detailed Explanation (Collapsible/Preview) -->
            <div v-if="step.detailed_explanation" class="pa-3 rounded-lg bg-surface-variant border mb-3 text-caption text-on-surface-variant">
              <strong>{{ $t('gpms.journey.proceduralDetails') }}</strong> {{ step.detailed_explanation }}
            </div>

            <!-- Tips & Advice -->
            <div v-if="step.tips" class="pa-3 rounded-lg bg-surface-variant d-flex align-center ga-2 text-caption text-warning mb-3">
              <v-icon size="18" color="warning">mdi-lightbulb-on</v-icon>
              <span><strong>{{ $t('gpms.journey.studentTips') }}</strong> {{ step.tips }}</span>
            </div>

            <v-divider class="my-3"></v-divider>

            <!-- Actions Footer -->
            <div class="d-flex align-center justify-space-between">
              <span class="text-caption text-medium-emphasis">{{ $t('gpms.journey.orderInPath', { order: step.order || (idx + 1) }) }}</span>
              <div class="d-flex align-center ga-1">
                <v-btn v-if="canEditStep" icon="mdi-pencil-outline" :aria-label="$t('gpms.common.edit')" size="small" variant="text" color="primary" @click="openEditDialog(step)"></v-btn>
                <v-btn v-if="canDeleteStep" icon="mdi-delete-outline" :aria-label="$t('gpms.common.delete')" size="small" variant="text" color="error" @click="confirmDelete(step)"></v-btn>
              </div>
            </div>
          </v-card>
        </v-timeline-item>
      </v-timeline>
    </div>

    <!-- CREATE / EDIT STEP DIALOG -->
    <v-dialog v-model="formDialog" max-width="650">
      <v-card class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-icon class="me-2">{{ isEditing ? 'mdi-pencil' : 'mdi-plus' }}</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ isEditing ? $t('gpms.journey.editDialogTitle') : $t('gpms.journey.createDialogTitle') }}
          </v-toolbar-title>
          <v-spacer></v-spacer>
          <v-btn icon="mdi-close" :aria-label="$t('gpms.common.close')" variant="text" @click="formDialog = false"></v-btn>
        </v-toolbar>

        <v-card-text class="pa-6">
          <v-row dense>
            <v-col cols="12" sm="8">
              <v-text-field
                v-model="formData.title_ar"
                :label="$t('gpms.journey.titleArLabel')"
                variant="outlined"
                density="compact"
                class="mb-3"
                rounded="lg"
              ></v-text-field>
            </v-col>
            <v-col cols="12" sm="4">
              <v-text-field
                v-model.number="formData.order"
                :label="$t('gpms.journey.orderInputLabel')"
                type="number"
                variant="outlined"
                density="compact"
                class="mb-3"
                rounded="lg"
              ></v-text-field>
            </v-col>
          </v-row>

          <v-text-field
            v-model="formData.title_en"
            :label="$t('gpms.journey.titleEnLabel')"
            variant="outlined"
            density="compact"
            class="mb-3"
            rounded="lg"
          ></v-text-field>

          <v-row dense>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="formData.duration"
                :label="$t('gpms.journey.durationInputLabel')"
                variant="outlined"
                density="compact"
                class="mb-3"
                rounded="lg"
              ></v-text-field>
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="formData.icon"
                :label="$t('gpms.journey.iconInputLabel')"
                variant="outlined"
                density="compact"
                class="mb-3"
                rounded="lg"
              ></v-text-field>
            </v-col>
          </v-row>

          <v-textarea
            v-model="formData.short_description"
            :label="$t('gpms.journey.shortDescInputLabel')"
            variant="outlined"
            density="compact"
            rows="2"
            class="mb-3"
            rounded="lg"
          ></v-textarea>

          <v-textarea
            v-model="formData.detailed_explanation"
            :label="$t('gpms.journey.detailedInputLabel')"
            variant="outlined"
            density="compact"
            rows="3"
            class="mb-3"
            rounded="lg"
          ></v-textarea>

          <v-textarea
            v-model="formData.tips"
            :label="$t('gpms.journey.tipsInputLabel')"
            variant="outlined"
            density="compact"
            rows="2"
            class="mb-3"
            rounded="lg"
          ></v-textarea>

          <v-checkbox
            v-model="formData.is_published"
            :label="$t('gpms.journey.publishCheckbox')"
            color="primary"
            hide-details
          ></v-checkbox>
        </v-card-text>

        <v-divider></v-divider>
        <v-card-actions class="pa-4 bg-surface d-flex justify-end ga-2">
          <v-btn variant="plain" @click="formDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn color="primary" variant="flat" class="font-weight-bold px-6" :loading="saving" @click="saveStep">
            {{ $t('gpms.journey.saveStepBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- NOTIFICATION SNACKBAR -->
    <ConfirmDialog v-model="deleteDialog" type="delete" :message="$t('gpms.journey.deleteConfirmMsg')" :confirmBtn="performDelete" />

    <v-snackbar v-model="snackbar.show" :color="snackbar.color" timeout="3000" location="bottom start">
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
  name: "AcademicJourneyStepperView",
  data() {
    return {
      loading: false,
      saving: false,
      steps: [],
      formDialog: false,
      isEditing: false,
      formData: {
        id: null,
        title_ar: "",
        title_en: "",
        order: 1,
        duration: "",
        icon: "mdi-flag",
        short_description: "",
        detailed_explanation: "",
        tips: "",
        is_published: true,
      },
      snackbar: { show: false, text: "", color: "success" },
      deleteDialog: false,
      deleteTarget: null,
    };
  },
  computed: {
    canAddStep() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("add", "gpms-journey-steps") : false;
    },
    canEditStep() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("edit", "gpms-journey-steps") : false;
    },
    canDeleteStep() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("delete", "gpms-journey-steps") : false;
    },
    sortedSteps() {
      return [...this.steps].sort((a, b) => (a.order || 0) - (b.order || 0));
    },
  },
  mounted() {
    this.fetchSteps();
  },
  methods: {
    pickLocalized,
    async fetchSteps() {
      this.loading = true;
      try {
        const res = await shared.api.get("gpms/journey-step/");
        const items = res?.data?.data || res?.data?.results || res?.data || [];
        this.steps = Array.isArray(items) ? items : [];
      } catch (err) {
        console.error("Error fetching steps", err);
        this.showToast(this.$t("gpms.journey.fetchError"), "error");
      } finally {
        this.loading = false;
      }
    },
    openCreateDialog() {
      this.isEditing = false;
      this.formData = {
        id: null,
        title_ar: "",
        title_en: "",
        order: this.steps.length + 1,
        duration: this.$t("gpms.journey.defaultDuration"),
        icon: "mdi-school",
        short_description: "",
        detailed_explanation: "",
        tips: "",
        is_published: true,
      };
      this.formDialog = true;
    },
    openEditDialog(step) {
      this.isEditing = true;
      this.formData = {
        id: step.id,
        title_ar: step.title_ar,
        title_en: step.title_en || "",
        order: step.order || 1,
        duration: step.duration || this.$t("gpms.journey.defaultDuration"),
        icon: step.icon || "mdi-school",
        short_description: step.short_description || "",
        detailed_explanation: step.detailed_explanation || "",
        tips: step.tips || "",
        is_published: !!step.is_published,
      };
      this.formDialog = true;
    },
    async saveStep() {
      if (!this.formData.title_ar) {
        this.showToast(this.$t("gpms.journey.titleRequired"), "warning");
        return;
      }
      this.saving = true;
      try {
        if (this.isEditing) {
          await shared.api.patch(`gpms/journey-step/${this.formData.id}/`, this.formData);
          this.showToast(this.$t("gpms.journey.updatedSuccess"), "success");
        } else {
          await shared.api.post("gpms/journey-step/", this.formData);
          this.showToast(this.$t("gpms.journey.createdSuccess"), "success");
        }
        this.formDialog = false;
        await this.fetchSteps();
      } catch (err) {
        console.error("Error saving step", err);
        this.showToast(this.$t("gpms.journey.saveError"), "error");
      } finally {
        this.saving = false;
      }
    },
    confirmDelete(step) {
      this.deleteTarget = step;
      this.deleteDialog = true;
    },
    async performDelete() {
      const step = this.deleteTarget;
      if (!step) return;
      try {
        await shared.api.delete(`gpms/journey-step/${step.id}/`);
        this.showToast(this.$t("gpms.journey.deletedSuccess"), "info");
        await this.fetchSteps();
      } catch (err) {
        this.showToast(this.$t("gpms.journey.deleteError"), "error");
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
.step-card {
  transition: all 0.2s ease-in-out;
  }

.step-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 24px -8px rgba(0, 0, 0, 0.12) !important;
}

.font-mono {
  font-family: monospace;
}
</style>

