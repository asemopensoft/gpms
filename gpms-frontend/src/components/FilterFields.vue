<template>
  <fieldset
    v-bind="$attrs"
    class="border pa-2 mb-4 rounded w-100"
    :class="{
      'disabled-row': $attrs?.disabled,
      'd-flex justify-center': $attrs?.placeholder,
    }"
    :style="{ height: $attrs?.placeholder ? '7cm' : '' }"
  >
    <legend class="px-2">
      <slot name="legend">
        {{ label || $t("show_fields") }}
      </slot>
    </legend>
    <slot v-if="$attrs?.placeholder" name="placeholder">
      <div v-if="$attrs?.loading" class="d-flex justify-center align-center">
        <div class="text-center mb-5 mt-3">
          <v-progress-circular indeterminate="" color="primary" size="55">
          </v-progress-circular>
          <p class="mt-4 text-medium-emphasis">{{ $t("fetching_data") }}</p>
        </div>
      </div>
      <div
        v-else
        class="d-flex justify-center align-center"
        style="height: 100%"
      >
        <div class="text-center mb-5 mt-3">
          <v-icon size="55" color="grey-lighten-1">mdi-filter-variant</v-icon>
          <p class="text-grey-lighten-1 mt-2">
            {{ $t("please_fill_the_filter_fields") }}
          </p>
        </div>
      </div>
    </slot>
    <slot v-else>
      <v-row class="align-center">
        <slot name="fields"> </slot>
      </v-row>
    </slot>
  </fieldset>
</template>
<script>
export default {
  props: {
    label: { type: String, default: false },
    form_ref: String,
  },
  data() {
    return {};
  },
  async created() {},
  computed: {},
  methods: {},
};
</script>
