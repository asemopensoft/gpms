<template>
  <v-card class="pa-0 ma-0" elevation="0" :loading="loading['search_btn']">
    <!-- <VTabs
      v-if="!isUpdate"
      v-model="search_mode"
      density="compact"
      class="mx-2"
      color="primary"
      grow
      @update:modelValue="emptyData()"
    >
      <VTab value="1">
        <v-icon start>mdi-card-account-details</v-icon>
        {{ $t("academic_no") }}
      </VTab>
      <VTab value="2">
        <v-icon start>mdi-filter</v-icon>
        {{ $t("filter") }}
      </VTab>
    </VTabs> 
      <VDivider class="pa-0 mx-2 mb-2"></VDivider> -->
    <div v-if="!hideSearch">
      <v-window v-model="search_mode">
        <v-window-item value="1">
          <v-form ref="search_field d-flex">
            <v-row class="align-center">
              <v-col class="flex-grow-1 py-2">
                <v-text-field
                  :model-value="modelValue"
                  type="number"
                  variant="outlined"
                  density="compact"
                  prepend-inner-icon="mdi-magnify"
                  hideDetails
                  :label="$t('academic_no')"
                  :rules="[$required]"
                  @update:model-value="updateValue"
                  @keypress.prevent.enter="getStudent"
                  v-bind="inputAttrs"
                >
                  <template #append-inner>
                    <v-tooltip location="top" open-delay="200">
                      <template #activator="{ props }">
                        <!-- <v-btn
                          v-bind="props"
                          icon="mdi-filter-variant"
                          color="primary"
                          variant="text"
                          density="comfortable"
                          class="rounded-lg"
                          :label="$t('filter_students')"
                          @click="student_dialog = true"
                        >
                        </v-btn> -->
                        <v-icon
                          v-bind="props"
                          color="primary"
                          @click="student_dialog = true"
                        >
                          mdi-filter-variant
                        </v-icon>
                      </template>
                      {{ $t("search_student") }}
                    </v-tooltip>
                  </template>
                </v-text-field>
              </v-col>
              <!-- <v-col cols="auto" class="pe-3">
                <v-tooltip location="top" open-delay="200">
                  <template #activator="{ props }">
                    <v-btn
                      v-bind="props"
                      icon="mdi-filter-variant"
                      color="primary"
                      variant="outlined"
                      density="comfortable"
                      class="rounded-lg"
                      :label="$t('filter_students')"
                      @click="student_dialog = true"
                    >
                    </v-btn>
                  </template>
                  {{ $t("search_student") }}
                </v-tooltip>
              </v-col> -->
            </v-row>
          </v-form>
          <v-col class="py-0">
            <custom-btn
              type="show"
              width="100%"
              icon="mdi-account-search"
              :label="$t('search')"
              :loading="loading['search_btn']"
              :disabled="!modelValue"
              @click="getStudent()"
              v-bind="btnAttrs"
            ></custom-btn>
          </v-col>
        </v-window-item>
        <v-window-item value="2"></v-window-item>
      </v-window>
    </div>
    <v-expand-transition>
      <div
        v-show="found_student?.id && modelValue && !loading['search_btn']"
        :class="{ 'pt-7': !hideSearch }"
      >
        <slot name="viewData">
          <v-card variant="flat" density="compact" class="mb-4 mx-3 border">
            <v-card-title
              class="text-subtitle-1 bg-grey-lighten-4 d-flex justify-space-between align-center"
            >
              <div class="py-2">
                <v-icon start size="small" color="success">{{ icon }}</v-icon>
                {{ $t("student_details") }}
              </div>
              <v-btn
                v-if="!isUpdate"
                icon
                variant="text"
                size="x-small"
                @click="emptyData()"
              >
                <v-icon size="small">mdi-close</v-icon></v-btn
              >
            </v-card-title>
            <v-card-text class="pt-4">
              <div class="d-flex align-center mb-3">
                <v-avatar size="48" color="primary" variant="tonal">
                  <span class="text-h6 font-weight-bold">
                    <v-icon>mdi-account</v-icon>
                  </span>
                </v-avatar>
                <div class="ms-3 w-100">
                  <div class="text-h6">
                    {{ found_student?.fk_student__full_name_ar }}
                  </div>
                  <div class="text-capitalize text-grey font-mono">
                    <span>{{ found_student?.fk_student__academice_no }}</span>
                    <v-icon size="x-small">mdi-circle-small</v-icon>
                    <v-chip
                      size="x-small"
                      density="comfortable"
                      color="primary"
                      class="text-caption"
                    >
                      <span class="text-caption">{{
                        `${found_student?.fk_study_system__name_ar} ( ${found_student?.student_semester_status_display} )`
                      }}</span>
                    </v-chip>
                  </div>
                </div>
              </div>
              <v-divider class="mb-3" />
              <v-row dense>
                <v-col cols="6">
                  <div class="text-caption text-grey">
                    {{ $t("college") }}
                  </div>
                  <v-chip size="x-small" color="secondary" variant="flat">
                    <span class="text-caption">
                      {{ found_student?.fk_college__name_ar }}
                    </span>
                  </v-chip>
                </v-col>
                <v-col cols="auto">
                  <div class="text-caption text-grey">
                    {{ $t("specialization") }}
                  </div>
                  <div class="text-body-2 my-auto">
                    {{ found_student?.fk_batch__fk_specialization__name_ar }}
                  </div>
                </v-col>
                <v-col cols="6">
                  <div class="text-caption text-grey">{{ $t("level") }}</div>
                  <div class="text-body-2">
                    {{ found_student?.semester?.level_display }}
                  </div>
                </v-col>
                <v-col cols="6">
                  <div class="text-caption text-grey">
                    {{ $t("semester") }}
                  </div>
                  <div class="text-body-2">
                    {{ found_student?.semester?.semester_display }}
                  </div>
                </v-col>
              </v-row>
            </v-card-text>
          </v-card>
          <slot name="view-fields">
            <div v-if="fieldsAttrs?.data">
              <v-divider class="mt-3 mb-1"></v-divider>
              <fields v-bind="fieldsAttrs" />
            </div>
          </slot>
        </slot>
      </div>
    </v-expand-transition>
    <v-alert
      v-if="search_error"
      type="error"
      variant="tonal"
      density="compact"
      class="mb-4 ma-2"
      closable
      @click:close="search_error = ''"
    >
      {{ search_error }}
    </v-alert>
    <div v-if="!(found_student?.id && modelValue)" class="text-center pa-8">
      <v-icon size="64" color="grey-lighten-1">mdi-account-search</v-icon>
      <div class="text-h6 text-grey">{{ $t("search_for_a_student") }}</div>
      <div class="text-caption text-grey">
        {{ $t("filter_mode_msg") }}
      </div>
    </div>
  </v-card>

  <custom-dialog v-model="student_dialog" width="80vw" height="70vh">
    <template v-slot>
      <v-container>
        <maleFemaleStudentsView :actions="false"></maleFemaleStudentsView>
      </v-container>
    </template>
  </custom-dialog>
</template>
<script>
export default {
  props: {
    data: { type: Object, default: {} },
    modelValue: {
      type: String,
      required: true,
    },
    hideSearch: {
      type: Boolean,
      default: false,
    },
    fieldUrl: {
      type: String,
      default: "",
    },
    icon: {
      type: String,
      default: "mdi-check-circle",
    },
    inputAttrs: Object,
    btnAttrs: Object,
    fieldsAttrs: Object,
  },
  emits: ["update:modelValue"],
  data() {
    return {
      found_student: {},
      loading: {},

      subjects_list: [],

      student_dialog: false,

      search_mode: "1",
      search_error: "",
      url_student: "student-affairs/student-semester/",
      // url_student: "student-affairs/student-subject/",
    };
  },
  computed: {},
  methods: {
    async getStudent() {
      try {
        if (
          this.modelValue ||
          (await this.$validate(this.$refs["search_field"]))
        ) {
          this.loading["search_btn"] = true;
          this.search_error = "";
          const filters = [
            {
              field: "fk_student_level__fk_student_batch__academic_no",
              value: this.modelValue,
            },
            {
              field: "fk_semester__fk_level__is_current",
              value: true,
            },
            {
              field: "fk_semester__is_current",
              value: true,
            },
          ];

          await this.$axios
            ?.post(this.url_student + "filter/", {
              filters,
            })
            .then((response) => {
              const res = response?.data?.data;
              if (res?.length) {
                this.found_student = res.at(-1) || {};
                console.log(this.found_student);
                // this.fieldsAttrs?.data?.fk_student = response.data[0]?.id;
                this.$emit("founded", this.found_student);
                this.$emit("ready", this.found_student);
              } else {
                this.search_error = `لا يوجد طالب بهذا الرقم الاكاديمي  \" ${this.modelValue} \"`;
              }
            });
        }
      } finally {
        this.loading["search_btn"] = false;
      }
    },

    async updateValue(value) {
      this.$emit("update:modelValue", value);
      this.emptyData();
      if (typeof this.inputAttrs?.update == "function") {
        this.inputAttrs.update(value);
      }
    },

    emptyData() {
      this.found_student = {};
      this.search_error = "";

      this.$emit("empty", this.found_student);
    },
  },
};
</script>
