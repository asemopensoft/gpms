<template>
  <div class="student-portal-hub pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- Hero Banner -->
    <v-card class="portal-hero-card mb-6 rounded-xl overflow-hidden elevation-1 border bg-surface">
      <div class="portal-hero-header pa-6 d-flex flex-column flex-md-row align-md-center justify-space-between ga-4">
        <div class="d-flex align-start ga-4">
          <v-avatar color="primary" variant="tonal" size="56" rounded="xl" class="d-none d-sm-flex flex-shrink-0">
            <v-icon color="primary" size="30">mdi-compass-outline</v-icon>
          </v-avatar>
          <div>
            <div class="d-flex align-center flex-wrap ga-2 mb-2">
              <v-chip color="primary" variant="tonal" size="small" class="font-weight-bold" prepend-icon="mdi-school-outline">
                {{ $t('gpms.portal.badge') }}
              </v-chip>
              <v-chip v-if="studentProfile" color="success" variant="tonal" size="small" class="font-weight-bold" prepend-icon="mdi-account-check-outline">
                {{ studentProfile.full_name_ar }} — {{ studentProfile.specialization_name }} ({{ $t('gpms.portal.levelLabel', { level: studentProfile.level_number }) }})
              </v-chip>
            </div>
            <h1 class="portal-hero-title text-h5 text-md-h4 font-weight-black mb-1">
              {{ $t('gpms.portal.heroTitle') }}
            </h1>
            <p class="portal-hero-subtitle text-body-2 mb-0">
              {{ $t('gpms.portal.heroSubtitle') }}
            </p>
          </div>
        </div>

        <div class="d-flex flex-wrap align-center ga-2">
          <v-btn
            color="primary"
            variant="flat"
            rounded="lg"
            class="font-weight-bold px-4"
            prepend-icon="mdi-lightbulb-on-outline"
            @click="$router.push({ name: 'gpms-student-suggestions' })"
          >
            {{ $t('gpms.portal.suggestIdeaBtn') }}
          </v-btn>
          <v-btn
            color="info"
            variant="tonal"
            rounded="lg"
            class="font-weight-bold px-4"
            prepend-icon="mdi-account-group-outline"
            @click="$router.push({ name: 'gpms-teams' })"
          >
            {{ $t('gpms.portal.myTeamBtn') }}
          </v-btn>
        </div>
      </div>

      <!-- Portal Navigation Tabs -->
      <v-tabs v-model="activeTab" color="primary" bg-color="surface" align-tabs="start" class="px-4 border-t">
        <v-tab value="eligible" class="font-weight-bold">
          <v-icon start>mdi-check-decagram-outline</v-icon>
          {{ $t('gpms.portal.tabEligible') }}
        </v-tab>
        <v-tab value="tracks" class="font-weight-bold">
          <v-icon start>mdi-transit-connection-variant</v-icon>
          {{ $t('gpms.portal.tabTracks') }}
        </v-tab>
        <v-tab value="ecosystem" class="font-weight-bold">
          <v-icon start>mdi-hub-outline</v-icon>
          {{ $t('gpms.portal.tabEcosystem') }}
        </v-tab>
        <v-tab value="inquiries" class="font-weight-bold">
          <v-icon start>mdi-message-question-outline</v-icon>
          {{ $t('gpms.portal.tabInquiries') }}
        </v-tab>
      </v-tabs>
    </v-card>

    <!-- TAB 1: ELIGIBLE PROJECTS CATALOG -->
    <div v-if="activeTab === 'eligible'">
      <v-alert v-if="studentProfile" type="success" variant="tonal" class="mb-4 rounded-xl">
        <strong>{{ $t('gpms.portal.eligibilityBannerTitle') }}</strong>
        {{ $t('gpms.portal.eligibilityDetails', {
          name: studentProfile.full_name_ar,
          no: studentProfile.academic_no,
          status: studentProfile.status_label,
          section: studentProfile.section_name,
          spec: studentProfile.specialization_name
        }) }}
      </v-alert>

      <v-row>
        <v-col cols="12" md="6" lg="4" v-for="p in eligibleProjects" :key="p.id">
          <v-card class="rounded-xl border elevation-1 h-100 d-flex flex-column pa-4 bg-surface" hover>
            <div class="d-flex justify-space-between align-center mb-2">
              <v-chip size="x-small" color="primary" variant="flat" class="font-mono font-weight-bold">{{ p.number }}</v-chip>
              <v-chip size="x-small" color="success" variant="tonal" class="font-weight-bold">{{ $t('gpms.portal.availableForRegistration') }}</v-chip>
            </div>
            <h3 class="text-subtitle-1 font-weight-black mb-1">{{ p.title }}</h3>
            <div class="text-caption text-primary font-weight-bold mb-2">
              {{ pickLocalized(p, 'track_name', $i18n.locale) }} • {{ pickLocalized(p, 'output_type_name', $i18n.locale) }}
            </div>
            <p class="text-body-2 text-medium-emphasis flex-grow-1 mb-3">{{ p.description }}</p>
            <div class="d-flex justify-space-between align-center pt-2 border-t">
              <span class="text-caption font-weight-bold text-primary">{{ $t('gpms.portal.capacityRange', { min: p.min_team_size, max: p.max_team_size }) }}</span>
              <v-btn v-if="studentProfile" size="small" color="primary" variant="flat" prepend-icon="mdi-account-multiple-plus" class="font-weight-bold" @click="formTeam(p)">
                {{ $t('gpms.portal.formTeamBtn') }}
              </v-btn>
            </div>
          </v-card>
        </v-col>
      </v-row>
    </div>

    <!-- TAB 2: TRACKS & CAREER PATHS -->
    <div v-else-if="activeTab === 'tracks'">
      <v-row>
        <v-col cols="12" md="6" v-for="tr in tracks" :key="tr.id">
          <v-card class="rounded-xl border elevation-1 pa-5 h-100 bg-surface">
            <div class="d-flex align-center ga-3 mb-3">
              <v-avatar color="surface-variant" size="46" rounded="lg">
                <v-icon color="primary" size="26">{{ tr.icon || 'mdi-robot' }}</v-icon>
              </v-avatar>
              <div>
                <h3 class="text-h6 font-weight-black mb-0">{{ pickLocalized(tr, 'name', $i18n.locale) }}</h3>
                <span class="text-caption text-medium-emphasis">{{ $i18n.locale === 'en' ? tr.name_ar : tr.name_en }}</span>
              </div>
            </div>
            <p class="text-body-2 text-on-surface-variant mb-3">{{ tr.description }}</p>
            <div class="mb-2" v-if="tr.skills && tr.skills.length">
              <span class="text-caption font-weight-bold text-primary">{{ $t('gpms.portal.skillsLabel') }} </span>
              <v-chip v-for="(s, i) in tr.skills" :key="i" size="x-small" class="ma-1" color="primary" variant="tonal">{{ s }}</v-chip>
            </div>
            <div v-if="tr.career_paths && tr.career_paths.length">
              <span class="text-caption font-weight-bold text-secondary">{{ $t('gpms.portal.careersLabel') }} </span>
              <v-chip v-for="(c, i) in tr.career_paths" :key="i" size="x-small" class="ma-1" color="secondary" variant="tonal">{{ c }}</v-chip>
            </div>
          </v-card>
        </v-col>
      </v-row>
    </div>

    <!-- TAB 3: ECOSYSTEM & SHARED SERVICES -->
    <div v-else-if="activeTab === 'ecosystem'">
      <h3 class="text-h6 font-weight-black mb-3">{{ $t('gpms.portal.ecosystemTitle') }}</h3>
      <v-row class="mb-6">
        <v-col cols="12" md="4" v-for="node in ecosystemNodes" :key="node.id">
          <v-card class="rounded-xl border pa-4 h-100 bg-surface">
            <div class="d-flex align-center ga-3 mb-2">
              <v-avatar color="surface-variant" size="40">
                <v-icon color="primary">{{ node.icon || 'mdi-domain' }}</v-icon>
              </v-avatar>
              <div>
                <div class="font-weight-black text-body-1">{{ pickLocalized(node, 'name', $i18n.locale) }}</div>
                <div class="text-caption text-medium-emphasis">{{ node.node_type }}</div>
              </div>
            </div>
            <p class="text-body-2 text-medium-emphasis mb-0">{{ node.description }}</p>
          </v-card>
        </v-col>
      </v-row>

      <h3 class="text-h6 font-weight-black mb-3">{{ $t('gpms.portal.sharedServicesTitle') }}</h3>
      <v-row>
        <v-col cols="12" md="6" v-for="srv in sharedServices" :key="srv.id">
          <v-card class="rounded-xl border pa-4 h-100 bg-surface">
            <div class="d-flex align-center justify-space-between mb-2">
              <div class="font-weight-bold text-body-1">{{ pickLocalized(srv, 'name', $i18n.locale) }}</div>
              <v-chip size="x-small" :color="srv.is_future ? 'warning' : 'success'" variant="flat">
                {{ srv.is_future ? $t('gpms.portal.futureService') : $t('gpms.portal.currentlyAvailable') }}
              </v-chip>
            </div>
            <p class="text-body-2 text-medium-emphasis mb-0">{{ srv.description }}</p>
          </v-card>
        </v-col>
      </v-row>
    </div>

    <!-- TAB 4: CONTACT & INQUIRIES (P09 / A14 / WF21) -->
    <div v-else-if="activeTab === 'inquiries'">
      <v-row>
        <v-col cols="12" md="5">
          <v-card class="rounded-xl border pa-5 bg-surface">
            <h3 class="text-subtitle-1 font-weight-black mb-3">{{ $t('gpms.portal.inquiryFormTitle') }}</h3>
            <v-text-field v-model="inquiryForm.name" :label="$t('gpms.portal.fullNameLabel')" variant="outlined" density="compact" rounded="lg" class="mb-3"></v-text-field>
            <v-text-field v-model="inquiryForm.email" :label="$t('gpms.portal.emailLabel')" variant="outlined" density="compact" rounded="lg" class="mb-3"></v-text-field>
            <v-text-field v-model="inquiryForm.inquiry_type" :label="$t('gpms.portal.inquiryTopicLabel')" variant="outlined" density="compact" rounded="lg" class="mb-3"></v-text-field>
            <v-textarea v-model="inquiryForm.message" :label="$t('gpms.portal.inquiryMessageLabel')" variant="outlined" density="compact" rows="3" rounded="lg" class="mb-3"></v-textarea>
            <v-btn block color="primary" variant="flat" class="font-weight-bold" :loading="saving" @click="submitInquiry">
              {{ $t('gpms.portal.sendInquiryBtn') }}
            </v-btn>
          </v-card>
        </v-col>

        <v-col cols="12" md="7">
          <v-card class="rounded-xl border pa-5 bg-surface h-100">
            <h3 class="text-subtitle-1 font-weight-black mb-3">{{ $t('gpms.portal.inquiriesLogTitle') }}</h3>
            <v-list class="pa-0">
              <v-list-item v-for="inq in inquiries" :key="inq.id" class="border rounded-lg mb-3 pa-3">
                <div class="d-flex justify-space-between align-center mb-1">
                  <strong class="text-body-2">{{ inq.name }} — {{ inq.inquiry_type }}</strong>
                  <v-chip size="x-small" :color="inq.status === 'replied' ? 'success' : 'warning'" variant="flat">
                    {{ inq.status === 'replied' ? $t('gpms.portal.repliedBadge') : $t('gpms.portal.pendingReplyBadge') }}
                  </v-chip>
                </div>
                <p class="text-body-2 text-on-surface-variant mb-2">{{ inq.message }}</p>
                <div v-if="inq.reply" class="pa-2 rounded bg-surface-variant text-caption text-success">
                  <strong>{{ $t('gpms.portal.officialReplyLabel') }}</strong> {{ inq.reply }}
                </div>
                <div v-else class="d-flex ga-2 mt-2">
                  <v-text-field
                    v-model="inq._replyDraft"
                    :placeholder="$t('gpms.portal.replyPlaceholder')"
                    variant="outlined"
                    density="compact"
                    hide-details
                    rounded="lg"
                  ></v-text-field>
                  <v-btn color="success" variant="flat" size="small" @click="replyToInquiry(inq)">
                    {{ $t('gpms.portal.sendReplyBtn') }}
                  </v-btn>
                </div>
              </v-list-item>
            </v-list>
          </v-card>
        </v-col>
      </v-row>
    </div>

    <v-snackbar v-model="snackbar.show" :color="snackbar.color" timeout="3500" location="bottom start">
      {{ snackbar.text }}
    </v-snackbar>
  </div>
</template>

<script>
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import { pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  name: "StudentPortalHubView",
  components: { GPMSPageHeader },
  data() {
    return {
      activeTab: "eligible",
      loading: false,
      saving: false,
      studentProfile: null,
      eligibleProjects: [],
      tracks: [],
      ecosystemNodes: [],
      sharedServices: [],
      inquiries: [],
      inquiryForm: {
        name: "",
        email: "",
        inquiry_type: "",
        message: "",
      },
      snackbar: { show: false, text: "", color: "success" },
    };
  },
  mounted() {
    this.inquiryForm.inquiry_type = this.$t("gpms.portal.defaultInquiryTopic");
    this.loadPortalData();
  },
  methods: {
    pickLocalized,
    extractList(res) {
      const d = res?.data?.data || res?.data?.results || res?.data || [];
      return Array.isArray(d) ? d : [];
    },
    async loadPortalData() {
      this.loading = true;
      try {
        const [pubRes, trRes, ecoRes, srvRes, inqRes, lookRes] = await Promise.all([
          shared.api.get("gpms/suggested-project/public-catalog/").catch(() => null),
          shared.api.get("gpms/project-track/").catch(() => null),
          shared.api.get("gpms/ecosystem-node/").catch(() => null),
          shared.api.get("gpms/shared-service/").catch(() => null),
          shared.api.get("gpms/contact-inquiry/").catch(() => null),
          shared.api.get("gpms/ums-lookups/").catch(() => null),
        ]);

        const uCtx = lookRes?.data?.data?.current_user;
        if (uCtx?.student_profile) {
          this.studentProfile = uCtx.student_profile;
          const elRes = await shared.api.get("gpms/suggested-project/eligible-for-me/").catch(() => null);
          if (elRes?.data?.data?.projects) {
            this.studentProfile = elRes.data.data.student_profile || this.studentProfile;
            this.eligibleProjects = elRes.data.data.projects;
          } else {
            this.eligibleProjects = this.extractList(pubRes);
          }
        } else {
          this.studentProfile = null;
          this.eligibleProjects = this.extractList(pubRes);
        }

        if (uCtx) {
          this.inquiryForm.name = uCtx.full_name_ar || uCtx.username;
          this.inquiryForm.email = `${uCtx.username}@gpms.edu`;
        }

        this.tracks = this.extractList(trRes);
        this.ecosystemNodes = this.extractList(ecoRes);
        this.sharedServices = this.extractList(srvRes);
        this.inquiries = this.extractList(inqRes);
      } catch (err) {
        console.error("Error loading portal hub", err);
      } finally {
        this.loading = false;
      }
    },
    async formTeam(project) {
      try {
        await shared.api.post("gpms/team/create-by-student/", { fk_project: project.id });
        this.showToast(this.$t("gpms.portal.teamCreatedSuccess"), "success");
        setTimeout(() => this.$router.push({ name: "gpms-teams" }), 800);
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.portal.teamCreateError");
        this.showToast(msg, "error");
      }
    },
    async submitInquiry() {
      if (!this.inquiryForm.name || !this.inquiryForm.email || !this.inquiryForm.message) {
        this.showToast(this.$t("gpms.portal.inquiryValidation"), "warning");
        return;
      }
      this.saving = true;
      try {
        await shared.api.post("gpms/contact-inquiry/", this.inquiryForm);
        this.showToast(this.$t("gpms.portal.inquirySentSuccess"), "success");
        this.inquiryForm.message = "";
        await this.loadPortalData();
      } catch (err) {
        this.showToast(this.$t("gpms.portal.inquirySendError"), "error");
      } finally {
        this.saving = false;
      }
    },
    async replyToInquiry(inq) {
      if (!inq._replyDraft) return;
      try {
        await shared.api.post(`gpms/contact-inquiry/${inq.id}/reply/`, {
          reply: inq._replyDraft,
        });
        this.showToast(this.$t("gpms.portal.replySentSuccess"), "success");
        await this.loadPortalData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.portal.replyPermissionError");
        this.showToast(msg, "error");
      }
    },
    showToast(text, color = "success") {
      this.snackbar.text = text;
      this.snackbar.color = color;
      this.snackbar.show = true;
    },
  },
};
</script>

<style scoped>
.portal-hero-card {
  background-color: rgb(var(--v-theme-surface)) !important;
}
.portal-hero-header {
  background: linear-gradient(
    135deg,
    rgba(var(--v-theme-primary), 0.08) 0%,
    rgba(var(--v-theme-surface), 0.98) 65%
  );
}
.portal-hero-title {
  color: rgb(var(--v-theme-on-surface)) !important;
  line-height: 1.45;
}
.portal-hero-subtitle {
  color: rgba(var(--v-theme-on-surface), 0.72) !important;
  line-height: 1.65;
}
</style>

