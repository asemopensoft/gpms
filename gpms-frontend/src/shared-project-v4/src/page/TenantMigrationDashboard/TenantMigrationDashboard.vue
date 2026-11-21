<template>
  <div>
    <custom-data-table
      :="{
        items,
        headers,
        getData,
        actions: false,
      }"
    >
      <!-- actionList, -->
      <template v-slot:action>
        <div class="d-flex gap-4">
          <custom-btn
            type="add"
            icon="mdi-database-import-outline"
            label="استيراد نسخة احتياطية"
            color="secondary"
            :click="() => openDialog('importDialog')"
          />
          <custom-btn
            type="add"
            icon="mdi-database-export"
            label="تصدير نسخة احتياطية"
            :click="() => openDialog('exportDialog')"
          />
          <!-- <button
            class="glass-btn-secondary px-6 py-3"
            @click="importDialog = true"
          >
            <v-icon start>mdi-upload</v-icon> استيراد خارجي
          </button>
          <button
            class="glass-btn-primary px-6 py-3"
            @click="exportDialog = true"
          >
            <v-icon start>mdi-plus</v-icon> إنشاء حزمة جديدة
          </button> -->
        </div>
      </template>

      <template v-slot:item-slot="{ item, key }">
        <div v-if="key == 'migration_type'">
          <v-chip :color="item.migration_type === 'تصدير' ? 'primary' : 'success'">
            {{ item.migration_type }}
          </v-chip>
        </div>

        <div v-if="key == 'status'">
          <span
            class="status-dot"
            :class="item.status ? item.status.toLowerCase() : ''"
          ></span>
          {{ getStatusText(item.status) }}
        </div>

        <div v-if="key == 'progress_percentage'" class="text-center">
          <span v-if="item.status === 'RUNNING'">{{ item.progress_percentage }}%</span>
          <span v-else-if="item.status === 'SUCCESS'">100%</span>
          <span v-else>-</span>
          <!-- <div
            class="mini-progress-bar-container"
            v-if="item.status === 'RUNNING'"
          >
            <div
              class="mini-progress-bar"
              :style="{ width: item.progress_percentage + '%' }"
            ></div>
            <span class="mini-progress-text"
              >{{ item.progress_percentage }}%</span
            >
          </div>
          <span v-else-if="item.status === 'SUCCESS'">100%</span>
          <span v-else>-</span> -->
        </div>
        <div v-if="key == 'file_size'">
          {{ item.file_size ? formatBytes(item.file_size) : "-" }}
        </div>
        <div v-if="key == 'action'" class="d-flex justify-center" style="gap: 8px">
          <custom-btn
            v-if="item.status === 'RUNNING'"
            isIcon
            class="glass-btn-secondary"
            label="إنهاء العملية الجارية فورا"
            icon="cancel"
            color="error"
            variant="tonal"
            :click="() => showCancelTaskDialog('export', item)"
          >
          </custom-btn>
          <!-- <custom-btn
            v-if="item.status === 'SUCCESS' && item?.migration_type == 'تصدير'"
            isIcon
            type="add"
            color="secondary"
            label="استيراد الحزمة"
            variant="tonal"
            icon="mdi-database-import-outline"
            :click="() => openDialog('importDialog')"
          /> -->
          <custom-btn
            v-if="item.status === 'SUCCESS'"
            isIcon
            type="add"
            icon="mdi-download-outline"
            label="تحميل الحزمة"
            variant="tonal"
            :click="() => downloadPackage(item)"
          />
          <custom-btn
            v-if="['FAILED', 'CANCELLED']?.includes(item.status)"
            type="delete"
            isIcon
            color="error"
            icon="trash-can-outline"
            label="حذف العنصر"
            variant="text"
            :click="() => openConfirmDelete(item)"
          />
        </div>
      </template>
    </custom-data-table>

    <!-- ================= EXPORT DIALOG ================= -->
    <custom-dialog
      v-model="dialog.exportDialog"
      title="تصدير نسخة احتياطية"
      subTitle="حدد النطاق والإعدادات لتوليد النسخة."
      height="auto"
    >
      <div class="dialog-glass-card position-relative" :class="{ 'theme-dark': isDark }">
        <template v-if="!isExporting && !exportSuccessSnackbar">
          <h3 class="text-h6 font-weight-bold g-text-high mb-4">
            نطاق النسخة الاحتياطية
          </h3>

          <v-row class="mb-6">
            <v-col cols="12" sm="4">
              <div
                class="glass-input-box text-center"
                :class="{ active: exportScope === 'ALL' }"
                @click="exportScope = 'ALL'"
              >
                <v-icon
                  size="36"
                  class="mb-2"
                  :style="{
                    color:
                      exportScope === 'ALL'
                        ? 'rgb(var(--v-theme-primary))'
                        : 'var(--g-icon-dim)',
                  }"
                  >mdi-database</v-icon
                >
                <div class="font-weight-bold g-text-high">الكل</div>
                <div class="text-caption g-text-med">كافة المنظمات</div>
              </div>
            </v-col>
            <v-col cols="12" sm="4">
              <div
                class="glass-input-box text-center"
                :class="{ active: exportScope === 'FATHER' }"
                @click="(exportScope = 'FATHER'), (exportOptions.fk_organization = null)"
              >
                <v-icon
                  size="36"
                  class="mb-2"
                  :style="{
                    color:
                      exportScope === 'FATHER'
                        ? 'rgb(var(--v-theme-primary))'
                        : 'var(--g-icon-dim)',
                  }"
                  >mdi-file-tree</v-icon
                >
                <div class="font-weight-bold g-text-high">فروع</div>
                <div class="text-caption g-text-med">منظمة بتفرعاتها</div>
              </div>
            </v-col>
            <v-col cols="12" sm="4">
              <div
                class="glass-input-box text-center"
                :class="{ active: exportScope === 'SPECIFIC' }"
                @click="
                  (exportScope = 'SPECIFIC'), (exportOptions.fk_organization = null)
                "
              >
                <v-icon
                  size="36"
                  class="mb-2"
                  :style="{
                    color:
                      exportScope === 'SPECIFIC'
                        ? 'rgb(var(--v-theme-primary))'
                        : 'var(--g-icon-dim)',
                  }"
                  >mdi-target</v-icon
                >
                <div class="font-weight-bold g-text-high">مخصص</div>
                <div class="text-caption g-text-med">مدارس محددة</div>
              </div>
            </v-col>
          </v-row>
          <v-form ref="export_fields">
            <v-expand-transition>
              <div v-if="exportScope === 'FATHER'" class="mb-6">
                <auto-list
                  v-model="exportOptions.fk_organization"
                  name="OrganizationByLevel"
                  param="30"
                  hideDetails="true"
                  :rules="[$required]"
                ></auto-list>
              </div>
            </v-expand-transition>

            <v-expand-transition>
              <div v-if="exportScope === 'SPECIFIC'" class="mb-6">
                <auto-list
                  v-model="exportOptions.fk_organization"
                  name="OrganizationByLevel"
                  param="50"
                  hideDetails="true"
                  :rules="[$required]"
                ></auto-list>
              </div>
            </v-expand-transition>
          </v-form>
          <h3 class="text-h6 font-weight-bold g-text-high mb-4">الإعدادات المتقدمة</h3>
          <div
            class="glass-input-box d-flex justify-space-between align-center mb-4"
            @click="exportOptions.export_media = !exportOptions.export_media"
          >
            <div>
              <div class="font-weight-bold g-text-high">تضمين المرفقات</div>
              <div class="text-caption g-text-med">ينقل الصور والملفات الثنائية</div>
            </div>
            <div style="pointer-events: none">
              <v-switch
                :model-value="exportOptions.export_media"
                color="primary"
                hide-details
                inset
              ></v-switch>
            </div>
          </div>
          <div
            class="glass-input-box d-flex justify-space-between align-center mb-8"
            @click="exportOptions.encrypt_backup = !exportOptions.encrypt_backup"
          >
            <div>
              <div class="font-weight-bold g-text-high">تشفير الحزمة (AES-128)</div>
              <div class="text-caption g-text-med">حماية أمنية للبيانات الحساسة</div>
            </div>
            <div style="pointer-events: none">
              <v-switch
                :model-value="exportOptions.encrypt_backup"
                color="primary"
                hide-details
                inset
              ></v-switch>
            </div>
          </div>

          <button class="glass-btn-primary w-100" @click="handleExport">
            توليد وتحميل <v-icon end>mdi-download</v-icon>
          </button>
        </template>

        <!-- Export Progress / Success -->
        <template v-else-if="isExporting">
          <div class="text-center py-12">
            <v-progress-circular
              indeterminate
              color="rgb(var(--v-theme-primary))"
              size="120"
              width="8"
              class="mb-8 font-weight-bold text-h5 text-glow"
            >
            </v-progress-circular>
            <h3 class="text-h5 font-weight-bold g-text-high mb-3">جاري التحضير...</h3>
          </div>
        </template>

        <template v-else-if="exportSuccessSnackbar">
          <div class="text-center py-6">
            <v-icon
              size="80"
              color="rgb(var(--v-theme-info))"
              class="mb-6 text-glow-success"
              >mdi-cloud-upload-outline</v-icon
            >
            <h3 class="text-h4 font-weight-bold g-text-high mb-3">
              تم بدء التصدير في الخلفية
            </h3>
            <p class="text-subtitle-1 mb-10 g-text-med">
              <!-- <v-icon size="18" class="mb-1" color="info"> mdi-lightbulb-on</v-icon> -->
              يمكنك التنقل أو الخروج من الصفحة، ستستمر العملية في الخلفية دون أي انقطاع.
            </p>
            <div class="d-flex gap-4 justify-center">
              <custom-btn
                class="glass-btn-secondary"
                label="إنهاء العملية الجارية فورا"
                icon="cancel"
                color="error"
                variant="tonal"
                :click="() => showCancelTaskDialog('export')"
              >
              </custom-btn>
              <custom-btn
                class="glass-btn-primary"
                label="العودة للسجل"
                icon="arrow-left"
                :click="closeExportDialog"
              >
              </custom-btn>
            </div>
          </div>
        </template>
      </div>
    </custom-dialog>

    <!-- ================= IMPORT DIALOG ================= -->
    <custom-dialog
      v-model="dialog.importDialog"
      height="auto"
      title="استيراد ودمج"
      subTitle="قم برفع ملف الحزمة لبدء العملية."
    >
      <div class="dialog-glass-card position-relative" :class="{ 'theme-dark': isDark }">
        <template v-if="!isImporting && !importResult && !importSuccessSnackbar">
          <FileUploader
            v-model="selectedFile"
            accept=".zip,.rar"
            :single="true"
          ></FileUploader>

          <v-expand-transition>
            <div v-show="selectedFile?.fileObj">
              <h3 class="text-h6 font-weight-bold g-text-high mb-4">آلية حل التعارض</h3>
              <v-row dense class="mb-4">
                <v-col
                  v-for="(strategy, i) in conflictStrategies"
                  :key="i"
                  cols="12"
                  sm="6"
                >
                  <div
                    class="glass-input-box h-100 d-flex align-start"
                    style="padding: 16px"
                    :class="{
                      active: importOptions.conflict_strategy === strategy.value,
                    }"
                    @click="importOptions.conflict_strategy = strategy.value"
                  >
                    <v-icon
                      size="28"
                      :style="{
                        color:
                          importOptions.conflict_strategy === strategy.value
                            ? 'rgb(var(--v-theme-primary))'
                            : 'var(--g-icon-dim)',
                      }"
                      class="ml-3"
                      >{{ strategy.icon }}</v-icon
                    >
                    <div>
                      <div class="font-weight-bold g-text-high mb-1">
                        {{ strategy.title }}
                      </div>
                      <div class="text-caption g-text-med" style="line-height: 1.4">
                        {{ strategy.desc }}
                      </div>
                    </div>
                  </div>
                </v-col>
              </v-row>

              <div
                class="glass-input-box d-flex justify-space-between align-center mt-2 mb-8"
                style="padding: 16px"
                @click="
                  importOptions.error_mode =
                    importOptions.error_mode === 'SKIP' ? 'FAIL' : 'SKIP'
                "
              >
                <div>
                  <div class="font-weight-bold g-text-high">تجاوز الأخطاء الفردية</div>
                  <div class="text-caption g-text-med">
                    استكمال الاستيراد عند فشل أحد السجلات
                  </div>
                </div>
                <div style="pointer-events: none">
                  <v-switch
                    :model-value="importOptions.error_mode === 'SKIP'"
                    color="primary"
                    hide-details
                    inset
                  ></v-switch>
                </div>
              </div>

              <button class="glass-btn-primary w-100" @click="handleImport">
                تنفيذ الاستيراد <v-icon end>mdi-lightning-bolt</v-icon>
              </button>
            </div>
          </v-expand-transition>
        </template>

        <!-- Import Progress / Success -->
        <template v-else-if="isImporting">
          <div class="text-center py-12">
            <v-progress-circular
              indeterminate
              color="rgb(var(--v-theme-success))"
              size="120"
              width="8"
              class="mb-8 font-weight-bold text-h5 text-glow"
            >
            </v-progress-circular>
            <h3 class="text-h5 font-weight-bold g-text-high mb-3">
              جاري رقع الملف للاستيراد...
            </h3>
          </div>
          <!-- <div class="text-center py-12">
            <v-progress-circular
              indeterminate
              color="rgb(var(--v-theme-success))"
              size="120"
              width="8"
              class="mb-8 font-weight-bold text-h5 text-glow-success"
            >
            </v-progress-circular>
            <h3 class="text-h5 font-weight-bold g-text-high mb-3">
              جاري الدمج والتسجيل...
            </h3>
            <p class="text-body-1 g-text-med">يرجى الانتظار ريثما تكتمل العملية.</p>
          </div> -->
        </template>

        <template v-else-if="importSuccessSnackbar">
          <div class="text-center py-6">
            <v-icon
              size="80"
              color="rgb(var(--v-theme-success))"
              class="mb-6 text-glow-success"
              >mdi-cloud-download-outline</v-icon
            >
            <h3 class="text-h4 font-weight-bold g-text-high mb-3">
              تم بدء الاستيراد في الخلفية
            </h3>
            <p class="text-subtitle-1 mb-10 g-text-med">
              <!-- <v-icon size="18" class="mb-1" color="info"> mdi-lightbulb-on</v-icon> -->
              يمكنك التنقل أو الخروج من الصفحة، ستستمر العملية في الخلفية دون أي انقطاع.
            </p>
            <div class="d-flex gap-4 justify-center">
              <custom-btn
                class="glass-btn-secondary"
                label="إنهاء العملية الجارية فورا"
                icon="cancel"
                color="error"
                variant="tonal"
                :click="() => showCancelTaskDialog('import')"
              >
              </custom-btn>
              <custom-btn
                class="glass-btn-primary"
                label="العودة للسجل"
                icon="arrow-left"
                :click="closeExportDialog"
              >
              </custom-btn>
            </div>
          </div>
        </template>

        <template v-else-if="importResult">
          <div class="text-center mb-8">
            <h3 class="text-h4 font-weight-bold g-text-high mb-2">تقرير العملية</h3>
          </div>

          <v-row class="mb-8 text-center">
            <v-col cols="4">
              <div class="glass-stat success-stat">
                <div class="stat-num">
                  {{ importResult.report.success_records }}
                </div>
                <div class="stat-lbl">ناجح</div>
              </div>
            </v-col>
            <v-col cols="4">
              <div class="glass-stat error-stat">
                <div class="stat-num">
                  {{ importResult.report.failed_records }}
                </div>
                <div class="stat-lbl">فاشل</div>
              </div>
            </v-col>
            <v-col cols="4">
              <div class="glass-stat neutral-stat">
                <div class="stat-num">
                  {{ importResult.report.total_records }}
                </div>
                <div class="stat-lbl">الإجمالي</div>
              </div>
            </v-col>
          </v-row>

          <template v-if="importResult.report.errors?.length">
            <div class="glass-error-table-wrapper mb-6">
              <div
                class="d-flex align-center pa-4 border-b-glass text-error font-weight-bold"
              >
                <v-icon color="error" size="18" class="ml-2">mdi-alert-circle</v-icon>
                سجل الأخطاء
              </div>
              <table class="glass-table">
                <tr v-for="(err, i) in importResult.report.errors" :key="i">
                  <td>{{ err.model || err.record_model }}</td>
                  <td class="g-text-med">{{ err.old_pk }}</td>
                  <td class="text-error font-weight-bold">
                    {{ err.error || err.error_reason }}
                  </td>
                </tr>
              </table>
            </div>
          </template>

          <div class="d-flex gap-4 justify-center">
            <button class="glass-btn-primary w-100" @click="closeImportDialog">
              إغلاق وتحديث السجل
            </button>
          </div>
        </template>
      </div>
    </custom-dialog>

    <confirm-dialog
      v-model="confirm_dialog.cancel_task_dialog"
      :confirmBtn="handleCancelTask"
      :title="confirm_dialog.title"
      :message="confirm_dialog.message"
    />

    <confirm-dialog
      type="delete"
      v-model="confirm_dialog.delete_record"
      :confirmBtn="deleteRecord"
    />
  </div>
</template>

<script>
export default {
  name: "BackupHistoryDashboard",
  data() {
    return {
      items: {
        results: [],
      },

      dialog: {
        exportDialog: false,
        importDialog: false,
      },
      confirm_dialog: {
        currentTaskId: null,
        delete_record: false,
      },

      url: "migration-engine/",

      // exportDialog: false,
      // importDialog: false,

      // Export State
      exportScope: "ALL",
      isExporting: false,
      exportSuccessSnackbar: false,
      exportOptions: {
        export_media: true,
        encrypt_backup: false,
      },

      // Import State
      selectedFile: null,
      isImporting: false,
      importSuccessSnackbar: false,
      importResult: null,
      importOptions: {
        conflict_strategy: "DUPLICATE",
        error_mode: "SKIP",
        export_media: true,
      },
      conflictStrategies: [
        {
          icon: "mdi-content-copy",
          title: "استنساخ (Duplicate)",
          desc: "توليد معرفات جديدة دون التأثير على الحالي",
          value: "DUPLICATE",
        },
        {
          icon: "mdi-update",
          title: "استبدال (Update)",
          desc: "استبدال السجلات الموجودة مسبقاً",
          value: "UPDATE",
        },
        {
          icon: "mdi-merge",
          title: "دمج (Merge)",
          desc: "تعبئة الحقول الفارغة فقط",
          value: "MERGE",
        },
        {
          icon: "mdi-debug-step-over",
          title: "تجاوز (Skip)",
          desc: "تجاهل السجل المتعارض كلياً",
          value: "SKIP",
        },
      ],
    };
  },
  computed: {
    isDark() {
      return this.$vuetify.theme.current.dark;
    },

    headers() {
      return this.$headers["tenant-migration-dashboard"] || [];
    },
  },
  methods: {
    // actionList(item) {
    //   return [
    //     {
    //       title_ar: "إنهاء العملية الجارية فورا",
    //       title_en: "إنهاء العملية الجارية فورا",
    //       show: item.status === "RUNNING",
    //       click: () => {
    //         this.showCancelTaskDialog("export", item);
    //       },
    //     },
    //     {
    //       title_ar: "استيراد الحزمة",
    //       title_en: "استيراد الحزمة",
    //       show: item.status === "SUCCESS" && item?.migration_type == "تصدير",
    //       click: () => {
    //         this.openDialog("importDialog");
    //       },
    //     },
    //     {
    //       title_ar: "تحميل الحزمة",
    //       title_en: "تحميل الحزمة",
    //       show: item.status === "SUCCESS",
    //       click: () => {
    //         // this.openDialog('exportDialog');
    //       },
    //     },
    //   ]?.filter((a) => a?.show);
    // },
    async getData(params = this.$params) {
      try {
        const response = await this.$axios(this.url + "history/");
        this.items.results = response.data;
      } catch (error) {
        console.error("Error fetching services:", error);
      }
    },
    openDialog(dia) {
      this.resetExport();
      this.resetImport();
      this.dialog[dia] = true;
    },
    openConfirmDelete(item) {
      this.confirm_dialog.delete_record = true;
      this.confirm_dialog.fk_record = item?.id;
    },

    showCancelTaskDialog(migration_type = "export", task = null) {
      this.confirm_dialog.cancel_task_dialog = true;
      if (migration_type == "export") {
        this.confirm_dialog.title = "إلغاء التصدير";
        this.confirm_dialog.message =
          "هل أنت متأكد من رغبتك في إلغاء عملية التصدير الحالية؟";
      } else {
        this.confirm_dialog.title = "إلغاء الاستيراد";
        this.confirm_dialog.message =
          "هل أنت متأكد من رغبتك في إلغاء عملية الاستيراد الحالية؟";
      }
      if (task) {
        this.confirm_dialog.currentTaskId = task?.id;
      }
    },

    async downloadPackage(item) {
      try {
        const response = await this.$axios(this.url + `download/${item?.id}/`, {
          responseType: "blob",
        });
        console.log(response);
        // window.location.href = response?.data;
        const blob = new Blob([response?.data]);
        const link = document.createElement("a");
        link.href = URL?.createObjectURL(blob);

        const disposition = response?.headers["content-disposition"];

        let filename = "backup.zip";

        if (disposition) {
          console.log(disposition);
          const match = disposition?.match(/filename="?(.+?)"?$/);
          if (match) {
            filename = match[1];
          }
        }
        link.download = filename;
        link.click();

        // URL.revokeObjectURL(link.href);
        // this.items.results = response.data;
      } catch (error) {
        console.error("Error fetching services:", error);
      }
    },
    async deleteRecord() {
      try {
        const response = await this.$axios?.post(
          this.url + `delete/${this.confirm_dialog.fk_record}/`
        );
        await this.getData();
        this.$snack("del");
      } catch (error) {
        console.error("Error fetching services:", error);
      }
    },

    // إرسال طلب إلغاء المهمة الجارية بالخلفية
    async handleCancelTask() {
      // this.isCancelling = true;
      try {
        await this.$axios?.post(
          this.url + `cancel/${this.confirm_dialog.currentTaskId}/`
        );
        this.dialog.exportDialog = false;
        this.dialog.importDialog = false;
        await this.getData();
      } catch (error) {
        console.error("Failed to cancel task", error);
      } finally {
      }
    },

    // Export Methods
    async closeExportDialog() {
      await this.getData();
      await setTimeout(() => {
        this.resetExport();
        this.resetImport();
      }, 300);
      this.dialog.exportDialog = false;
      this.dialog.importDialog = false;
    },
    resetExport() {
      this.exportSuccessSnackbar = false;
      this.isExporting = false;
      this.exportScope = "ALL";
      this.exportOptions = {};
    },
    async handleExport() {
      if (!(await this.$validate(this.$refs["export_fields"]))) return;
      this.isExporting = true;

      try {
        const response = await this.$axios?.post(this.url + "export/", {
          organization_ids: [this.exportOptions?.fk_organization || "ALL"],
          ...this.exportOptions,
        });

        this.confirm_dialog.currentTaskId = response?.data?.task_id;
        this.exportSuccessSnackbar = true;

        await this.getData();
      } catch (error) {
        console.error("Error fetching services:", error);
      } finally {
        this.isExporting = false;
      }
    },

    // Import Methods
    closeImportDialog() {
      this.dialog.importDialog = false;
      setTimeout(() => {
        this.resetImport();
      }, 300);
    },
    resetImport() {
      this.selectedFile = null;
      this.importResult = null;
      this.isImporting = false;
      this.importSuccessSnackbar = false;
    },

    async handleImport() {
      if (!this.selectedFile) return;

      this.isImporting = true;

      try {
        const response = await this.$axios?.post(
          this.url + "import/",
          {
            file: this.selectedFile?.fileObj,
            ...this.importOptions,
          },
          { headers: { "Content-Type": "multipart/form-data" } }
        );

        this.confirm_dialog.currentTaskId = response?.data?.task_id;
        this.importSuccessSnackbar = true;

        await this.getData();
      } catch (error) {
        console.error("Import failed", error);
      } finally {
        this.isImporting = false;
      }
    },

    // ترجمة حالة المهمة
    getStatusText(status) {
      const mapping = {
        PENDING: "قيد الانتظار",
        RUNNING: "جاري التنفيذ",
        SUCCESS: "ناجح",
        FAILED: "فشل",
        CANCELLED: "ملغي",
      };
      return mapping[status] || status;
    },
    // دالة تنسيق حجم الملف
    formatBytes(bytes, decimals = 2) {
      if (!+bytes) return "0 Bytes";
      const k = 1024;
      const dm = decimals < 0 ? 0 : decimals;
      const sizes = ["Bytes", "KB", "MB", "GB"];
      const i = Math.floor(Math.log(bytes) / Math.log(k));
      return `${parseFloat((bytes / Math.pow(k, i)).toFixed(dm))} ${sizes[i]}`;
    },
  },
};
</script>

<style scoped>
/* ========================================================================= */
/* DYNAMIC GLASSMORPHISM THEME VARIABLES                                     */
/* ========================================================================= */
.glass-dashboard-wrapper {
  --g-bg: #f8fafc;
  --g-text-high: #0f172a;
  --g-text-med: #64748b;
  --g-card-bg: rgba(255, 255, 255, 0.7);
  --g-card-border: rgba(255, 255, 255, 1);
  --g-card-shadow: rgba(0, 0, 0, 0.05);
  --g-input-bg: rgba(255, 255, 255, 0.5);
  --g-input-border: rgba(255, 255, 255, 0.8);
  --g-input-hover: rgba(255, 255, 255, 0.9);
  --g-dropzone-bg: rgba(255, 255, 255, 0.4);
  --g-dropzone-border: rgba(15, 23, 42, 0.15);
  --g-dropzone-hover: rgba(255, 255, 255, 0.7);
  --g-text-field-bg: rgba(255, 255, 255, 0.6);
  --g-text-field-border: rgba(15, 23, 42, 0.1);
  --g-secondary-bg: white;
  --g-secondary-border: #cbd5e1;
  --g-secondary-hover: #f8fafc;
  --g-icon-dim: #94a3b8;
  --g-shape-opacity: 0.25;
  --g-glow: drop-shadow(0 0 15px rgba(255, 255, 255, 0)); /* No glow in light mode */
  --g-glow-success: drop-shadow(0 0 15px rgba(16, 185, 129, 0.2));
  --g-stat-bg: rgba(255, 255, 255, 0.6);
  --g-stat-border: rgba(255, 255, 255, 1);
  --g-error-bg: rgba(239, 68, 68, 0.02);
  --g-error-border: rgba(239, 68, 68, 0.2);
  --g-table-bg: transparent;
  --g-table-hover: rgba(var(--v-theme-primary), 0.05);
  --g-table-border: rgba(15, 23, 42, 0.05);

  font-family: "Inter", "Tajawal", sans-serif !important;
  position: relative;
  min-height: 100%;
  overflow: hidden;
  border-radius: 24px;
  transition: background-color 0.4s ease;
  direction: rtl; /* For Arabic */
}

/* Dialog Scoped Variables */
.dialog-glass-card {
  --g-card-bg: rgba(255, 255, 255, 1);
  /* backdrop-filter: blur(24px); */
  /* -webkit-backdrop-filter: blur(24px); */
  /* border: 1px solid rgba(255, 255, 255, 0.6) !important;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15) !important; */

  /* Inner content variables for light mode */
  --g-input-bg: rgba(255, 255, 255, 0.4);
  --g-input-border: rgba(0, 0, 0, 0.15);
  --g-input-hover: rgba(255, 255, 255, 0.7);
  --g-dropzone-bg: rgba(255, 255, 255, 0.3);
  --g-dropzone-border: rgba(0, 0, 0, 0.2);
  --g-dropzone-hover: rgba(255, 255, 255, 0.6);
  --g-text-field-bg: rgba(255, 255, 255, 0.4);
  --g-text-field-border: rgba(0, 0, 0, 0.15);
}

/* Add blur specifically to inner dialog elements */
.dialog-glass-card .glass-input-box,
.dialog-glass-card .glass-dropzone,
.dialog-glass-card .glass-text-field,
.dialog-glass-card .glass-stat {
  /* backdrop-filter: blur(12px); */
  /* -webkit-backdrop-filter: blur(12px); */
}

.theme-dark,
.dialog-glass-card.theme-dark {
  --g-bg: #0f172a;
  --g-text-high: white;
  --g-text-med: rgba(255, 255, 255, 0.7);
  --g-card-bg: rgba(30, 41, 59, 0.6); /* Slightly more opaque for dialogs in dark mode */
  --g-card-border: rgba(255, 255, 255, 0.15);
  --g-card-shadow: rgba(0, 0, 0, 0.5);
  /* border: 1px solid rgba(255, 255, 255, 0.15) !important; */

  /* Inner content variables for dark mode */
  --g-input-bg: rgba(0, 0, 0, 0.3);
  --g-input-border: rgba(255, 255, 255, 0.2);
  --g-input-hover: rgba(0, 0, 0, 0.5);
  --g-dropzone-bg: rgba(0, 0, 0, 0.2);
  --g-dropzone-border: rgba(255, 255, 255, 0.2);
  --g-dropzone-hover: rgba(0, 0, 0, 0.4);
  --g-text-field-bg: rgba(0, 0, 0, 0.3);
  --g-text-field-border: rgba(255, 255, 255, 0.2);

  --g-secondary-bg: rgba(255, 255, 255, 0.1);
  --g-secondary-border: rgba(255, 255, 255, 0.2);
  --g-secondary-hover: rgba(255, 255, 255, 0.2);
  --g-icon-dim: rgba(255, 255, 255, 0.5);
  --g-shape-opacity: 0.5;
  --g-glow: drop-shadow(0 0 15px rgba(255, 255, 255, 0.4));
  --g-glow-success: drop-shadow(0 0 15px rgba(16, 185, 129, 0.5));
  --g-stat-bg: rgba(0, 0, 0, 0.2);
  --g-stat-border: rgba(255, 255, 255, 0.05);
  --g-error-bg: rgba(239, 68, 68, 0.05);
  --g-error-border: rgba(239, 68, 68, 0.3);
  --g-table-bg: transparent;
  --g-table-hover: rgba(var(--v-theme-primary), 0.15);
  --g-table-border: rgba(255, 255, 255, 0.05);
}

.dialog-glass-card.theme-dark {
  --g-card-bg: rgba(30, 41, 59, 1);
}

.g-text-high {
  color: var(--g-text-high) !important;
  transition: color 0.3s;
}
.g-text-med {
  color: var(--g-text-med) !important;
  transition: color 0.3s;
}

.modern-title {
  letter-spacing: -1px;
}

.text-glow {
  filter: var(--g-glow);
}
.text-glow-success {
  filter: var(--g-glow-success);
}

/* Background Mesh Shapes */
.shape {
  position: absolute;
  /* filter: blur(80px); */
  border-radius: 50%;
  z-index: 1;
  animation: float 12s infinite ease-in-out alternate;
  opacity: var(--g-shape-opacity);
  transition: opacity 0.5s ease;
}

.shape-1 {
  width: 450px;
  height: 450px;
  background: rgb(var(--v-theme-primary));
  top: -100px;
  right: -100px;
}

.shape-2 {
  width: 350px;
  height: 350px;
  background: rgba(var(--v-theme-primary), 0.8);
  bottom: -50px;
  left: -100px;
  animation-delay: -4s;
}

.shape-3 {
  width: 300px;
  height: 300px;
  background: #38bdf8; /* Sky Blue */
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  animation-delay: -8s;
  opacity: calc(var(--g-shape-opacity) * 0.8);
}

@keyframes float {
  0% {
    transform: translate(0, 0) scale(1);
  }
  100% {
    transform: translate(40px, -60px) scale(1.1);
  }
}

/* Glass Card */
.glass-card {
  background: var(--g-card-bg);
  /* backdrop-filter: blur(24px); */
  /* -webkit-backdrop-filter: blur(24px); */
  border: 1px solid var(--g-card-border);
  border-radius: 32px;
  box-shadow: 0 10px 40px var(--g-card-shadow);
  transition: all 0.4s ease;
}

/* Glass Inputs & Dropzones */
.glass-input-box {
  background: var(--g-input-bg);
  border: 1px solid var(--g-input-border);
  border-radius: 20px;
  padding: 20px;
  cursor: pointer;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.02);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.glass-input-box:hover {
  background: var(--g-input-hover);
  border-color: rgba(var(--v-theme-primary), 0.2);
  transform: translateY(-2px);
}

.glass-input-box.active {
  background: rgba(var(--v-theme-primary), 0.05);
  border-color: rgb(var(--v-theme-primary));
  box-shadow: 0 8px 24px rgba(var(--v-theme-primary), 0.15);
}
.theme-dark .glass-input-box.active {
  background: rgba(var(--v-theme-primary), 0.3);
  border-color: rgba(var(--v-theme-primary), 0.6);
  box-shadow: 0 8px 24px rgba(var(--v-theme-primary), 0.2);
}

.glass-dropzone {
  background: var(--g-dropzone-bg);
  border: 2px dashed var(--g-dropzone-border);
  border-radius: 24px;
  padding: 48px 20px;
  cursor: pointer;
  transition: all 0.3s;
}

.glass-dropzone:hover,
.glass-dropzone.is-dragging {
  background: var(--g-dropzone-hover);
  border-color: rgba(var(--v-theme-primary), 0.5);
}

.glass-dropzone.has-file {
  border: 2px solid rgba(16, 185, 129, 0.8);
  background: rgba(16, 185, 129, 0.05);
}
.theme-dark .glass-dropzone.has-file {
  border-color: rgba(16, 185, 129, 0.5);
  background: rgba(16, 185, 129, 0.1);
}

.glass-text-field {
  background: var(--g-text-field-bg);
  border: 1px solid var(--g-text-field-border);
  border-radius: 16px;
  padding: 16px 20px;
  color: var(--g-text-high);
  width: 100%;
  outline: none;
  transition: all 0.2s;
}
.glass-text-field::placeholder {
  color: var(--g-icon-dim);
}
.glass-text-field:focus {
  border-color: rgb(var(--v-theme-primary));
  background: var(--g-secondary-bg);
  box-shadow: 0 0 0 2px rgba(var(--v-theme-primary), 0.2);
}

/* Glass Switch replaced by Vuetify v-switch */

/* Buttons */
.glass-btn-primary {
  background: linear-gradient(
    135deg,
    rgb(var(--v-theme-primary)) 0%,
    rgba(var(--v-theme-primary), 0.8) 100%
  );
  color: white;
  font-weight: 800;
  font-size: 1rem;
  border-radius: 20px;
  border: none;
  cursor: pointer;
  box-shadow: 0 10px 20px rgba(var(--v-theme-primary), 0.2);
  transition: all 0.2s;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 18px;
}
.glass-btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 15px 30px rgba(var(--v-theme-primary), 0.3);
  background: linear-gradient(
    135deg,
    rgba(var(--v-theme-primary), 0.9) 0%,
    rgb(var(--v-theme-primary)) 100%
  );
}

.glass-btn-secondary {
  /* background: var(--g-secondary-bg); */
  color: var(--g-text-high);
  font-weight: 700;
  font-size: 1rem;
  /* padding: 16px 32px; */
  border-radius: 99px;
  /* border: 1px solid var(--g-secondary-border); */
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.02);
}
/* .glass-btn-secondary:hover {
  background: var(--g-secondary-hover);
  border-color: var(--g-icon-dim);
} */

/* Glass Stats */
.glass-stat {
  padding: 24px;
  border-radius: 24px;
  background: var(--g-stat-bg);
  border: 1px solid var(--g-stat-border);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.02);
  transition: all 0.3s;
}
.success-stat {
  border-color: rgba(16, 185, 129, 0.5);
  background: rgba(16, 185, 129, 0.05);
}
.theme-dark .success-stat {
  background: rgba(16, 185, 129, 0.1);
  border-color: rgba(16, 185, 129, 0.3);
}
.success-stat .stat-num {
  color: rgb(var(--v-theme-success));
}

.error-stat {
  border-color: rgba(239, 68, 68, 0.5);
  background: rgba(239, 68, 68, 0.05);
}
.theme-dark .error-stat {
  background: rgba(239, 68, 68, 0.1);
  border-color: rgba(239, 68, 68, 0.3);
}
.error-stat .stat-num {
  color: #ef4444;
}

.neutral-stat .stat-num {
  color: var(--g-text-high);
  transition: color 0.3s;
}

.stat-num {
  font-size: 2.5rem;
  font-weight: 900;
  line-height: 1;
  margin-bottom: 8px;
}
.stat-lbl {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--g-text-med);
}

/* Glass Error Table */
.glass-error-table-wrapper {
  background: var(--g-error-bg);
  border: 1px solid var(--g-error-border);
  border-radius: 16px;
  overflow: hidden;
  transition: all 0.3s;
}
.border-b-glass {
  border-bottom: 1px solid var(--g-error-border);
  background: var(--g-error-bg);
}
.glass-table {
  width: 100%;
  border-collapse: collapse;
  text-align: right;
  color: var(--g-text-high);
  transition: color 0.3s;
}
.glass-table td {
  padding: 14px 16px;
  border-bottom: 1px solid var(--g-table-border);
  font-size: 0.9rem;
}
.glass-table tr:last-child td {
  border-bottom: none;
}

.gap-4 {
  gap: 1rem;
}
.gap-2 {
  gap: 0.5rem;
}

/* Custom Glass Data Table Overrides */
.glass-table-container {
  border-radius: 20px;
  overflow: hidden;
  border: 1px solid var(--g-card-border);
}

.theme-dark .glass-table-container {
  border-color: rgba(255, 255, 255, 0.1);
}

:deep(.custom-glass-table) {
  background: var(--g-table-bg) !important;
  color: var(--g-text-high) !important;
}

:deep(.custom-glass-table .v-data-table__tr) {
  transition: background-color 0.2s ease;
}

:deep(.custom-glass-table .v-data-table__tr:hover) {
  background: var(--g-table-hover) !important;
}

/* Custom Scrollbars */
:deep(::-webkit-scrollbar) {
  width: 8px;
  height: 8px;
}
:deep(::-webkit-scrollbar-track) {
  background: transparent;
}
:deep(::-webkit-scrollbar-thumb) {
  background: rgba(148, 163, 184, 0.3);
  border-radius: 10px;
}
:deep(::-webkit-scrollbar-thumb:hover) {
  background: rgba(148, 163, 184, 0.5);
}
.theme-dark :deep(::-webkit-scrollbar-thumb) {
  background: rgba(255, 255, 255, 0.2);
}
.theme-dark :deep(::-webkit-scrollbar-thumb:hover) {
  background: rgba(255, 255, 255, 0.3);
}

:deep(.custom-glass-table .v-data-table__th) {
  font-weight: 800 !important;
  color: var(--g-text-med) !important;
  background: rgba(0, 0, 0, 0.02) !important;
  border-bottom: 1px solid var(--g-table-border) !important;
  white-space: nowrap;
}
.theme-dark :deep(.custom-glass-table .v-data-table__th) {
  background: rgba(255, 255, 255, 0.02) !important;
}

:deep(.custom-glass-table .v-data-table__td) {
  border-bottom: 1px solid var(--g-table-border) !important;
  color: var(--g-text-high);
  font-size: 0.95rem;
}

:deep(.custom-glass-table .v-data-table-footer) {
  border-top: 1px solid var(--g-table-border) !important;
  color: var(--g-text-med);
}

:deep(.v-btn--icon.v-btn--size-small) {
  width: 36px;
  height: 36px;
}

/* Fix Vuetify Dialog Background */
:deep(.v-overlay__scrim) {
  /* backdrop-filter: blur(8px); */
  background: rgba(0, 0, 0, 0.45) !important;
}

.status-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-left: 0.5rem;
  vertical-align: middle;
}
.status-dot.success {
  background-color: #2ea043;
}
.status-dot.running {
  background-color: #f0883e;
  animation: pulse 1.5s infinite;
}
.status-dot.failed {
  background-color: #f85149;
}
.status-dot.pending {
  background-color: #8b949e;
}
.status-dot.cancelled {
  background-color: #f85149;
}
@keyframes pulse {
  0% {
    transform: scale(0.95);
    box-shadow: 0 0 0 0 rgba(240, 136, 62, 0.7);
  }
  70% {
    transform: scale(1);
    box-shadow: 0 0 0 5px rgba(240, 136, 62, 0);
  }
  100% {
    transform: scale(0.95);
    box-shadow: 0 0 0 0 rgba(240, 136, 62, 0);
  }
}

.mini-progress-bar-container {
  position: relative;
  background-color: #e6eef8;
  height: 15px;
  border-radius: 6px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 80px;
}

.mini-progress-bar {
  position: absolute;
  left: 0;
  top: 0;
  height: 100%;
  z-index: 1;
  background: linear-gradient(90deg, #1f6feb, #58a6ff);
  transition: width 0.3s ease;
}
.mini-progress-text {
  position: relative;
  font-size: 0.75rem;
  font-weight: 700;
  color: #ffffff;
  z-index: 2;
}
</style>
