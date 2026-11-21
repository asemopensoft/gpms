<template>
  <div class="faq-accordion-view pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- Header -->
    <GPMSPageHeader
      :title="$t('gpms.faq.title')"
      :description="$t('gpms.faq.description')"
      icon="mdi-help-box-multiple-outline"
    >
      <template #actions>
        <v-btn v-if="canAddFaq" color="primary" prepend-icon="mdi-plus" rounded="lg" class="font-weight-bold" @click="openCreateDialog">
          {{ $t('gpms.faq.addFaqBtn') }}
        </v-btn>
        <v-btn icon="mdi-refresh" :aria-label="$t('gpms.common.refreshData')" variant="tonal" rounded="lg" :loading="loading" @click="fetchFAQs"></v-btn>
      </template>
      <!-- Live Search Bar -->
      <v-divider class="my-4"></v-divider>
      <v-text-field
        v-model="searchQuery"
        prepend-inner-icon="mdi-magnify"
        :label="$t('gpms.faq.searchPlaceholder')"
        variant="outlined"
        density="compact"
        hide-details
        clearable
        rounded="lg"
      ></v-text-field>
    </GPMSPageHeader>

    <!-- Loading Skeleton -->
    <v-row v-if="loading && faqs.length === 0">
      <v-col cols="12" v-for="i in 5" :key="i">
        <v-skeleton-loader type="list-item-two-line" class="rounded-xl border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <!-- Empty State -->
    <v-card v-else-if="filteredFaqs.length === 0" class="pa-12 text-center rounded-xl border bg-surface">
      <v-avatar color="surface-variant" size="80" class="mb-4">
        <v-icon size="40" color="primary">mdi-help-circle-outline</v-icon>
      </v-avatar>
      <h3 class="text-h6 font-weight-bold mb-2">{{ $t('gpms.faq.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis">{{ $t('gpms.faq.emptySubtitle') }}</p>
    </v-card>

    <!-- FAQ EXPANSION PANELS (ACCORDION) -->
    <v-expansion-panels v-else variant="popout" class="faq-panels">
      <v-expansion-panel
        v-for="faq in filteredFaqs"
        :key="faq.id"
        class="rounded-xl mb-3 border elevation-1"
      >
        <v-expansion-panel-title class="pa-4">
          <div class="d-flex align-center ga-3 w-100">
            <v-avatar color="surface-variant" size="36">
              <v-icon color="primary" size="20">mdi-frequently-asked-questions</v-icon>
            </v-avatar>
            <div class="font-weight-black text-body-1 text-on-surface flex-grow-1">
              {{ pickLocalized(faq, 'question', $i18n.locale) }}
            </div>
            <v-chip size="x-small" :color="faq.is_published ? 'success' : 'grey'" variant="flat" class="font-weight-bold me-2">
              {{ faq.is_published ? $t('gpms.common.published') : $t('gpms.common.draft') }}
            </v-chip>
          </div>
        </v-expansion-panel-title>

        <v-expansion-panel-text class="pa-5 bg-surface-variant text-body-2 text-on-surface-variant border-t">
          <div class="mb-4 line-height-relaxed">
            {{ pickLocalized(faq, 'answer', $i18n.locale) }}
          </div>

          <v-divider class="my-2"></v-divider>
          <div class="d-flex align-center justify-space-between pt-1">
            <span class="text-caption text-medium-emphasis">{{ $t('gpms.common.orderLabel') }}: {{ faq.order || 1 }}</span>
            <div class="d-flex align-center ga-1">
              <v-btn v-if="canEditFaq" icon="mdi-pencil-outline" :aria-label="$t('gpms.common.edit')" size="small" variant="text" color="primary" @click="openEditDialog(faq)"></v-btn>
              <v-btn v-if="canDeleteFaq" icon="mdi-delete-outline" :aria-label="$t('gpms.common.delete')" size="small" variant="text" color="error" @click="confirmDelete(faq)"></v-btn>
            </div>
          </div>
        </v-expansion-panel-text>
      </v-expansion-panel>
    </v-expansion-panels>

    <!-- CREATE / EDIT FAQ DIALOG -->
    <v-dialog v-model="formDialog" max-width="650">
      <v-card class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-icon class="me-2">{{ isEditing ? 'mdi-pencil' : 'mdi-plus' }}</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ isEditing ? $t('gpms.faq.editDialogTitle') : $t('gpms.faq.createDialogTitle') }}
          </v-toolbar-title>
          <v-spacer></v-spacer>
          <v-btn icon="mdi-close" :aria-label="$t('gpms.common.close')" variant="text" @click="formDialog = false"></v-btn>
        </v-toolbar>

        <v-card-text class="pa-6">
          <v-text-field
            v-model="formData.question_ar"
            :label="$t('gpms.faq.questionArLabel')"
            variant="outlined"
            density="compact"
            class="mb-3"
            rounded="lg"
          ></v-text-field>

          <v-text-field
            v-model="formData.question_en"
            :label="$t('gpms.faq.questionEnLabel')"
            variant="outlined"
            density="compact"
            class="mb-3"
            rounded="lg"
          ></v-text-field>

          <v-textarea
            v-model="formData.answer_ar"
            :label="$t('gpms.faq.answerArLabel')"
            variant="outlined"
            density="compact"
            rows="3"
            class="mb-3"
            rounded="lg"
          ></v-textarea>

          <v-textarea
            v-model="formData.answer_en"
            :label="$t('gpms.faq.answerEnLabel')"
            variant="outlined"
            density="compact"
            rows="3"
            class="mb-3"
            rounded="lg"
          ></v-textarea>

          <v-text-field
            v-model.number="formData.order"
            :label="$t('gpms.faq.displayOrderLabel')"
            type="number"
            variant="outlined"
            density="compact"
            class="mb-3"
            rounded="lg"
          ></v-text-field>

          <v-checkbox
            v-model="formData.is_published"
            :label="$t('gpms.faq.publishCheckbox')"
            color="primary"
            hide-details
          ></v-checkbox>
        </v-card-text>

        <v-divider></v-divider>
        <v-card-actions class="pa-4 bg-surface d-flex justify-end ga-2">
          <v-btn variant="plain" @click="formDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn color="primary" variant="flat" class="font-weight-bold px-6" :loading="saving" @click="saveFAQ">
            {{ $t('gpms.faq.saveFaqBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- NOTIFICATION SNACKBAR -->
    <ConfirmDialog v-model="deleteDialog" type="delete" :message="$t('gpms.faq.deleteConfirmMsg')" :confirmBtn="performDelete" />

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
  name: "FAQAccordionView",
  data() {
    return {
      loading: false,
      saving: false,
      faqs: [],
      searchQuery: "",
      formDialog: false,
      isEditing: false,
      formData: {
        id: null,
        question_ar: "",
        question_en: "",
        answer_ar: "",
        answer_en: "",
        order: 1,
        is_published: true,
      },
      snackbar: { show: false, text: "", color: "success" },
      deleteDialog: false,
      deleteTarget: null,
    };
  },
  computed: {
    canAddFaq() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("add", "gpms-faqs") : false;
    },
    canEditFaq() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("edit", "gpms-faqs") : false;
    },
    canDeleteFaq() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("delete", "gpms-faqs") : false;
    },
    filteredFaqs() {
      if (!this.searchQuery) return this.faqs;
      const q = this.searchQuery.toLowerCase();
      return this.faqs.filter(
        (f) =>
          (f.question_ar && f.question_ar.toLowerCase().includes(q)) ||
          (f.question_en && f.question_en.toLowerCase().includes(q)) ||
          (f.answer_ar && f.answer_ar.toLowerCase().includes(q)) ||
          (f.answer_en && f.answer_en.toLowerCase().includes(q))
      );
    },
  },
  mounted() {
    this.fetchFAQs();
  },
  methods: {
    pickLocalized,
    async fetchFAQs() {
      this.loading = true;
      try {
        const res = await shared.api.get("gpms/faq/");
        const items = res?.data?.data || res?.data?.results || res?.data || [];
        this.faqs = Array.isArray(items) ? items : [];
      } catch (err) {
        console.error("Error fetching FAQs", err);
        this.showToast(this.$t("gpms.faq.fetchError"), "error");
      } finally {
        this.loading = false;
      }
    },
    openCreateDialog() {
      this.isEditing = false;
      this.formData = {
        id: null,
        question_ar: "",
        question_en: "",
        answer_ar: "",
        answer_en: "",
        order: this.faqs.length + 1,
        is_published: true,
      };
      this.formDialog = true;
    },
    openEditDialog(faq) {
      this.isEditing = true;
      this.formData = {
        id: faq.id,
        question_ar: faq.question_ar,
        question_en: faq.question_en || "",
        answer_ar: faq.answer_ar,
        answer_en: faq.answer_en || "",
        order: faq.order || 1,
        is_published: !!faq.is_published,
      };
      this.formDialog = true;
    },
    async saveFAQ() {
      if (!this.formData.question_ar || !this.formData.answer_ar) {
        this.showToast(this.$t("gpms.faq.validationRequired"), "warning");
        return;
      }
      this.saving = true;
      try {
        if (this.isEditing) {
          await shared.api.patch(`gpms/faq/${this.formData.id}/`, this.formData);
          this.showToast(this.$t("gpms.faq.updatedSuccess"), "success");
        } else {
          await shared.api.post("gpms/faq/", this.formData);
          this.showToast(this.$t("gpms.faq.createdSuccess"), "success");
        }
        this.formDialog = false;
        await this.fetchFAQs();
      } catch (err) {
        console.error("Error saving FAQ", err);
        this.showToast(this.$t("gpms.faq.saveError"), "error");
      } finally {
        this.saving = false;
      }
    },
    confirmDelete(faq) {
      this.deleteTarget = faq;
      this.deleteDialog = true;
    },
    async performDelete() {
      const faq = this.deleteTarget;
      if (!faq) return;
      try {
        await shared.api.delete(`gpms/faq/${faq.id}/`);
        this.showToast(this.$t("gpms.faq.deletedSuccess"), "info");
        await this.fetchFAQs();
      } catch (err) {
        this.showToast(this.$t("gpms.faq.deleteError"), "error");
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
.line-height-relaxed {
  line-height: 1.8;
}
</style>

