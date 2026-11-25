<template>
  <div class="academic-journey-stepper gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.journey.title')"
      :description="$t('gpms.journey.description')"
      icon="mdi-map-marker-path"
      show-refresh
      :loading="loading"
      @refresh="fetchSteps"
    >
      <template #actions>
        <v-btn
          v-if="canAddStep"
          color="primary"
          variant="flat"
          prepend-icon="mdi-plus"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          @click="openCreateDialog"
        >
          {{ $t('gpms.journey.addStepBtn') }}
        </v-btn>
      </template>
    </GPMSPageHeader>

    <!-- Error (never masked as an empty list) -->
    <GPMSErrorState
      v-if="loadError"
      :title="$t('gpms.journey.fetchError')"
      :loading="loading"
      @retry="fetchSteps"
    />

    <!-- Loading Skeleton -->
    <v-row v-else-if="loading && steps.length === 0">
      <v-col cols="12" v-for="i in 4" :key="i">
        <v-skeleton-loader type="article" class="rounded-lg border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <!-- Empty State -->
    <v-card v-else-if="sortedSteps.length === 0" class="gpms-card pa-10 text-center" elevation="0">
      <v-avatar color="surface-variant" size="72" class="mb-3">
        <v-icon size="36" color="primary">mdi-map-marker-path</v-icon>
      </v-avatar>
      <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.journey.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-4">{{ $t('gpms.journey.emptySubtitle') }}</p>
      <v-btn
        v-if="canAddStep"
        color="primary"
        variant="flat"
        prepend-icon="mdi-plus"
        rounded="lg"
        class="font-weight-bold"
        @click="openCreateDialog"
      >
        {{ $t('gpms.journey.addStepBtn') }}
      </v-btn>
    </v-card>

    <!-- Visual Interactive Timeline -->
    <div v-else class="timeline-container">
      <v-timeline align="start" side="end" line-color="surface-variant" line-thickness="2" density="comfortable">
        <v-timeline-item
          v-for="(step, idx) in sortedSteps"
          :key="step.id"
          :dot-color="step.is_published ? 'primary' : 'secondary'"
          size="default"
          fill-dot
          width="100%"
        >
          <template v-slot:icon>
            <span class="text-caption font-weight-black text-white">{{ step.order || (idx + 1) }}</span>
          </template>

          <v-card class="step-card gpms-card mb-4 pa-4 pa-md-5 w-100" elevation="0">
            <div class="gpms-card-header mb-3">
              <div class="d-flex align-center ga-3 min-w-0">
                <v-avatar color="primary" variant="tonal" rounded="lg" size="38" class="flex-shrink-0">
                  <v-icon color="primary" size="20">{{ step.icon || 'mdi-flag-checkered' }}</v-icon>
                </v-avatar>
                <div class="min-w-0">
                  <h3 class="text-subtitle-1 font-weight-bold text-on-surface mb-0">
                    {{ pickLocalized(step, 'title', $i18n.locale) }}
                  </h3>
                </div>
              </div>

              <div class="d-flex flex-wrap align-center ga-2">
                <v-chip size="small" color="primary" variant="tonal" label class="font-weight-bold">
                  <v-icon start size="14">mdi-clock-outline</v-icon>
                  {{ step.duration || $t('gpms.journey.defaultDuration') }}
                </v-chip>
                <v-chip size="small" :color="step.is_published ? 'success' : 'secondary'" variant="tonal" label class="font-weight-bold">
                  {{ step.is_published ? $t('gpms.journey.publishedBadge') : $t('gpms.common.draft') }}
                </v-chip>
                <v-chip v-if="outputTypeLabel(step)" size="small" color="info" variant="tonal" label class="font-weight-bold">
                  <v-icon start size="14">mdi-shape-outline</v-icon>
                  {{ outputTypeLabel(step) }}
                </v-chip>
              </div>
            </div>

            <!-- Short Description -->
            <p class="text-body-2 text-medium-emphasis mb-3">
              {{ step.short_description || $t('gpms.journey.noShortDesc') }}
            </p>

            <!-- Detailed Explanation -->
            <div v-if="step.detailed_explanation" class="gpms-inner-panel mb-3 text-body-2">
              <strong class="text-on-surface">{{ $t('gpms.journey.proceduralDetails') }}</strong>
              <span class="ms-1 text-medium-emphasis">{{ step.detailed_explanation }}</span>
            </div>

            <!-- Tips & Advice (VQA-008: cleanly parsed list, never raw JSON array) -->
            <div v-if="parseTips(step.tips).length" class="gpms-inner-panel gpms-tips-box mb-3">
              <div class="d-flex align-center ga-2 text-caption font-weight-bold text-warning">
                <v-icon size="16" color="warning">mdi-lightbulb-on-outline</v-icon>
                <span>{{ $t('gpms.journey.studentTips') }}</span>
              </div>
              <ul class="gpms-tips-list text-body-2 text-on-surface">
                <li v-for="(tip, tipIdx) in parseTips(step.tips)" :key="tipIdx">{{ tip }}</li>
              </ul>
            </div>

            <!-- Examples -->
            <div v-if="parseLines(step.examples).length" class="gpms-inner-panel mb-3">
              <div class="d-flex align-center ga-2 text-caption font-weight-bold text-primary">
                <v-icon size="16" color="primary">mdi-file-document-multiple-outline</v-icon>
                <span>{{ $t('gpms.journey.examplesTitle') }}</span>
              </div>
              <ul class="gpms-tips-list text-body-2 text-on-surface">
                <li v-for="(ex, exIdx) in parseLines(step.examples)" :key="exIdx">{{ ex }}</li>
              </ul>
            </div>

            <!-- Resource links -->
            <div v-if="parseLinks(step.resource_links).length" class="gpms-inner-panel mb-3">
              <div class="d-flex align-center ga-2 text-caption font-weight-bold text-primary">
                <v-icon size="16" color="primary">mdi-link-variant</v-icon>
                <span>{{ $t('gpms.journey.resourcesTitle') }}</span>
              </div>
              <ul class="gpms-tips-list text-body-2">
                <li v-for="(link, lIdx) in parseLinks(step.resource_links)" :key="lIdx" class="resource-link-item">
                  <a v-if="isSafeUrl(link.url)" :href="link.url" target="_blank" rel="noopener noreferrer">{{ link.title || link.url }}</a>
                  <span v-else class="text-on-surface">{{ link.title || link.url }}</span>
                </li>
              </ul>
            </div>

            <v-divider v-if="canEditStep || canDeleteStep" class="my-3" />

            <!-- Actions Footer -->
            <div class="d-flex align-center justify-space-between">
              <span class="text-caption text-medium-emphasis">
                {{ $t('gpms.journey.orderInPath', { order: step.order || (idx + 1) }) }}
              </span>
              <div v-if="canEditStep || canDeleteStep" class="d-flex align-center ga-1">
                <v-btn
                  v-if="canEditStep"
                  icon="mdi-pencil-outline"
                  :aria-label="$t('gpms.common.edit')"
                  size="small"
                  variant="text"
                  color="primary"
                  @click="openEditDialog(step)"
                />
                <v-btn
                  v-if="canDeleteStep"
                  icon="mdi-delete-outline"
                  :aria-label="$t('gpms.common.delete')"
                  size="small"
                  variant="text"
                  color="error"
                  @click="confirmDelete(step)"
                />
              </div>
            </div>
          </v-card>
        </v-timeline-item>
      </v-timeline>
    </div>

    <!-- CREATE / EDIT STEP DIALOG (OpenSoft Core CustomDialog — VQA-016) -->
    <custom-dialog
      v-model="formDialog"
      :title="isEditing ? $t('gpms.journey.editDialogTitle') : $t('gpms.journey.createDialogTitle')"
      width="660"
      height="auto"
    >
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
        v-model="formData.tipsText"
        :label="$t('gpms.journey.tipsInputLabel')"
        variant="outlined"
        density="compact"
        rows="3"
        class="mb-3"
        rounded="lg"
      ></v-textarea>

      <v-select
        v-model="formData.fk_output_type"
        :items="outputTypes"
        :item-title="(ot) => pickLocalized(ot, 'name', $i18n.locale)"
        item-value="id"
        :label="$t('gpms.journey.outputTypeLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        clearable
        class="mb-3"
        prepend-inner-icon="mdi-shape-outline"
        :hint="outputTypesError ? $t('gpms.journey.outputTypesLoadError') : $t('gpms.journey.outputTypeHint')"
        :error="outputTypesError"
        persistent-hint
      ></v-select>

      <v-textarea
        v-model="formData.examplesText"
        :label="$t('gpms.journey.examplesInputLabel')"
        :hint="$t('gpms.journey.examplesHint')"
        persistent-hint
        variant="outlined"
        density="compact"
        rows="3"
        class="mb-3"
        rounded="lg"
      ></v-textarea>

      <v-textarea
        v-model="formData.linksText"
        :label="$t('gpms.journey.linksInputLabel')"
        :hint="$t('gpms.journey.linksHint')"
        persistent-hint
        variant="outlined"
        density="compact"
        rows="3"
        class="mb-3"
        rounded="lg"
      ></v-textarea>

      <v-checkbox
        v-model="formData.is_published"
        :label="$t('gpms.journey.publishCheckbox')"
        color="primary"
        hide-details
      ></v-checkbox>

      <template #actions>
        <v-btn variant="text" @click="formDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="saving" @click="saveStep">
          {{ $t('gpms.journey.saveStepBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- Core Global ConfirmDialog -->
    <ConfirmDialog
      v-model="deleteDialog"
      type="delete"
      :message="$t('gpms.journey.deleteConfirmMsg')"
      :confirmBtn="performDelete"
    />
  </div>
</template>

<script>
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import { notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

const SAFE_URL_RE = /^https?:\/\//i;

export default {
  components: { GPMSErrorState, GPMSPageHeader },
  name: "AcademicJourneyStepperView",
  data() {
    return {
      loading: false,
      loadError: false,
      saving: false,
      steps: [],
      outputTypes: [],
      outputTypesError: false,
      formDialog: false,
      isEditing: false,
      formData: {
        id: null,
        fk_output_type: null,
        title_ar: "",
        title_en: "",
        order: 1,
        duration: "",
        icon: "mdi-flag",
        short_description: "",
        detailed_explanation: "",
        tipsText: "",
        examplesText: "",
        linksText: "",
        is_published: true,
      },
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
    this.fetchOutputTypes();
  },
  methods: {
    pickLocalized,
    isSafeUrl(url) {
      return SAFE_URL_RE.test(String(url || "").trim());
    },
    outputTypeLabel(step) {
      const match = this.outputTypes.find((ot) => ot.id === step.fk_output_type);
      return match ? pickLocalized(match, "name", this.$i18n.locale) : step.output_type_name;
    },
    /** examples is a JSON list of strings (same shape as tips). */
    parseLines(raw) {
      return this.parseTips(raw);
    },
    /** resource_links is a free JSON list: accepts [{title,url}] or plain URL strings. */
    parseLinks(raw) {
      if (!raw) return [];
      let list = raw;
      if (!Array.isArray(list)) {
        const str = String(list).trim();
        if (!str) return [];
        if (str.startsWith("[")) {
          try {
            const parsed = JSON.parse(str);
            if (Array.isArray(parsed)) list = parsed;
          } catch {
            // fallback to line split below
          }
        }
        if (!Array.isArray(list)) list = str.split(/\r?\n/);
      }
      return list
        .map((item) => {
          if (item && typeof item === "object") {
            return {
              title: String(item.title || item.title_ar || item.label || item.name || "").trim(),
              url: String(item.url || item.href || item.link || "").trim(),
            };
          }
          const line = String(item ?? "").trim();
          const sep = line.indexOf("|");
          if (sep > -1) return { title: line.slice(0, sep).trim(), url: line.slice(sep + 1).trim() };
          return { title: "", url: line };
        })
        .filter((l) => l.url);
    },
    linksToText(raw) {
      return this.parseLinks(raw)
        .map((l) => (l.title ? `${l.title} | ${l.url}` : l.url))
        .join("\n");
    },
    async fetchOutputTypes() {
      this.outputTypesError = false;
      try {
        const res = await shared.api.get("gpms/output-type/");
        const items = res?.data?.data || res?.data?.results || res?.data || [];
        this.outputTypes = Array.isArray(items) ? items : [];
      } catch (err) {
        console.error("Error fetching output types", err);
        this.outputTypes = [];
        this.outputTypesError = true;
      }
    },
    parseTips(rawTips) {
      if (!rawTips) return [];
      if (Array.isArray(rawTips)) {
        return rawTips.map((t) => String(t ?? "").trim()).filter(Boolean);
      }
      const str = String(rawTips).trim();
      if (!str) return [];
      if (str.startsWith("[")) {
        try {
          const parsed = JSON.parse(str);
          if (Array.isArray(parsed)) {
            return parsed.map((t) => String(t ?? "").trim()).filter(Boolean);
          }
        } catch {
          // fallback to line split
        }
      }
      return str
        .split(/\r?\n/)
        .map((line) => line.replace(/^[-•*]\s*/, "").trim())
        .filter(Boolean);
    },
    async fetchSteps() {
      this.loading = true;
      this.loadError = false;
      try {
        const res = await shared.api.get("gpms/journey-step/");
        const items = res?.data?.data || res?.data?.results || res?.data || [];
        this.steps = Array.isArray(items) ? items : [];
      } catch (err) {
        console.error("Error fetching steps", err);
        this.loadError = true;
      } finally {
        this.loading = false;
      }
    },
    openCreateDialog() {
      this.isEditing = false;
      this.formData = {
        id: null,
        fk_output_type: null,
        title_ar: "",
        title_en: "",
        order: this.steps.length + 1,
        duration: this.$t("gpms.journey.defaultDuration"),
        icon: "mdi-school",
        short_description: "",
        detailed_explanation: "",
        tipsText: "",
        examplesText: "",
        linksText: "",
        is_published: true,
      };
      this.formDialog = true;
    },
    openEditDialog(step) {
      this.isEditing = true;
      this.formData = {
        id: step.id,
        fk_output_type: step.fk_output_type ?? null,
        examplesText: this.parseLines(step.examples).join("\n"),
        linksText: this.linksToText(step.resource_links),
        title_ar: step.title_ar,
        title_en: step.title_en || "",
        order: step.order || 1,
        duration: step.duration || this.$t("gpms.journey.defaultDuration"),
        icon: step.icon || "mdi-school",
        short_description: step.short_description || "",
        detailed_explanation: step.detailed_explanation || "",
        tipsText: this.parseTips(step.tips).join("\n"),
        is_published: !!step.is_published,
      };
      this.formDialog = true;
    },
    async saveStep() {
      if (!this.formData.title_ar) {
        this.showToast(this.$t("gpms.journey.titleRequired"), "warning");
        return;
      }
      const resourceLinks = this.parseLinks(this.formData.linksText);
      if (resourceLinks.some((l) => !this.isSafeUrl(l.url))) {
        this.showToast(this.$t("gpms.journey.linkInvalid"), "warning");
        return;
      }
      this.saving = true;
      try {
        const payload = {
          fk_output_type: this.formData.fk_output_type || null,
          examples: this.parseLines(this.formData.examplesText),
          resource_links: resourceLinks,
          title_ar: this.formData.title_ar,
          title_en: this.formData.title_en,
          order: this.formData.order,
          duration: this.formData.duration,
          icon: this.formData.icon,
          short_description: this.formData.short_description,
          detailed_explanation: this.formData.detailed_explanation,
          tips: this.parseTips(this.formData.tipsText),
          is_published: this.formData.is_published,
        };
        if (this.isEditing) {
          await shared.api.patch(`gpms/journey-step/${this.formData.id}/`, payload);
          this.showToast(this.$t("gpms.journey.updatedSuccess"), "success");
        } else {
          await shared.api.post("gpms/journey-step/", payload);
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
      notifyToast(text, color);
    },
  },
};
</script>

<style scoped>
.min-w-0 {
  min-width: 0;
}

.timeline-container {
  max-width: 960px;
}

.timeline-container :deep(.v-timeline-item__body) {
  width: 100%;
  min-width: 0;
}

.resource-link-item a {
  overflow-wrap: anywhere;
  word-break: break-word;
  color: rgb(var(--v-theme-primary));
  text-decoration: underline;
}

.gpms-tips-box {
  background-color: rgba(var(--v-theme-warning), 0.06);
  border-color: rgba(var(--v-theme-warning), 0.24);
}
</style>
