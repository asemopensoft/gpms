<template>
  <!-- added by samer -->
  <v-col :cols="12" :lg="cols" :md="cols" class="py-2" v-if="!state.print">
    <v-text-field
      v-model="value"
      :clearable="clearable"
      :label="label + (isRequired ? '   *' : '')"
      density="compact"
      variant="outlined"
      :rounded="$attrs?.rounded ? 'xl' : 's'"
      class="no-autofill-bg my-0"
      aria-autocomplete="off"
      @append-outer-icon-click="append_click"
      @keydown="handleTab"
      @keydown.tab.prevent="keyTab"
      v-bind="$attrs"
    >
      <template v-slot:prepend-inner>
        <v-menu v-model="show_color_picker" :close-on-content-click="false">
          <template v-slot:activator="{ props }">
            <v-icon v-bind="props">
              {{ $attrs?.icon ? $attrs?.icon : "mdi-palette" }}
            </v-icon>
          </template>
          <v-color-picker v-model="value" show-swatches :modes="['hexa']">
          </v-color-picker>
        </v-menu>
      </template>
      <template v-slot:append-inner>
        <v-icon
          v-if="value"
          :color="value"
          size="x-large"
          style="opacity: 1"
          @click="show_color_picker = true"
        >
          mdi-square-rounded
        </v-icon>
      </template>
    </v-text-field>
  </v-col>
</template>
<script setup>
import { state } from "@/../src/store/state";
</script>
<script>
export default {
  props: {
    cols: {
      type: [String],
      default: "12",
    },
    append_click: Function,
    modelValue: {
      type: [Number, String],
      default: null,
    },

    clearable: {
      type: Boolean,
      default: true,
    },
    label: {
      type: String,
      default: "",
    },

    keyTab: {
      type: Function,
      default: () => {},
    },
  },
  data() {
    return {
      isRequired: false,
      show_color_picker: false,
    };
  },
  created() {
    if (this.rules)
      this.$attrs?.rules?.forEach((e) => {
        if (typeof e === "function")
          if (e() == "حقل مطلوب" || e() === "Required Field")
            this.isRequired = true;
      });
  },
  computed: {
    value: {
      get() {
        return this.modelValue;
      },
      set(value) {
        this.$emit("update:modelValue", value);
      },
    },
  },
  methods: {
    keyTab(event) {
      this.keyTab(event);
    },
    updateDate(newValue) {
      this.$emit("update:modelValue", newValue);
    },
    handleTab(event) {
      if (event.key === "Enter" && event.shiftKey) {
        event.preventDefault();
      }

      if (event.key === "Tab") {
        event.preventDefault();
        const focusableElements = "input,button,select,a[href]";
        const elements = Array.from(
          document.querySelectorAll(focusableElements)
        ).filter((el) => !el.disabled && el.tabIndex >= 0);
        const index = elements.indexOf(event.target);

        if (index > -1 && index < elements.length - 1) {
          const nextElement = event.shiftKey
            ? elements[index - 1]
            : elements[index + 1];
          nextElement.focus();
        }
      }
    },
  },
};
</script>

<style scoped>
/* Style to prevent autofill background color changes */
.no-autofill-bg input:-webkit-autofill,
.no-autofill-bg input:-webkit-autofill:hover,
.no-autofill-bg input:-webkit-autofill:focus,
.no-autofill-bg input:-webkit-autofill:active {
  -webkit-text-fill-color: inherit !important;
  transition: background-color 5000s ease-in-out 0s !important;
  -webkit-box-shadow: 0 0 0 1000px transparent inset !important;
  box-shadow: 0 0 0 1000px transparent inset !important;
}
.v-messages__message {
  font-size: 10px;
}
</style>
