<template>
  <div class="faq-accordion-view gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.faq.title')"
      :description="$t('gpms.faq.description')"
      icon="mdi-help-box-multiple-outline"
      show-refresh
      :loading="loading"
      @refresh="fetchAll"
    >
      <template #actions>
        <v-btn
          v-if="canAddFaq"
          color="primary"
          variant="flat"
          prepend-icon="mdi-plus"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          @click="openCreateDialog"
        >
          {{ $t('gpms.faq.addFaqBtn') }}
        </v-btn>
      </template>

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

      <div v-if="categories.length" class="d-flex flex-wrap ga-2 mt-3" role="group" :aria-label="$t('gpms.faq.categoryFilter')">
        <v-chip
          :variant="selectedCategory === 'all' ? 'flat' : 'outlined'"
          :color="selectedCategory === 'all' ? 'primary' : undefined"
          size="small"
          @click="selectedCategory = 'all'"
        >
          {{ $t('gpms.common.all') }}
        </v-chip>
        <v-chip
          v-for="cat in categories"
          :key="cat.id"
          :variant="selectedCategory === cat.id ? 'flat' : 'outlined'"
          :color="selectedCategory === cat.id ? 'primary' : undefined"
          size="small"
          @click="selectedCategory = cat.id"
        >
          {{ pickLocalized(cat, 'name', $i18n.locale) }}
        </v-chip>
      </div>
    </GPMSPageHeader>

    <!-- Error State (fetch failed — never shown as an empty list) -->
    <GPMSErrorState
      v-if="loadError"
      :message="loadError"
      :loading="loading"
      class="mb-4"
      @retry="fetchAll"
    />

    <!-- Loading Skeleton -->
    <v-row v-else-if="loading && faqs.length === 0">
      <v-col cols="12" v-for="i in 5" :key="i">
        <v-skeleton-loader type="list-item-two-line" class="rounded-lg border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <!-- Empty State -->
    <v-card v-else-if="filteredFaqs.length === 0" class="gpms-card pa-10 text-center" elevation="0">
      <v-avatar color="surface-variant" size="72" class="mb-3">
        <v-icon size="36" color="primary">mdi-help-circle-outline</v-icon>
      </v-avatar>
      <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.faq.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.faq.emptySubtitle') }}</p>
    </v-card>

    <!-- FAQ EXPANSION PANELS (Accessible native Vuetify accordion) -->
    <v-expansion-panels v-else variant="accordion" class="faq-panels">
      <v-expansion-panel
        v-for="faq in filteredFaqs"
        :key="faq.id"
        elevation="0"
        class="faq-panel mb-2 border rounded-lg overflow-hidden"
      >
        <v-expansion-panel-title class="pa-4">
          <div class="d-flex align-center ga-3 w-100 min-w-0">
            <v-avatar color="primary" variant="tonal" size="34" rounded="lg" class="flex-shrink-0">
              <v-icon color="primary" size="18">mdi-frequently-asked-questions</v-icon>
            </v-avatar>
            <div class="flex-grow-1 min-w-0">
              <div class="font-weight-bold text-body-1 text-on-surface">
                {{ pickLocalized(faq, 'question', $i18n.locale) }}
              </div>
              <div v-if="categoryLabel(faq)" class="text-caption text-medium-emphasis">{{ categoryLabel(faq) }}</div>
            </div>
            <v-chip size="x-small" :color="faq.is_published ? 'success' : 'secondary'" variant="tonal" label class="font-weight-bold me-2 flex-shrink-0">
              {{ faq.is_published ? $t('gpms.common.published') : $t('gpms.common.draft') }}
            </v-chip>
          </div>
        </v-expansion-panel-title>

        <v-expansion-panel-text class="pa-4 bg-surface text-body-2 text-medium-emphasis border-t">
          <div class="line-height-relaxed text-on-surface" :class="{ 'mb-3': canEditFaq || canDeleteFaq }">
            {{ pickLocalized(faq, 'answer', $i18n.locale) }}
          </div>

          <template v-if="canEditFaq || canDeleteFaq">
            <v-divider class="my-2" />
            <div class="d-flex align-center justify-space-between pt-1">
              <span class="text-caption text-medium-emphasis">{{ $t('gpms.common.orderLabel') }}: {{ faq.order || 1 }}</span>
              <div class="d-flex align-center ga-1">
                <v-btn
                  v-if="canEditFaq"
                  icon="mdi-pencil-outline"
                  :aria-label="$t('gpms.common.edit')"
                  size="small"
                  variant="text"
                  color="primary"
                  @click="openEditDialog(faq)"
                />
                <v-btn
                  v-if="canDeleteFaq"
                  icon="mdi-delete-outline"
                  :aria-label="$t('gpms.common.delete')"
                  size="small"
                  variant="text"
                  color="error"
                  @click="confirmDelete(faq)"
                />
              </div>
            </div>
          </template>
        </v-expansion-panel-text>
      </v-expansion-panel>
    </v-expansion-panels>

    <!-- CREATE / EDIT FAQ DIALOG (OpenSoft Core CustomDialog — VQA-016) -->
    <custom-dialog
      v-model="formDialog"
      :title="isEditing ? $t('gpms.faq.editDialogTitle') : $t('gpms.faq.createDialogTitle')"
      width="640"
      height="auto"
    >
      <v-select
        v-model="formData.fk_category"
        :items="categories"
        :item-title="(item) => pickLocalized(item, 'name', $i18n.locale)"
        item-value="id"
        :label="$t('gpms.faq.categoryLabel')"
        :placeholder="$t('gpms.faq.categoryPlaceholder')"
        :no-data-text="$t('gpms.faq.noCategories')"
        variant="outlined"
        density="compact"
        class="mb-3"
        rounded="lg"
      ></v-select>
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

      <template #actions>
        <v-btn variant="text" @click="formDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="saving" @click="saveFAQ">
          {{ $t('gpms.faq.saveFaqBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- Core Global ConfirmDialog -->
    <ConfirmDialog
      v-model="deleteDialog"
      type="delete"
      :message="$t('gpms.faq.deleteConfirmMsg')"
      :confirmBtn="performDelete"
    />
  </div>
</template>

<script>
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import { notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

const emptyForm = () => ({
  id: null,
  fk_category: null,
  question_ar: "",
  question_en: "",
  answer_ar: "",
  answer_en: "",
  order: 1,
  is_published: true,
});

export default {
  components: { GPMSPageHeader, GPMSErrorState },
  name: "FAQAccordionView",
  data() {
    return {
      loading: false,
      saving: false,
      loadError: "",
      faqs: [],
      categories: [],
      selectedCategory: "all",
      searchQuery: "",
      formDialog: false,
      isEditing: false,
      formData: emptyForm(),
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
      let list = this.faqs;
      if (this.selectedCategory !== "all") {
        list = list.filter((f) => f.fk_category === this.selectedCategory);
      }
      if (!this.searchQuery) return list;
      const q = this.searchQuery.toLowerCase();
      return list.filter(
        (f) =>
          (f.question_ar && f.question_ar.toLowerCase().includes(q)) ||
          (f.question_en && f.question_en.toLowerCase().includes(q)) ||
          (f.answer_ar && f.answer_ar.toLowerCase().includes(q)) ||
          (f.answer_en && f.answer_en.toLowerCase().includes(q))
      );
    },
  },
  mounted() {
    this.fetchAll();
  },
  methods: {
    pickLocalized,
    extractList(res) {
      const items = res?.data?.data || res?.data?.results || res?.data || [];
      return Array.isArray(items) ? items : [];
    },
    categoryLabel(faq) {
      const cat = this.categories.find((c) => c.id === faq.fk_category);
      if (cat) return pickLocalized(cat, "name", this.$i18n.locale);
      return faq.category_name || "";
    },
    async fetchAll() {
      this.loading = true;
      this.loadError = "";
      try {
        const [faqRes, catRes] = await Promise.all([
          shared.api.get("gpms/faq/"),
          shared.api.get("gpms/faq-category/").catch(() => null),
        ]);
        this.faqs = this.extractList(faqRes);
        const fetchedCats = catRes ? this.extractList(catRes) : [];
        if (fetchedCats.length) {
          this.categories = fetchedCats;
        } else {
          // Fallback: derive unique categories from FAQ items if user lacks direct faq-category list permission
          const seen = new Map();
          for (const f of this.faqs) {
            if (f.fk_category && !seen.has(f.fk_category)) {
              seen.set(f.fk_category, {
                id: f.fk_category,
                name_ar: f.category_name || `#${f.fk_category}`,
                name_en: f.category_name || `#${f.fk_category}`,
              });
            }
          }
          this.categories = Array.from(seen.values());
        }
        if (this.selectedCategory !== "all" && !this.categories.some((c) => c.id === this.selectedCategory)) {
          this.selectedCategory = "all";
        }
      } catch (err) {
        console.error("Error fetching FAQs", err);
        this.loadError = err?.response?.data?.message || this.$t("gpms.faq.fetchError");
      } finally {
        this.loading = false;
      }
    },
    openCreateDialog() {
      this.isEditing = false;
      this.formData = {
        ...emptyForm(),
        fk_category: this.selectedCategory !== "all" ? this.selectedCategory : null,
        order: this.faqs.length + 1,
      };
      this.formDialog = true;
    },
    openEditDialog(faq) {
      this.isEditing = true;
      this.formData = {
        id: faq.id,
        fk_category: faq.fk_category ?? null,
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
      if (!this.formData.fk_category) {
        this.showToast(this.$t("gpms.faq.validationCategory"), "warning");
        return;
      }
      if (!this.formData.question_ar || !this.formData.answer_ar) {
        this.showToast(this.$t("gpms.faq.validationRequired"), "warning");
        return;
      }
      this.saving = true;
      try {
        // eslint-disable-next-line no-unused-vars
        const { id, ...payload } = this.formData;
        if (this.isEditing) {
          await shared.api.patch(`gpms/faq/${id}/`, payload);
          this.showToast(this.$t("gpms.faq.updatedSuccess"), "success");
        } else {
          await shared.api.post("gpms/faq/", payload);
          this.showToast(this.$t("gpms.faq.createdSuccess"), "success");
        }
        this.formDialog = false;
        await this.fetchAll();
      } catch (err) {
        console.error("Error saving FAQ", err);
        this.showToast(err?.response?.data?.message || this.$t("gpms.faq.saveError"), "error");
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
        await this.fetchAll();
      } catch (err) {
        this.showToast(this.$t("gpms.faq.deleteError"), "error");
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

.line-height-relaxed {
  line-height: 1.75;
}

.faq-panel {
  border-color: var(--color-border, rgba(var(--v-border-color), 0.12));
}
</style>
