<template>
  <!-- Active College / Institution Switcher (VQA-006 & VQA-018 responsive fix) -->
  <v-menu v-if="loaded && currentInstitution" offset="8" location="bottom end">
    <template #activator="{ props }">
      <v-btn
        v-bind="props"
        variant="tonal"
        color="primary"
        size="small"
        rounded="lg"
        class="inst-switcher-btn"
        :aria-label="getOrgName(currentInstitution)"
        :title="getOrgName(currentInstitution)"
      >
        <v-icon size="17" class="flex-shrink-0">mdi-domain</v-icon>
        <span class="inst-switcher-label d-none d-lg-inline ms-1 text-truncate">
          {{ getOrgName(currentInstitution) }}
        </span>
        <v-icon size="15" class="d-none d-lg-inline ms-1 flex-shrink-0">mdi-chevron-down</v-icon>
      </v-btn>
    </template>
    <v-card min-width="250" rounded="lg" class="navbar-profile-card">
      <div class="px-3 py-2 border-b text-caption font-weight-bold text-medium-emphasis">
        {{ getOrgName(currentInstitution) }}
      </div>
      <v-list density="compact" nav class="pa-2">
        <v-list-item
          v-for="org in institutions"
          :key="org.id"
          :active="org.id === currentInstitution?.id"
          color="primary"
          rounded="lg"
          @click="switchOrg(org)"
        >
          <v-list-item-title class="font-weight-medium">{{ getOrgName(org) }}</v-list-item-title>
          <v-list-item-subtitle v-if="getSystemTypeLabel(org)" class="text-caption">
            {{ getSystemTypeLabel(org) }}
          </v-list-item-subtitle>
          <template #append>
            <v-icon v-if="org.id === currentInstitution?.id" color="primary" size="18">mdi-check</v-icon>
          </template>
        </v-list-item>
      </v-list>
    </v-card>
  </v-menu>
</template>

<script>
export default {
  name: "InstitutionSwitcher",
  computed: {
    institutions() {
      return this.$institution?.states?.institutions || [];
    },
    currentInstitution() {
      return this.$institution?.states?.currentInstitution || null;
    },
    loaded() {
      return Boolean(this.$institution?.states?.loaded);
    },
    isEnglish() {
      return this.$i18n?.locale === "en";
    },
  },

  methods: {
    getOrgName(org) {
      if (!org) return "";
      if (this.isEnglish) {
        return org.name_en || org.name_ar || org.name || "";
      }
      return org.name_ar || org.name || org.name_en || "";
    },
    getSystemTypeLabel(org) {
      if (!org) return "";
      const raw = String(org.system_type_display || org.system_type || "").trim();
      if (!raw) return "";
      const lower = raw.toLowerCase();
      if (
        raw === "النظام الجامعي" ||
        lower === "university" ||
        lower === "university system"
      ) {
        return this.isEnglish ? "University System" : "النظام الجامعي";
      }
      if (
        raw === "النظام المدرسي" ||
        lower === "school" ||
        lower === "school system"
      ) {
        return this.isEnglish ? "School System" : "النظام المدرسي";
      }
      return raw;
    },
    switchOrg(org) {
      this.$institution.switchInstitution(org);
      const child = this.$route?.matched;
      if (child.length > 2) {
        this.$router.push({ name: child[1].name || "/" });
      }
      this.$emit("changed", org);
    },
  },
};
</script>

<style scoped>
.inst-switcher-btn {
  min-width: 34px !important;
  height: 34px !important;
  padding-inline: 8px !important;
  font-weight: 600 !important;
  letter-spacing: 0 !important;
}

.inst-switcher-label {
  max-width: 140px;
  display: inline-block;
  vertical-align: middle;
}

@media (max-width: 600px) {
  .inst-switcher-btn {
    width: 32px !important;
    min-width: 32px !important;
    height: 32px !important;
    padding-inline: 0 !important;
  }
}
</style>
