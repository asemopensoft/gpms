<template>
  <div class="editor-container">
    <div ref="editor" style="min-height: 200px"></div>
  </div>
</template>
<script>
export default {
  name: "QuillEditor",
  props: {
    modelValue: { type: String, default: "" },
    theme: { type: String, default: "snow" },
    toolbarType: { type: String, default: "basic" },
    customToolbar: { type: Array, default: () => [] },
  },

  mounted() {
    const toolbarOption = {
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
    let selectedToolbar =
      toolbarOption[this.toolbarType] || toolbarOption.basic;

    if (this.toolbarType === "custom" && this.customToolbar.length > 0) {
      selectedToolbar = this.customToolbar;
    }

    this.quill = new Quill(this.$refs.editor, {
      theme: this.theme,
      modules: {
        toolbar: selectedToolbar,
      },
    });
    if (this.modelValue) {
      this.quill.root.innerHTML = this.modelValue;
    }
    this.quill.on("text-change", () => {
      const htmlContent = this.quill.root.innerHTML;
      this.$emit("update:modelValue", htmlContent);
    });
  },
};
``;
</script>

<style scoped>
.editor-container {
  display: flex;
  flex-direction: column;
  width: 100%;
  height: 100%;
  padding: 10px;
}
div[ref="editor"] {
  flex: 1;
  border-radius: 10px;
  min-height: 400px;
  height: 100%;
  width: 100%;
  border: 1px solid #ccc;
  position: relative;
  background: #fff;
  z-index: 999999;
  overflow-y: auto;
  box-sizing: border-box;
}
.editor-container,
div[ref="editor"] {
  max-width: 100%;
}
</style>