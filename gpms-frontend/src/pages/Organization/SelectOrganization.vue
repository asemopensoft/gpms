<template>
  <div class="select-org-shell app-bg">
    <v-row no-gutters class="fill-height split-layout">
      <!-- Right side (First in RTL): Interactive Content -->
      <v-col
        cols="12"
        md="7"
        lg="6"
        class="interactive-panel d-flex flex-column bg-surface position-relative"
      >
        <!-- Main Auth Form Container -->
        <div
          class="flex-grow-1 d-flex align-center justify-center pa-6 pa-md-12 w-100"
        >
          <div
            class="content-wrapper w-100 d-flex flex-column"
            style="max-width: 520px; max-height: 90vh"
          >
            <!-- Main Header Area -->
            <div class="mb-8 text-center flex-shrink-0">
              <!-- Mobile Logo (hidden on desktop) -->
              <div class="d-md-none logo-box-mobile mx-auto mb-6">
                <v-img
                  v-if="orgLogo"
                  :src="orgLogo"
                  height="64"
                  width="64"
                  class="rounded-lg mx-auto"
                />
                <v-icon v-else size="40" color="primary">mdi-domain</v-icon>
              </div>

              <!-- Welcome Chip -->
              <div class="d-flex justify-center mb-3">
                <v-chip
                  size="small"
                  color="primary"
                  variant="tonal"
                  class="font-weight-bold px-4"
                >
                  <v-icon start size="16">mdi-hand-wave</v-icon>
                  {{
                    $i18n.locale === "ar" ? "مرحباً بك مجدداً" : "Welcome back"
                  }}
                </v-chip>
              </div>

              <!-- Large Form Title (Theme-safe on-surface color for Light & Dark modes) -->
              <h1
                class="text-h5 text-md-h4 font-weight-black mb-2 text-on-surface"
                style="line-height: 1.3; letter-spacing: -0.5px"
              >
                {{
                  $i18n.locale === "ar"
                    ? "اختيار المؤسسة"
                    : "Select Organization"
                }}
              </h1>

              <!-- Subtitle -->
              <p
                class="text-body-1 text-medium-emphasis"
                style="line-height: 1.6"
              >
                {{
                  $i18n.locale === "ar"
                    ? "يرجى تحديد بيئة العمل للمتابعة إلى نظامك"
                    : "Please select a workspace to continue to your system"
                }}
              </p>
            </div>

            <!-- Loading State -->
            <div v-if="loading" class="text-center py-12">
              <v-progress-circular
                indeterminate
                color="primary"
                size="64"
                width="5"
                class="mb-6"
              ></v-progress-circular>
              <div class="text-h6 font-weight-medium text-medium-emphasis">
                {{
                  $i18n.locale === "ar"
                    ? "جاري تحميل المؤسسات..."
                    : "Loading organizations..."
                }}
              </div>
            </div>

            <!-- Error State -->
            <v-alert
              v-else-if="error"
              type="error"
              variant="tonal"
              rounded="xl"
              class="mb-0 pa-6 flat-alert"
            >
              <div class="d-flex flex-column align-center text-center">
                <v-icon size="48" class="mb-4">mdi-alert-circle-outline</v-icon>
                <div class="text-h6 font-weight-bold mb-2">
                  {{
                    $i18n.locale === "ar"
                      ? "حدث خطأ أثناء تحميل المؤسسات"
                      : "Failed to load organizations"
                  }}
                </div>
                <v-btn
                  variant="outlined"
                  color="error"
                  class="mt-4 flat-btn"
                  rounded="pill"
                  @click="retryLoad"
                >
                  <v-icon start>mdi-refresh</v-icon>
                  {{ $i18n.locale === "ar" ? "إعادة المحاولة" : "Retry" }}
                </v-btn>
              </div>
            </v-alert>

            <!-- Empty State -->
            <div
              v-else-if="institutions.length === 0 && !loading"
              class="text-center py-12 px-4 rounded-lg"
              style="
                background-color: rgba(var(--v-theme-primary), 0.02);
                border: 2px dashed rgba(var(--v-theme-primary), 0.15);
              "
            >
              <v-icon
                size="64"
                color="primary"
                class="mb-6"
                style="opacity: 0.4"
                >mdi-folder-alert-outline</v-icon
              >
              <h3 class="text-h6 font-weight-bold mb-2">
                {{
                  $i18n.locale === "ar"
                    ? "لا توجد مؤسسات لحسابك"
                    : "No organizations for your account"
                }}
              </h3>
              <p class="text-body-2 text-medium-emphasis mb-8">
                {{
                  $i18n.locale === "ar"
                    ? "تواصل مع الإدارة لإضافة صلاحيات الدخول لمؤسستك"
                    : "Contact your administrator to assign an organization"
                }}
              </p>
              <v-btn
                color="primary"
                variant="flat"
                height="52"
                rounded="pill"
                class="px-8 text-body-1 font-weight-bold"
                elevation="0"
                @click="handleLogout"
                style="letter-spacing: 0; text-transform: none"
              >
                <v-icon start size="20" class="me-2">mdi-logout</v-icon>
                {{ $i18n.locale === "ar" ? "تسجيل الخروج" : "Logout" }}
              </v-btn>
            </div>

            <!-- Organization List -->
            <template v-else>
              <!-- Type Filter Tabs (Vibrant Segmented Control) -->
              <div
                v-if="availableTypes.length > 1"
                class="pa-1 rounded-lg mb-6 flex-shrink-0"
                style="background-color: rgba(var(--v-theme-primary), 0.06)"
              >
                <v-tabs
                  v-model="selectedTypeTab"
                  color="transparent"
                  height="44"
                  hide-slider
                  grow
                  class="bg-transparent"
                >
                  <v-tab
                    value="all"
                    class="tab-item rounded font-weight-bold transition-ease"
                    :class="
                      selectedTypeTab === 'all'
                        ? 'bg-primary text-white elevation-2'
                        : 'text-primary hover-bg-primary'
                    "
                    :ripple="false"
                  >
                    <v-icon start size="18">mdi-apps</v-icon>
                    {{ $i18n.locale === "ar" ? "الكل" : "All" }}
                  </v-tab>
                  <v-tab
                    v-for="t in availableTypes"
                    :key="t.typeLabel"
                    :value="t.typeLabel"
                    class="tab-item rounded font-weight-bold transition-ease"
                    :class="
                      selectedTypeTab === t.typeLabel
                        ? 'bg-primary text-white elevation-2'
                        : 'text-primary hover-bg-primary'
                    "
                    :ripple="false"
                  >
                    <v-icon start size="18">{{ t.icon }}</v-icon>
                    {{ t.typeLabel }}
                    <v-chip
                      size="x-small"
                      variant="flat"
                      :color="
                        selectedTypeTab === t.typeLabel
                          ? 'white'
                          : 'transparent'
                      "
                      :class="
                        selectedTypeTab === t.typeLabel
                          ? 'text-primary'
                          : 'text-primary'
                      "
                      :style="
                        selectedTypeTab === t.typeLabel
                          ? ''
                          : 'background: rgba(var(--v-theme-primary), 0.12) !important;'
                      "
                      class="ms-2 font-weight-bold"
                    >
                      {{ t.count }}
                    </v-chip>
                  </v-tab>
                </v-tabs>
              </div>

              <!-- Scroll Area -->
              <div
                class="org-list-wrapper pb-2 custom-scrollbar flex-grow-1 overflow-y-auto"
              >
                <template v-if="isGuardianFlow">
                  <!-- Guardian: Children Selector -->
                  <div v-if="filteredChildren.length > 0" class="mb-6">
                    <div
                      class="text-subtitle-2 text-uppercase font-weight-bold mb-3 d-flex align-center text-primary"
                      style="letter-spacing: 0.5px; opacity: 0.85"
                    >
                      <v-icon size="18" class="me-2"
                        >mdi-account-group-outline</v-icon
                      >
                      {{
                        $i18n.locale === "ar" ? "اختر الطالب" : "Select Student"
                      }}
                    </div>
                    <v-chip-group
                      v-model="selectedChildId"
                      mandatory
                      selected-class="bg-primary text-white"
                      @update:modelValue="onChildChange"
                      class="mb-2"
                    >
                      <v-chip
                        v-for="child in filteredChildren"
                        :key="child.id"
                        :value="child.id"
                        variant="outlined"
                        color="primary"
                        size="large"
                        class="font-weight-bold border-opacity-100"
                      >
                        {{ child.name }}
                      </v-chip>
                    </v-chip-group>
                  </div>

                  <!-- Child Orgs -->
                  <div
                    v-if="childOrgsInSystem.length > 0"
                    class="d-flex flex-column"
                    style="gap: 8px"
                  >
                    <div
                      v-for="org in childOrgsInSystem"
                      :key="org.id"
                      class="org-card pa-3 pa-sm-4 d-flex align-center cursor-pointer transition-ease"
                      :class="{
                        'org-card--selected': selectedOrg?.id === org.id,
                      }"
                      @click="selectOrg(org)"
                      role="button"
                      tabindex="0"
                      @keydown.enter="selectOrg(org)"
                    >
                      <!-- Radio Button -->
                      <v-icon
                        :color="
                          selectedOrg?.id === org.id ? 'primary' : 'primary'
                        "
                        :style="
                          selectedOrg?.id === org.id ? '' : 'opacity: 0.3;'
                        "
                        size="24"
                        class="transition-ease me-4"
                      >
                        {{
                          selectedOrg?.id === org.id
                            ? "mdi-radiobox-marked"
                            : "mdi-radiobox-blank"
                        }}
                      </v-icon>

                      <!-- Avatar -->
                      <v-avatar
                        size="48"
                        :color="
                          selectedOrg?.id === org.id ? 'primary' : 'transparent'
                        "
                        :style="
                          selectedOrg?.id === org.id
                            ? ''
                            : 'background-color: rgba(var(--v-theme-primary), 0.06);'
                        "
                        class="me-4 rounded-lg flex-shrink-0"
                      >
                        <v-img v-if="org.logo" :src="org.logo" cover />
                        <v-icon
                          v-else
                          size="24"
                          :color="
                            selectedOrg?.id === org.id ? 'white' : 'primary'
                          "
                          :style="
                            selectedOrg?.id === org.id ? '' : 'opacity: 0.6;'
                          "
                        >
                          {{ getTypeIcon(org.system_type, selectedTypeTab) }}
                        </v-icon>
                      </v-avatar>

                      <!-- Text -->
                      <div class="flex-grow-1 min-w-0 text-start">
                        <div
                          class="text-subtitle-1 font-weight-bold text-truncate"
                          :class="{
                            'text-primary': selectedOrg?.id === org.id,
                          }"
                        >
                          {{ getOrgName(org) }}
                        </div>
                        <div
                          v-if="getSystemTypeLabel(org) || org.code"
                          class="text-caption text-medium-emphasis mt-1"
                        >
                          {{ getSystemTypeLabel(org) || org.code }}
                        </div>
                      </div>
                    </div>
                  </div>
                  <div
                    v-else
                    class="text-center py-8 rounded-lg"
                    style="
                      background-color: rgba(var(--v-theme-primary), 0.02);
                      border: 2px dashed rgba(var(--v-theme-primary), 0.15);
                    "
                  >
                    <p class="text-body-1 text-medium-emphasis">
                      {{
                        $i18n.locale === "ar"
                          ? "لا توجد مؤسسات متاحة لهذا الطالب"
                          : "No organizations available for this student"
                      }}
                    </p>
                  </div>
                </template>

                <template v-else-if="isNormalUserFlow">
                  <div class="d-flex flex-column" style="gap: 8px">
                    <template
                      v-for="(
                        orgGroup, typeLabel
                      ) in displayedGroupedInstitutions"
                      :key="typeLabel"
                    >
                      <div
                        v-for="org in orgGroup"
                        :key="org.id"
                        class="org-card pa-3 pa-sm-4 d-flex align-center cursor-pointer transition-ease"
                        :class="{
                          'org-card--selected': selectedOrg?.id === org.id,
                        }"
                        @click="selectOrg(org)"
                        role="button"
                        tabindex="0"
                        @keydown.enter="selectOrg(org)"
                      >
                        <!-- Radio Button -->
                        <v-icon
                          :color="
                            selectedOrg?.id === org.id ? 'primary' : 'primary'
                          "
                          :style="
                            selectedOrg?.id === org.id ? '' : 'opacity: 0.3;'
                          "
                          size="24"
                          class="transition-ease me-4"
                        >
                          {{
                            selectedOrg?.id === org.id
                              ? "mdi-radiobox-marked"
                              : "mdi-radiobox-blank"
                          }}
                        </v-icon>

                        <!-- Avatar -->
                        <v-avatar
                          size="48"
                          :color="
                            selectedOrg?.id === org.id
                              ? 'primary'
                              : 'transparent'
                          "
                          :style="
                            selectedOrg?.id === org.id
                              ? ''
                              : 'background-color: rgba(var(--v-theme-primary), 0.06);'
                          "
                          class="me-4 rounded-lg flex-shrink-0"
                        >
                          <v-img v-if="org.logo" :src="org.logo" cover />
                          <v-icon
                            v-else
                            size="24"
                            :color="
                              selectedOrg?.id === org.id ? 'white' : 'primary'
                            "
                            :style="
                              selectedOrg?.id === org.id ? '' : 'opacity: 0.6;'
                            "
                          >
                            {{ getTypeIcon(org.system_type, typeLabel) }}
                          </v-icon>
                        </v-avatar>

                        <!-- Text -->
                        <div class="flex-grow-1 min-w-0 text-start">
                          <div
                            class="text-subtitle-1 font-weight-bold text-truncate"
                            :class="{
                              'text-primary': selectedOrg?.id === org.id,
                            }"
                          >
                            {{ getOrgName(org) }}
                          </div>
                          <div
                            v-if="getSystemTypeLabel(org) || org.code"
                            class="text-caption text-medium-emphasis mt-1"
                          >
                            {{ getSystemTypeLabel(org) || org.code }}
                          </div>
                        </div>
                      </div>
                    </template>
                  </div>
                </template>
              </div>

              <!-- Continue Button & Logout -->
              <div
                class="mt-6 pt-4 pb-4 d-flex flex-column flex-shrink-0 bg-surface w-100"
              >
                <v-btn
                  block
                  color="primary"
                  height="56"
                  rounded="lg"
                  class="text-subtitle-1 font-weight-bold mb-3"
                  elevation="0"
                  :disabled="!selectedOrg"
                  :loading="confirming"
                  @click="confirmSelection"
                  style="letter-spacing: 0; text-transform: none"
                >
                  {{ $i18n.locale === "ar" ? "متابعة" : "Continue" }}
                  <v-icon end size="22" class="ms-2">
                    {{
                      $i18n.locale === "ar"
                        ? "mdi-arrow-left"
                        : "mdi-arrow-right"
                    }}
                  </v-icon>
                </v-btn>
                <v-btn
                  block
                  variant="tonal"
                  color="primary"
                  height="52"
                  rounded="lg"
                  class="text-body-1 font-weight-bold"
                  elevation="0"
                  @click="handleLogout()"
                  style="letter-spacing: 0; text-transform: none"
                >
                  <v-icon start size="20" class="me-2">mdi-logout</v-icon>
                  {{ $i18n.locale === "ar" ? "تسجيل الخروج" : "Logout" }}
                </v-btn>
              </div>
            </template>
          </div>
        </div>
      </v-col>

      <!-- Left side (Second in RTL): Refined Institutional Branding Panel -->
      <v-col
        cols="12"
        md="5"
        lg="6"
        class="visual-panel d-none d-md-flex align-center justify-center position-relative"
      >
        <div class="visual-overlay"></div>

        <div class="visual-content text-center text-white z-index-2 pa-8">
          <div class="brand-logo-container mb-8 mx-auto">
            <v-img
              v-if="orgLogo"
              :src="orgLogo"
              height="96"
              width="96"
              contain
              class="rounded-lg"
            />
            <v-icon v-else size="56" color="white">mdi-domain</v-icon>
          </div>
          <h1
            class="text-h3 font-weight-black mb-4 letter-spacing-tight text-white"
            style="text-shadow: none"
          >
            {{
              $i18n.locale === "ar"
                ? "مرحباً بك في بوابتك"
                : "Welcome to your portal"
            }}
          </h1>
          <p
            class="text-h6 font-weight-regular opacity-80 mx-auto text-white"
            style="max-width: 420px; line-height: 1.6; text-shadow: none"
          >
            {{
              $i18n.locale === "ar"
                ? "وصول سريع وآمن إلى جميع الأنظمة وبيئات العمل الخاصة بك من مكان واحد."
                : "Fast and secure access to all your systems and workspaces from one place."
            }}
          </p>
        </div>
      </v-col>
    </v-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, getCurrentInstance, watch } from "vue";
import { useRouter } from "vue-router";
import { useI18n } from "vue-i18n";
import shared from "external-components";
import { state } from "@/store/state";

const router = useRouter();
const { locale } = useI18n();
const instance = getCurrentInstance();
const institution = instance.appContext.config.globalProperties.$institution;

const loading = ref(false);
const error = ref(false);
const confirming = ref(false);
const selectedOrg = ref(null);
const selectedTypeTab = ref("all");
const selectedChildId = ref(null);
const childLoading = ref(false);

const institutions = computed(() => institution.states.institutions || []);
const children = computed(() => institution.states.children || []);

const isGuardianFlow = computed(
  () => institution.states.userTypeString === "guardian",
);
const isNormalUserFlow = computed(() =>
  ["teacher", "student", "employee", "public"].includes(
    institution.states.userTypeString,
  ) || !isGuardianFlow.value,
);

function getOrgName(org) {
  if (!org) return "";
  if (locale.value === "en") {
    return org.name_en || org.name_ar || org.name || "";
  }
  return org.name_ar || org.name || org.name_en || "";
}

function getSystemTypeLabel(org) {
  if (!org) return "";
  const raw = String(org.system_type_display || org.system_type || "").trim();
  if (!raw) return "";
  const lower = raw.toLowerCase();
  if (
    raw === "النظام الجامعي" ||
    lower === "university" ||
    lower === "university system"
  ) {
    return locale.value === "en" ? "University System" : "النظام الجامعي";
  }
  if (
    raw === "النظام المدرسي" ||
    lower === "school" ||
    lower === "school system"
  ) {
    return locale.value === "en" ? "School System" : "النظام المدرسي";
  }
  return raw;
}

const filteredChildren = computed(() => {
  if (!isGuardianFlow.value) return [];

  return children.value.filter((child) => {
    if (selectedTypeTab.value === "all")
      return child.organizations && child.organizations.length > 0;

    return (
      child.organizations &&
      child.organizations.some((org) => {
        const typeLabel =
          getSystemTypeLabel(org) ||
          (locale.value === "ar" ? "مؤسسات أخرى" : "Other Organizations");
        return typeLabel === selectedTypeTab.value;
      })
    );
  });
});

const childOrgsInSystem = computed(() => {
  if (!selectedChildId.value) return [];
  const child = children.value.find((c) => c.id === selectedChildId.value);
  if (!child || !child.organizations) return [];

  return child.organizations.filter((org) => {
    if (selectedTypeTab.value === "all") return true;
    const typeLabel =
      getSystemTypeLabel(org) ||
      (locale.value === "ar" ? "مؤسسات أخرى" : "Other Organizations");
    return typeLabel === selectedTypeTab.value;
  });
});

watch(
  filteredChildren,
  (newVal) => {
    if (
      newVal.length > 0 &&
      !newVal.some((c) => c.id === selectedChildId.value)
    ) {
      selectedChildId.value = newVal[0].id;
      onChildChange(newVal[0].id);
    } else if (newVal.length === 0) {
      selectedChildId.value = null;
    }
  },
  { immediate: true },
);

const groupedInstitutions = computed(() => {
  const groups = {};
  for (const org of institutions.value) {
    const typeLabel =
      getSystemTypeLabel(org) ||
      (locale.value === "ar" ? "مؤسسات أخرى" : "Other Organizations");
    if (!groups[typeLabel]) {
      groups[typeLabel] = [];
    }
    groups[typeLabel].push(org);
  }
  return groups;
});

const availableTypes = computed(() => {
  return Object.keys(groupedInstitutions.value).map((typeLabel) => {
    const orgs = groupedInstitutions.value[typeLabel];
    return {
      typeLabel,
      icon: getTypeIcon(orgs[0]?.system_type, typeLabel),
      count: orgs.length,
    };
  });
});

const displayedGroupedInstitutions = computed(() => {
  if (selectedTypeTab.value === "all") {
    return groupedInstitutions.value;
  }
  if (groupedInstitutions.value[selectedTypeTab.value]) {
    return {
      [selectedTypeTab.value]: groupedInstitutions.value[selectedTypeTab.value],
    };
  }
  return groupedInstitutions.value;
});

function getTypeIcon(systemType, typeLabel = "") {
  const t = (systemType || typeLabel || "").toLowerCase();
  if (t.includes("school") || t.includes("مدرسة") || t.includes("مدارس")) {
    return "mdi-school";
  }
  if (t.includes("university") || t.includes("جامعة") || t.includes("جامعات")) {
    return "mdi-town-hall";
  }
  return "mdi-office-building";
}

const orgLogo = computed(() => {
  const profile = state.profile;
  if (profile?.org_logo) {
    const setting = instance.appContext.config.globalProperties.setting;
    return (setting?.url_img || setting?.urlImage || "") + profile.org_logo;
  }
  return null;
});

onMounted(async () => {
  const authStore = shared.useAuthStore();
  const isSuperUser = state.is_super_user || authStore?.isSuperUser;

  // إذا كان مسؤول نظام أو كانت المؤسسة مسبقاً محدودة، ننتقل مباشرة
  if (isSuperUser || institution.states.currentInstitution) {
    router.replace({ name: "home" });
    return;
  }

  // إذا لم تكن محملة أو كانت القائمة فارغة، نعيد التحميل
  if (!institution.states.loaded || !institution.states.institutions?.length) {
    institution.states.loaded = false;
    loading.value = true;
    error.value = false;
    try {
      await institution.load(shared.api);
    } catch (e) {
      error.value = true;
    } finally {
      loading.value = false;
    }
  }

  // Auto-select إذا مؤسسة واحدة فقط
  autoSelectIfSingle();
});

function autoSelectIfSingle() {
  if (institutions.value.length === 1) {
    const org = institutions.value[0];
    institution.selectInstitution(org);
    router.replace({ name: "home" });
  }
}

function selectOrg(org) {
  selectedOrg.value = org;
}

async function confirmSelection() {
  if (!selectedOrg.value) return;

  confirming.value = true;
  try {
    institution.selectInstitution(selectedOrg.value);
    router.replace({ name: "home" });
  } catch (e) {
    console.error("Failed to select organization:", e);
  } finally {
    confirming.value = false;
  }
}

async function retryLoad() {
  loading.value = true;
  error.value = false;
  institution.states.loaded = false;
  try {
    await institution.load(shared.api);
  } catch (e) {
    error.value = true;
  } finally {
    loading.value = false;
  }
  autoSelectIfSingle();
}

async function onChildChange(childId) {
  const child = children.value.find((c) => c.id === childId);
  if (!child) return;

  selectedOrg.value = null;
  childLoading.value = true;
  try {
    await institution.switchChildren(child);
  } finally {
    childLoading.value = false;
  }
}

async function handleLogout() {
  try {
    const authStore = shared.useAuthStore();
    if (authStore && authStore.logout) {
      await authStore.logout();
    }
  } catch (e) {
    console.warn("authStore logout error:", e);
  }

  institution.clearInstitution();
  shared.logOut();
}
</script>

<style scoped>
.select-org-shell {
  min-height: 100vh;
  width: 100%;
  display: flex;
  flex-direction: column;
}

/* Split Layout Base */
.split-layout {
  flex: 1 1 auto;
  min-height: 100vh;
  background: rgb(var(--v-theme-surface));
}

/* Left/Right Visual Panel */
.visual-panel {
  background-color: rgb(var(--v-theme-primary));
  background-image:
    radial-gradient(
      circle at 10% 20%,
      rgba(255, 255, 255, 0.15) 0%,
      transparent 40%
    ),
    radial-gradient(circle at 90% 80%, rgba(0, 0, 0, 0.15) 0%, transparent 50%),
    linear-gradient(
      135deg,
      rgba(255, 255, 255, 0.05) 0%,
      rgba(0, 0, 0, 0.1) 100%
    );
  overflow: hidden;
}

.visual-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  opacity: 0.15;
  background-image: radial-gradient(
    circle at 2px 2px,
    white 1px,
    transparent 0
  );
  background-size: 32px 32px;
  z-index: 1;
}

/* Abstract Shapes */
.abstract-shape {
  position: absolute;
  background: linear-gradient(
    135deg,
    rgba(255, 255, 255, 0.08) 0%,
    rgba(255, 255, 255, 0.01) 100%
  );
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 50%;
  z-index: 1;
}

.shape-1 {
  width: 400px;
  height: 400px;
  top: -100px;
  left: -100px;
}

.shape-2 {
  width: 300px;
  height: 300px;
  bottom: -50px;
  right: -50px;
}

.shape-3 {
  width: 150px;
  height: 150px;
  top: 40%;
  right: 20%;
}

.z-index-2 {
  z-index: 2;
  position: relative;
}

.letter-spacing-tight {
  letter-spacing: -1px !important;
}

.brand-logo-container {
  width: 140px;
  height: 140px;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Interactive Panel */
.interactive-panel {
  box-shadow: none !important;
  border-inline-end: 1px solid rgba(var(--v-theme-on-surface), 0.12);
  z-index: 10;
}

[dir="rtl"] .interactive-panel {
  box-shadow: none !important;
}

.logo-box-mobile {
  width: 80px;
  height: 80px;
  background: rgb(var(--v-theme-surface));
  border: 1px solid rgba(var(--v-theme-on-surface), 0.08);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.org-list-wrapper {
  max-height: 45vh;
  overflow-y: auto;
}

/* Scrollbar */
.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(var(--v-theme-on-surface), 0.1);
  border-radius: 6px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: rgba(var(--v-theme-on-surface), 0.2);
}

/* Organization Cards — Calm Institutional Surfaces */
.org-card {
  border: 1px solid var(--color-border, rgba(var(--v-border-color), 0.14));
  border-radius: var(--radius-lg, 10px);
  background: rgb(var(--v-theme-surface));
  transition: border-color 0.2s ease, background-color 0.2s ease;
}

.org-card:hover {
  border-color: rgba(var(--v-theme-primary), 0.45);
  background: rgba(var(--v-theme-primary), 0.03);
}

.org-card--selected {
  border-color: rgb(var(--v-theme-primary));
  background: rgba(var(--v-theme-primary), 0.05);
}

.org-card--selected:hover {
  transform: none;
}

.tab-item {
  text-transform: none;
  letter-spacing: 0;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.hover-bg-primary:hover {
  background: rgba(var(--v-theme-primary), 0.1);
}

.min-w-0 {
  min-width: 0;
}

.transition-ease {
  transition: all 0.25s ease;
}
</style>
