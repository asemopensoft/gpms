<template>
  <div class="organization-tree-header mb-4" v-if="!dialog_info">
    <div
      class="d-flex flex-wrap align-center gap-4 bg-surface px-4 py-3 rounded-lg border"
    >
      <!-- Search Field -->
      <div
        v-if="!dialog && !dialog_info && items.length > 0"
        class="flex-grow-1"
        style="max-width: 350px"
      >
        <div class="sidebar-search-wrapper">
          <v-icon size="18" class="search-icon">mdi-magnify</v-icon>
          <input
            v-model="search"
            type="text"
            :placeholder="$i18n.locale == 'ar' ? 'ابحث هنا...' : 'Search here...'"
            class="sidebar-search-input"
          />
        </div>
      </div>

      <VSpacer />

      <!-- Create Button -->
      <custom-btn
        v-if="!dialog && !dialog_info && $perm('add', 'organizations') && isPlatFormSys"
        type="create"
        @click="
          (data_org.fk_organization = 0),
            (data_org.fk_parent_organization = 0),
            (data_org.company_level = 0),
            (dialog = true)
        "
      />

      <!-- General Actions -->
      <div
        v-if="!dialog && !dialog_info && $perm('restore', 'organizations')"
        class="d-flex align-center"
      >
        <table-general-actions
          :url="url"
          :headers="headersLog"
          print="print"
          :hasPrint="true"
          :hasLog="true"
          :hasRestore="isPlatFormSys"
          :getData="getData"
        />
      </div>

      <!-- Back Button -->
      <back-to v-if="dialog" @click="accept_cancel = true" />
    </div>
  </div>

  <organizationScreen
    v-if="dialog"
    v-model="dialog"
    :methodData="getData"
    :data_organization="data_org"
  />
  <organization-basic-data
    v-if="dialog_info"
    :id__organization="id__organization"
    @close="accept_cancel = true"
  />

  <VProgressLinear
    v-if="loading"
    indeterminate
    height="2"
    color="primary"
    class="mb-4 rounded"
  />

  <VCard
    id="print"
    v-if="!dialog && !dialog_info && items.length > 0"
    elevation="0"
    class="border rounded-lg"
  >
    <VTreeview
      v-model:actived="active"
      v-model:opened="open"
      :items="items.length > 0 ? items : []"
      item-title="name_ar"
      item-value="id"
      color="primary"
      activatable
      density="comfortable"
      indent-lines
      expand-icon="mdi-chevron-down"
      collapse-icon="mdi-chevron-left"
      class="premium-treeview bg-surface rounded-lg"
      :search="search"
    >
      <template #no-data>
        <VLabel
          class="ps-5"
          :text="$i18n.locale === 'ar' ? 'لا يوجد بيانات' : 'No data available'"
          width="100%"
        />
      </template>
      <template v-slot:prepend="{ item }">
        <VIcon
          :icon="getIcon(item.company_level)"
          color="primary"
          class="me-2"
          size="large"
        />
      </template>
      <template v-slot:title="{ item }">
        <VHover>
          <template v-slot:default="{ isHovering, props }">
            <div
              v-bind="props"
              class="d-flex align-center justify-space-between w-100 py-1"
            >
              <!-- Node Title -->
              <div class="d-flex align-center text-truncate pe-4">
                <span
                  class="text-truncate"
                  :class="{
                    'font-weight-bold text-primary text-subtitle-1': item.isHeader,
                    'font-weight-bold text-high-emphasis text-body-1':
                      !item.isHeader && item.company_level === 30,
                    'font-weight-medium text-high-emphasis text-body-1':
                      !item.isHeader && item.company_level !== 30,
                  }"
                  style="letter-spacing: 0.2px"
                  >{{ item.name_ar }}</span
                >

                <!-- Details Button (Moved Next to Text) -->
                <custom-btn
                  v-if="!item.isHeader"
                  v-show="isHovering"
                  icon="information-outline"
                  is-icon
                  size="small"
                  color="info"
                  variant="tonal"
                  class="rounded-pill ms-3 premium-info-btn"
                  @click.stop="(dialog_info = true), (id__organization = item.id)"
                  :label="$t('info')"
                />
                <!-- Other Hover Actions -->
                <div
                  class="tree-actions-container d-flex align-center gap-1 ms-1"
                  :class="{ 'actions-visible': isHovering }"
                  v-if="!item.isHeader"
                >
                  <custom-btn
                    v-if="
                      $perm('add', 'organizations') &&
                      item.company_level != 60 &&
                      isPlatFormSys
                    "
                    icon="plus"
                    isIcon
                    size="small"
                    color="success"
                    @click.stop="
                      (data_org.fk_organization = 0),
                        (data_org.fk_parent_organization = item.id ?? 0),
                        (data_org.company_level = item.company_level ?? 0),
                        (data_org.fk_country =
                          item?.fk_country ||
                          item?.fk_governorate__fk_country ||
                          item?.fk_directorate__fk_governorate__fk_country),
                        (data_org.fk_governorate =
                          item?.fk_governorate__fk_country ||
                          item?.fk_directorate__fk_governorate),
                        (data_org.fk_directorate =
                          item?.fk_directorate ||
                          item?.fk_directorate__fk_governorate__fk_country),
                        (data_org.fk_address__fk_region__fk_directorate__fk_governorate__fk_country =
                          item?.fk_address__fk_region__fk_directorate__fk_governorate__fk_country),
                        (data_org.fk_address__fk_region__fk_directorate__fk_governorate =
                          item?.fk_address__fk_region__fk_directorate__fk_governorate),
                        (data_org.fk_address__fk_region__fk_directorate =
                          item?.fk_address__fk_region__fk_directorate),
                        (data_org.fk_address__fk_region = item?.fk_address__fk_region),
                        (dialog = true)
                    "
                    variant="tonal"
                    class="rounded-pill premium-action-btn ms-1"
                    :label="$t('add')"
                  />

                  <custom-btn
                    v-if="$perm('edit', 'organizations') && isPlatFormSys"
                    icon="square-edit-outline"
                    isIcon
                    size="small"
                    color="warning"
                    @click.stop="
                      (data_org.fk_organization = item.id),
                        (data_org.fk_parent_organization =
                          item.fk_parent_organization ?? 0),
                        (data_org.company_level = item.company_level ?? 0),
                        (dialog = true)
                    "
                    variant="tonal"
                    class="rounded-pill premium-action-btn ms-1"
                    :label="$t('update')"
                  />

                  <custom-btn
                    v-if="$perm('delete', 'organizations') && isPlatFormSys"
                    icon="trash-can-outline"
                    isIcon
                    size="small"
                    color="error"
                    @click.stop="(delete_dialog = true), (id__organization = item.id)"
                    variant="tonal"
                    class="rounded-pill premium-action-btn ms-1"
                    :label="$t('delelte')"
                  />

                  <div
                    v-if="isHovering && isPlatFormSys"
                    class="premium-separator my-auto"
                  ></div>

                  <!-- <SelectErpOrg
                    :id__organization="item.id"
                    :show="isHovering && isPlatFormSys"
                  /> -->
                </div>
              </div>
            </div>
          </template>
        </VHover>
      </template>
    </VTreeview>
  </VCard>
  <div
    class="mt-8 d-flex flex-column align-center"
    v-if="!loading && !dialog && items.length === 0"
  >
    <div
      class="pa-8 bg-surface border rounded-xl d-flex flex-column align-center text-center"
      style="max-width: 400px"
    >
      <div
        class="mb-4 rounded-circle bg-primary-lighten-1 d-flex align-center justify-center"
        style="width: 80px; height: 80px"
      >
        <VIcon
          :icon="error.data ? 'mdi-alert-circle-outline' : 'mdi-file-tree'"
          size="40"
          color="primary"
        />
      </div>
      <h3 class="text-h6 font-weight-bold mb-2">
        {{
          error.data
            ? $i18n.locale === "ar"
              ? "حدث خطأ"
              : "Error occurred"
            : $i18n.locale === "ar"
            ? "لا يوجد بيانات"
            : "Not found"
        }}
      </h3>
      <p class="text-body-2 text-medium-emphasis mb-6">
        {{
          error.data
            ? $i18n.locale === "ar"
              ? "حاول مرة أخرى"
              : "Try again"
            : $i18n.locale === "ar"
            ? "لم يتم العثور على أي بيانات حالياً. يمكنك إضافة هيكل جديد."
            : "No data found currently. You can add a new structure."
        }}
      </p>
      <v-btn
        v-if="error.data"
        color="primary"
        variant="flat"
        prepend-icon="mdi-refresh"
        @click="handleError"
      >
        {{ $i18n.locale === "ar" ? "إعادة المحاولة" : "Retry" }}
      </v-btn>
    </div>
  </div>

  <confirm-deletion
    v-model="delete_dialog"
    url="common/branch/"
    :delete-item="id__organization"
    :getData="getData"
    :delRefresh="true"
  />

  <confirm-dialog
    v-model="accept_cancel"
    :title="$i18n.locale === 'ar' ? 'تأكيد الخروج' : 'Confirm Exit'"
    icon="information"
    color="primary"
    :message="
      $i18n.locale === 'ar'
        ? 'هل أنت متأكد من تجاهل التغييرات؟'
        : 'Are you sure you want to ignore changes?'
    "
    @confirm="(dialog = false), (dialog_info = false)"
  />
</template>
<script>
import OrganizationScreen from "./OrganizationScreen.vue";

import SelectErpOrg from "../../ErpSystem/component/SelectErpOrg.vue";
import OrganizationBasicData from "./OrganizationBasicData/OrganizationBasicData.vue";
import { state } from "@/../src/store/state";

export default {
  components: { OrganizationScreen, SelectErpOrg, OrganizationBasicData },
  data() {
    return {
      // acti,
      OrganizationBasicDatave: [],
      open: [],
      items: [],
      data: {},
      search: null,

      id__organization: undefined,

      loading: false,
      error: {
        data: false,
      },
      delete_dialog: false,
      dialog: false,
      dialog_info: false,
      accept_cancel: false,

      data_org: {},

      url: "common/branch/",
    };
  },
  created() {
    this.getData();
  },
  methods: {
    handleError() {
      if (this.error.data) this.getData();
    },

    async getData() {
      try {
        this.loading = true;
        this.error.data = false;

        const response = await this.$axios(this.url);

        const res = response.data.data || response.data;
        const data = res;
        this.items = this.buildFastTree(data);
      } catch (error) {
        this.error.data = true;
      } finally {
        this.loading = false;
      }
    },
    buildFastTree(data) {
      const tree = [];
      const map = {};
      for (const item of data) {
        map[item.id] = { ...item };
      }

      for (const item of data) {
        const node = map[item.id];
        const parentId = item.fk_parent_organization;
        if (parentId && map[parentId]) {
          const parent = map[parentId];
          if (parent.company_level === 30) {
            if (node.company_level === 40) {
              if (!parent._dirNode) {
                parent._dirNode = {
                  id: `dir-${parent.id}`,
                  name_ar: this.$i18n.locale === "ar" ? "المديريات" : "Directorates",
                  isHeader: true,
                  children: [],
                };
                if (!parent.children) parent.children = [];
                parent.children.push(parent._dirNode);
              }

              parent._dirNode.children.push(node);
            } else if (node.company_level === 50) {
              if (!parent._uniNode) {
                parent._uniNode = {
                  id: `uni-${parent.id}`,
                  name_ar: this.$i18n.locale === "ar" ? "الجامعات" : "Universities",
                  isHeader: true,
                  children: [],
                };
                if (!parent.children) parent.children = [];

                if (parent._uniNode) parent.children.push(parent._uniNode);
              }
              parent._uniNode.children.push(node);
            } else parent.children.push(node);
          } else {
            if (!parent.children) parent.children = [];
            parent.children.push(map[item.id]);
          }
        } else {
          tree.push(map[item.id]);
        }
      }

      return tree;
    },
    getIcon(level) {
      if (level === undefined) return "mdi-folder-table-outline"; // Icon for Header nodes
      switch (level) {
        case 10:
          return "mdi-shield-account";
        case 20:
          return "mdi-domain";
        case 30:
          return "mdi-city-variant";
        case 40:
          return "mdi-office-building-marker";
        case 50:
          return "mdi-school";
        case 60:
          return "mdi-source-branch";
        default:
          return "mdi-folder-outline"; // Fallback icon
      }
    },

    colorOrg(level) {
      switch (level) {
        case 1:
          return "yellow";

        case 2:
          return "primary";

        case 3:

        case 4:
      }
    },
  },
  computed: {
    isPlatFormSys() {
      // return state?.isSSO||false;
      return state?.isPlatFormSys || false;
    },

    headersLog() {
      return [
        {
          title: this.$i18n.locale === "ar" ? "الاسم بالعربي" : "Name (AR)",
          key: "name_ar",
        },
        {
          title: this.$i18n.locale === "ar" ? "الاسم بالانجليزي" : "Name (EN)",
          key: "name_en",
        },
        {
          title: this.$i18n.locale === "ar" ? "المستوى" : "Level",
          key: "company_level_display",
        },
      ];
    },
  },
};
</script>

<style scoped>
/* Premium Treeview UI/UX - Formal & Clean */
.premium-treeview {
  padding: 12px 16px;
}

/* Row Layout */
.premium-treeview :deep(.v-list-item) {
  min-height: 44px !important;
  border-radius: 4px !important;
  margin-bottom: 2px;
}

/* Professional Hover State */
.premium-treeview :deep(.v-list-item:hover) {
  background-color: rgba(var(--v-theme-on-surface), 0.04) !important;
}

/* Active Selected State */
.premium-treeview :deep(.v-list-item--active) {
  background-color: rgba(var(--v-theme-primary), 0.08) !important;
}

/* Formal Indent Lines */
.premium-treeview :deep(.v-treeview-group__children) {
  border-inline-start: 1px solid rgba(var(--v-theme-on-surface), 0.15) !important;
  margin-inline-start: 18px;
  padding-inline-start: 12px;
}

/* Expand/Collapse Icons */
.premium-treeview :deep(.v-list-group__header .v-list-item__append .v-icon),
.premium-treeview :deep(.v-list-group__header .v-list-item__prepend .v-icon) {
  color: rgba(var(--v-theme-on-surface), 0.5);
  font-size: 1.4rem;
}

.premium-treeview :deep(.v-list-group__header:hover .v-list-item__append .v-icon),
.premium-treeview :deep(.v-list-group__header:hover .v-list-item__prepend .v-icon) {
  color: rgba(var(--v-theme-on-surface), 0.75);
}

/* Action Buttons Animation */
.tree-actions-container {
  opacity: 0;
  transition: opacity 0.2s ease-in-out;
  pointer-events: none;
}

.tree-actions-container.actions-visible {
  opacity: 1;
  pointer-events: auto;
}

.premium-action-btn {
  transition: transform 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

.premium-action-btn:hover {
  transform: scale(1.1);
}

.premium-separator {
  width: 2px;
  height: 22px;
  background: linear-gradient(
    to bottom,
    transparent,
    rgba(var(--v-theme-on-surface), 0.2),
    transparent
  );
  border-radius: 2px;
  margin: 0 6px;
}

.premium-info-btn {
  box-shadow: 0 2px 6px rgba(var(--v-theme-info), 0.2) !important;
}
</style>
