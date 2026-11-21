<template>
  <div
    class="upload-area"
    :style="{ 'min-height': height }"
    @click="triggerFileInput"
    @dragover.prevent
    @drop.prevent="handleDrop"
  >
    <div>
      <v-icon size="32" color="grey">mdi-cloud-upload</v-icon>
      <div class="text-body-2 mt-2">اضغط لاختيار الملفات او اسحبها هنا</div>
      <input
        ref="fileInput"
        type="file"
        hidden
        :multiple="!single"
        @change="handleFileSelect"
      />
    </div>
  </div>
  <!-- Attachment List -->
  <div
    v-if="modelValue?.length"
    class="d-flex flex-wrap mt-3 pt-1 overflow-auto"
    style="gap: 12px; max-height: 300px"
  >
    <v-lazy
      v-for="(file, index) in modelValue"
      :key="index"
      transition="fade-transition"
      class="flex-grow-1"
      :options="{ threshold: 0.5 }"
    >
      <v-card
        variant="outlined"
        class="pa-2 attachment-card"
        :class="{ 'cursor-pointer': canEdit, 'cursor-default': !canEdit }"
        min-width="180"
        @click="canEdit ? editFileDetails(index) : null"
        v-ripple
      >
        <div class="d-flex align-center">
          <v-tooltip location="top" text="اضغط لفتح الملف" open-delay="500">
            <template #activator="{ props }">
              <v-icon
                v-bind="props"
                :color="fileConfig(file?.type)?.color"
                size="32"
                class="ml-2 file-icon-hover"
                @click.stop="openFile(file)"
              >
                {{ fileConfig(file?.type)?.icon }}</v-icon
              >
            </template>
          </v-tooltip>
          <div class="flex-grow-1" style="min-width: 0">
            <div class="d-flex align-center justify-space-between">
              <div width="">
                <div class="d-flex align-center text-truncate">
                  <div
                    class="font-weight-bold text-body-2 text-truncate"
                    style="max-width: 600px"
                    :title="file?.customName || file?.name"
                  >
                    {{ file?.customName || file?.name }}
                  </div>
                  <span class="text-caption text-grey ms-1"
                    >( {{ file?.size }} )</span
                  >
                  <v-icon v-if="canEdit" size="" class="ms-1 text-grey"
                    >mdi-pencil-outline</v-icon
                  >
                </div>
                <div
                  v-if="!file?.description"
                  class="text-caption mt-0 ps-1 text-grey-darken-1 text-wrap"
                  style="word-wrap: break-word"
                >
                  {{ file?.description }}
                </div>
              </div>
              <v-btn
                icon
                size="x-small"
                variant="text"
                density="comfortable"
                class="delete-btn"
                color="grey-lighten-1"
                @click.stop="removeAttachment(index)"
              >
                <v-icon size="small">mdi-close</v-icon>
                <v-tooltip activator="parent" location="top" open-delay="500"
                  >حذف الملف</v-tooltip
                >
              </v-btn>
            </div>
          </div>
        </div>
      </v-card>
    </v-lazy>
  </div>
  <!-- file details dialog -->
  <custom-dialog
    v-model="fileDialog.show"
    title="تعديل بيانات الملف"
    width="350"
    height="auto"
  >
    <template v-slot>
      <v-form ref="file_data">
        <v-container>
          <custom-text-field
            v-model="fileDialog.customName"
            icon=""
            label="اسم الملف"
            :rules="[$max_length(100)]"
          />
          <custom-text-note
            v-model="fileDialog.description"
            icon=""
            label="الوصف"
            :rules="[$max_length(250)]"
          />
          <div class="text-caption text-grey mt-1">
            الملف الاصلي: {{ fileDialog?.originalName }}
          </div>
        </v-container>
      </v-form>
    </template>
    <template #actions>
      <v-row class="pa-2">
        <v-spacer></v-spacer>
        <custom-btn
          type="cancel"
          size="small"
          density="default"
          variant="text"
          :click="() => (fileDialog.show = false)"
        ></custom-btn>
        <custom-btn
          type="save"
          class="ms-1"
          size="small"
          density="default"
          :click="saveFileDetails"
        ></custom-btn>
      </v-row>
    </template>
  </custom-dialog>
</template>
<script>
export default {
  name: "FileUploader",
  props: {
    modelValue: {
      type: Array,
      default: () => [],
    },
    height: {
      type: [String, Number],
      default: "120px",
    },
    canEdit: {
      type: Boolean,
      default: true,
    },
    single: {
      type: Boolean,
      default: false,
    },
  },
  emits: ["update:modelValue"],
  data() {
    return {
      fileDialog: {
        show: false,
        index: -1,
        customName: "",
        description: "",
        originalName: "",
        isNew: false,
        pendingFiles: [],
      },
    };
  },

  methods: {
    // Attachment
    triggerFileInput() {
      this.$refs?.fileInput.click();
    },
    handleFileSelect(e) {
      this.processFiles(Array?.from(e.target?.files));
    },
    handleDrop(e) {
      this.processFiles(Array?.from(e.dataTransfer?.files));
    },
    processFiles(files) {
      if (files?.length === 0) return;

      var newFiles = [];
      for (const file of files) {
        if (!this.single) {
          newFiles?.push({
            fileObj: file,
            name: file?.name,
            customName: file?.name?.split(".")[0],
            description: "",
            type: file?.name?.split(".").pop().toLowerCase(),
            size: (file?.size / 1024 / 1024)?.toFixed(2) + "MB",
          });
          this.$emit("update:modelValue", [...this.modelValue, ...newFiles]);
        } else {
          newFiles = [];
          newFiles?.push({
            fileObj: file,
            name: file?.name,
            customName: file?.name?.split(".")[0],
            description: "",
            type: file?.name?.split(".").pop().toLowerCase(),
            size: (file?.size / 1024 / 1024)?.toFixed(2) + "MB",
          });
          this.$emit("update:modelValue", [...newFiles]);
        }
      }

      this.$snack("add", { message: "تم اضافة الملفات" });

      if (this.$refs?.fileInput) {
        this.$refs.fileInput.value = "";
      }

      // this.fileDialog.pendingFiles = files;
      // this.processNextFiles();
    },
    // processNextFiles() {
    //   if (this.fileDialog?.pendingFiles?.length === 0) {
    //     if (this.$refs?.fileInput) {
    //       this.$refs.fileInput.value = "";
    //     }
    //     return;
    //   }
    //   const file = this.fileDialog?.pendingFiles[0];
    //   this.fileDialog.index = -1;
    //   this.fileDialog.originalName = file?.name;
    //   this.fileDialog.customName = file?.name?.split(".")[0];
    //   this.fileDialog.description = "";
    //   this.fileDialog.isNew = true;
    //   this.fileDialog.show = true;
    // },
    async saveFileDetails() {
      // if (this.fileDialog?.isNew) {
      //   const file = this.fileDialog?.pendingFiles?.shift();

      //   this.modelValue?.push({
      //     fileObj: file,
      //     name: file?.name,
      //     customName: this.fileDialog?.customName || file?.name,
      //     description: this.fileDialog?.description,
      //     type: file?.type?.includes("pdf")
      //       ? "pdf"
      //       : file?.type?.includes("image")
      //       ? "image"
      //       : "doc",
      //     size: (file?.size / 1024 / 1024)?.toFixed(2) + "MB",
      //   });

      //   this.fileDialog.show = false;
      //   setTimeout(() => {
      //     this.processNextFiles();
      //   }, 300);
      // } else {
      if (await this.$validate(this.$refs["file_data"])) {
        const newAttachments = [...this.modelValue];
        const attachment = { ...newAttachments[this.fileDialog?.index] };
        attachment.customName = this.fileDialog?.customName;
        attachment.description = this.fileDialog?.description;

        newAttachments[this.fileDialog?.index] = attachment;

        this.$emit("update:modelValue", newAttachments);

        this.fileDialog.show = false;
      }
      // }
    },

    editFileDetails(index) {
      const file = this.modelValue[index];
      this.fileDialog.index = index;
      this.fileDialog.originalName = file?.name;
      this.fileDialog.customName = file?.customName;
      this.fileDialog.description = file?.description;
      this.fileDialog.isNew = false;
      this.fileDialog.show = true;
    },
    addAttachment() {
      this.modelValue.push({
        name: "",
        file: null,
        description: "",
      });
    },

    removeAttachment(index) {
      const newAttachments = [...this.modelValue];
      newAttachments.splice(index, 1);
      this.$emit("update:modelValue", newAttachments);
    },

    fileConfig(ext) {
      if (ext) {
        const iconMap = {
          pdf: "mdi-file-pdf-box",
          doc: "mdi-file-word-box",
          docx: "mdi-file-word-box",
          xls: "mdi-file-excel-box",
          xlsx: "mdi-file-excel-box",
          jpg: "mdi-file-image",
          jpeg: "mdi-file-image",
          png: "mdi-file-image",
          zip: "mdi-file-zip-box",
          rar: "mdi-file-zip-box",
        };
        const colorMap = {
          pdf: "#E53935",
          doc: "#1e88e5",
          docx: "#1e88e5",
          xls: "#43A047",
          xlsx: "#43A047",
          jpg: "#FB8C00",
          jpeg: "#FB8C00",
          png: "#FB8C00",
          zip: "#6D4C41",
          rar: "#6D4C41",
        };
        return {
          icon: iconMap[ext] || "mdi-file-document-outline",
          color: colorMap[ext] || "grey",
        };
      }
    },
    // getFileIcon(t) {
    //   const icons = {
    //     pdf: "mdi-file-pdf-box",
    //     doc: "mdi-file-word",
    //     image: "mdi-file-image",
    //   };
    //   return icons[t] || "mdi-file";
    // },

    // getFileColor(t) {
    //   const icons = {
    //     pdf: "red",
    //     doc: "blue",
    //     image: "green",
    //   };
    //   return icons[t] || "grey";
    // },

    openFile(file) {
      if (file?.fileObj) {
        const url = URL.createObjectURL(file?.fileObj);
        window.open(url, "_blank");
      } else {
        this.$alert("error", { message: "لا يمكن فتح الملف" });
      }
    },
    // EndAttachment
  },
};
</script>

<style scoped>
.upload-area {
  display: flex;
  flex-direction: column;
  justify-content: center;
  height: 100%;
  border: 2px dashed #ccc;
  border-radius: 8px;
  padding: 16px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
  background: #fff;
}

.upload-area:hover {
  border-color: #1976d2;
  background: #e3f2fd;
}

.attachment-card {
  border-color: #e0e0e0;
  background: #fff;
  /* transition: all 0.2s ease; */
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
}
/* .attachment-card:not(:focus) {
  border-color: #e0e0e0;
  background: #fff;
} */
.attachment-card:hover {
  border-color: #1976d2;
  /* background-color: #f5f9ff;
  transform: translateY(-1px);
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.5); */
  background-color: #f0f7ff;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(25, 118, 210, 0.15);
}
.file-icon-hover {
  transition: transform 0.2s;
  cursor: pointer;
}
.file-icon-hover:hover {
  transform: scale(1.15);
}
.delete-btn {
  opacity: 0;
  transition: all 0.2s;
}
.delete-btn:hover {
  color: red !important;
  transform: scale(1.15);
}
.attachment-card:hover .delete-btn {
  opacity: 1;
}
</style>
