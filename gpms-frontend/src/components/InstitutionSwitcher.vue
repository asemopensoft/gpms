<template>

  <v-menu v-if="loaded && $state?.fk_user_type == 5 && currentInstitution">
    <template #activator="{ props }">
      <v-btn
        v-bind="props"
        block
        class="justify-space-between"
        max-width="180px"
        min-width="140px"
      >
        <span dir="ltr">
          {{ currentmychieldren?.name }}
        </span>
        <v-icon class="mx-1">mdi-chevron-down</v-icon>
      </v-btn>
    </template>
    <v-list>
      <v-list-item v-for="stu in mychieldren" :key="stu.id" @click="switchChild(stu)">
        <v-list-item-title>{{ stu.name }}</v-list-item-title>
        <template #append>
          <v-icon v-if="stu.id === currentmychieldren?.id" color="primary"
            >mdi-check</v-icon
          >
        </template>
      </v-list-item>
    </v-list>
  </v-menu>
  <v-menu v-if="loaded && currentInstitution">
    <template #activator="{ props }">
      <v-btn
        v-bind="props"
        block
        class="justify-space-between"
        max-width="180px"
        min-width="140px"
      >
        <span style="text-wrap">
          {{ currentInstitution?.name }}
        </span>
        <v-icon class="mx-1">mdi-chevron-down</v-icon>
      </v-btn>
    </template>
    <v-list>
      <v-list-item v-for="org in institutions" :key="org.id" @click="switchOrg(org)">
        <v-list-item-title class="font-weight-medium">{{ org.name }}</v-list-item-title>
        <v-list-item-subtitle v-if="org.system_type_display" class="text-caption">
          {{ org.system_type_display }}
        </v-list-item-subtitle>
        <template #append>
          <v-icon v-if="org.id === currentInstitution?.id" color="primary"
            >mdi-check</v-icon
          >
        </template>
      </v-list-item>
    </v-list>
  </v-menu>
  <v-skeleton-loader v-else type="button" />
</template>

<script>
export default {
  name: "InstitutionSwitcher",
  computed: {
    institutions() {
      return this.$institution.states.institutions;
    },
    mychieldren() {
      return this.$institution.states.children;
    },
    currentInstitution() {
      return this.$institution.states.currentInstitution;
    },
    currentmychieldren() {
      return this.$institution.states.currentChild;
    },
    currentName() {
      return this.currentInstitution?.name || "+++";
    },
    loaded() {
      return this.$institution.states?.loaded || "+22++";
    },
  },

  methods: {
    switchOrg(org) {
      this.$institution.switchInstitution(org);
      const child = this.$route?.matched;
      if (child.length > 2) {
        this.$router.push({ name: child[1].name || "/" });
      }
      this.$emit("changed", org);
    },
    switchChild(stu) {
      this.$institution.switchChildren(stu);
      const child = this.$route?.matched;
      if (child.length > 2) {
        this.$router.push({ name: child[1].name || "/" });
      }
      this.$emit("changed", stu);
    },
  },
};
</script>
<style scoped>
span {
  overflow-wrap: break-word;
  text-wrap: wrap;
}
</style>
