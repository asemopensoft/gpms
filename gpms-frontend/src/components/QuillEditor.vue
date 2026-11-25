<template>
  <div class="editor-container">
    <div ref="editor" class="quill-editor-surface"></div>
  </div>
</template>

<script>
import Quill from "quill";
import "quill/dist/quill.snow.css";

const TOOLBAR_PRESETS = {
  minimal: [["strike", "underline", "italic", "bold"]],
  basic: [
    ["strike", "underline", "italic", "bold"],
    [{ list: "ordered" }, { list: "bullet" }],
    ["link", "image"],
  ],
  full: [
    ["strike", "underline", "italic", "bold"],
    [{ header: [1, 2, 3, false] }],
    [{ list: "ordered" }, { list: "bullet" }],
    [{ script: "sub" }, { script: "super" }],
    [{ indent: "-1" }, { indent: "+1" }],
    [{ direction: "rtl" }],
    [{ size: ["small", false, "large", "huge"] }],
    [{ color: [] }, { background: [] }],
    [{ font: [] }],
    [{ align: [] }],
    ["link", "image", "video", "formula"],
    ["clean"],
  ],
};

export default {
  name: "QuillEditor",
  props: {
    modelValue: { type: String, default: undefined },
    content: { type: String, default: undefined },
    contentType: { type: String, default: "html" },
    theme: { type: String, default: "snow" },
    toolbar: { type: [String, Array, Object], default: "" },
    toolbarType: { type: String, default: "basic" },
    customToolbar: { type: Array, default: () => [] },
    placeholder: { type: String, default: "" },
    readOnly: { type: Boolean, default: false },
  },
  emits: ["update:modelValue", "update:content"],
  computed: {
    currentValue() {
      if (this.content !== undefined && this.content !== null) {
        return this.content;
      }
      return this.modelValue ?? "";
    },
  },
  watch: {
    currentValue(newVal) {
      if (!this.quill) return;
      const normalized = newVal || "";
      if (this.quill.root.innerHTML !== normalized) {
        this.quill.root.innerHTML = normalized;
      }
    },
    readOnly(val) {
      if (this.quill) {
        this.quill.enable(!val);
      }
    },
  },
  mounted() {
    let selectedToolbar;
    if (Array.isArray(this.toolbar)) {
      selectedToolbar = this.toolbar;
    } else if (typeof this.toolbar === "string" && TOOLBAR_PRESETS[this.toolbar]) {
      selectedToolbar = TOOLBAR_PRESETS[this.toolbar];
    } else if (this.toolbarType === "custom" && this.customToolbar.length > 0) {
      selectedToolbar = this.customToolbar;
    } else {
      selectedToolbar = TOOLBAR_PRESETS[this.toolbarType] || TOOLBAR_PRESETS.basic;
    }

    this.quill = new Quill(this.$refs.editor, {
      theme: this.theme,
      readOnly: this.readOnly,
      placeholder: this.placeholder,
      modules: {
        toolbar: selectedToolbar,
      },
    });

    if (this.currentValue) {
      this.quill.root.innerHTML = this.currentValue;
    }

    this.quill.on("text-change", () => {
      const htmlContent = this.quill.root.innerHTML;
      this.$emit("update:modelValue", htmlContent);
      this.$emit("update:content", htmlContent);
    });
  },
  beforeUnmount() {
    this.quill = null;
  },
};
</script>

<style scoped>
.editor-container {
  display: flex;
  flex-direction: column;
  width: 100%;
  max-width: 100%;
  height: 100%;
  padding: 10px;
}

.quill-editor-surface {
  flex: 1;
  border-radius: var(--radius-md, 8px);
  min-height: 200px;
  width: 100%;
  max-width: 100%;
  border: 1px solid rgba(var(--v-border-color), 0.2);
  position: relative;
  background: rgb(var(--v-theme-surface));
  color: rgb(var(--v-theme-on-surface));
  overflow-y: auto;
  box-sizing: border-box;
}
</style>
