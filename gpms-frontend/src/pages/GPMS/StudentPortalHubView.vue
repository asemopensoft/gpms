<template>
  <div class="student-portal-hub gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- Open Editorial Portal Header -->
    <GPMSPageHeader
      :title="$t('gpms.portal.heroTitle')"
      :description="$t('gpms.portal.heroSubtitle')"
      icon="mdi-compass-outline"
      show-refresh
      :loading="loading"
      @refresh="loadPortalData"
    >
      <template #actions>
        <v-btn
          v-if="canAccess('gpms-student-suggestions')"
          color="primary"
          variant="flat"
          rounded="lg"
          size="small"
          class="font-weight-bold px-4"
          prepend-icon="mdi-lightbulb-on-outline"
          @click="$router.push({ name: 'gpms-student-suggestions' })"
        >
          {{ $t('gpms.portal.suggestIdeaBtn') }}
        </v-btn>
        <v-btn
          v-if="!studentProfile && canAccess('gpms-teams')"
          color="primary"
          variant="tonal"
          rounded="lg"
          size="small"
          class="font-weight-bold px-4"
          prepend-icon="mdi-account-group-outline"
          @click="$router.push({ name: 'gpms-teams' })"
        >
          {{ $t('gpms.portal.myTeamBtn') }}
        </v-btn>
      </template>

      <!-- Student Context Pills + Portal Tabs -->
      <div class="d-flex flex-wrap align-center ga-2 mb-3">
        <v-chip color="primary" variant="tonal" size="small" label class="font-weight-bold gpms-wrap-chip">
          <v-icon start size="15">mdi-school-outline</v-icon>
          {{ $t('gpms.portal.badge') }}
        </v-chip>
        <v-chip v-if="studentProfile" color="success" variant="tonal" size="small" label class="font-weight-bold gpms-wrap-chip">
          <v-icon start size="15">mdi-account-check-outline</v-icon>
          {{ studentDisplayName }} — {{ studentProfile.specialization_name || $t('gpms.common.unspecified') }}
          ({{ $t('gpms.portal.levelLabel', { level: studentProfile.level_number || '—' }) }})
        </v-chip>
      </div>

      <v-tabs v-model="activeTab" color="primary" align-tabs="start" show-arrows density="comfortable">
        <v-tab value="eligible" class="font-weight-bold">
          <v-icon start size="18">mdi-check-decagram-outline</v-icon>
          {{ $t('gpms.portal.tabEligible') }}
        </v-tab>
        <v-tab value="tracks" class="font-weight-bold">
          <v-icon start size="18">mdi-transit-connection-variant</v-icon>
          {{ $t('gpms.portal.tabTracks') }}
        </v-tab>
        <v-tab value="ecosystem" class="font-weight-bold">
          <v-icon start size="18">mdi-hub-outline</v-icon>
          {{ $t('gpms.portal.tabEcosystem') }}
        </v-tab>
        <v-tab value="inquiries" class="font-weight-bold">
          <v-icon start size="18">mdi-message-question-outline</v-icon>
          {{ $t('gpms.portal.tabInquiries') }}
        </v-tab>
      </v-tabs>
    </GPMSPageHeader>

    <!-- PROMINENT "MY PROJECT HUB" HERO CARD FOR STUDENTS -->
    <v-card
      v-if="studentProfile && !loading"
      class="gpms-card project-hub-hero mb-5 pa-4 pa-sm-5"
      elevation="0"
    >
      <div class="gpms-card-header mb-3">
        <div class="d-flex align-center ga-3 min-w-0">
          <v-avatar color="primary" variant="tonal" size="42" rounded="lg" class="flex-shrink-0">
            <v-icon color="primary" size="22">mdi-rocket-launch-outline</v-icon>
          </v-avatar>
          <div class="min-w-0">
            <div class="text-caption font-weight-bold text-primary">{{ $t('gpms.portal.myProjectHubEyebrow') }}</div>
            <h2 class="text-subtitle-1 font-weight-bold mb-0 text-on-surface gpms-wrap-text">
              {{ myTeam ? (myTeam.project_title || $t('gpms.teams.projectFallback')) : $t('gpms.portal.noTeamHeroTitle') }}
            </h2>
          </div>
        </div>
        <div v-if="myTeam" class="d-flex flex-wrap align-center ga-2">
          <v-chip size="small" variant="flat" label class="gpms-id-chip">
            <span class="gpms-ltr-token">{{ myTeam.code || $t('gpms.teams.teamBadge', { id: myTeam.id }) }}</span>
          </v-chip>
          <GPMSStatusBadge domain="team" :value="myTeam.status" :label="myTeam.status_label" />
        </div>
      </div>

      <!-- Student WITH a Team -->
      <template v-if="myTeam">
        <v-row dense class="mb-3">
          <v-col cols="12" sm="4">
            <div class="gpms-inner-panel h-100">
              <div class="text-caption text-medium-emphasis mb-1">{{ $t('gpms.teams.memberQuota', { min: myTeam.min_size_at_creation || 1 }) }}</div>
              <div class="text-body-2 font-weight-bold text-on-surface d-flex align-center ga-1">
                <v-icon size="16" color="primary">mdi-account-multiple-outline</v-icon>
                <span class="gpms-ltr-token">{{ myTeam.active_members_count || 0 }} / {{ myTeam.capacity_snapshot || 5 }}</span>
                <span class="text-caption text-medium-emphasis">{{ $t('gpms.common.studentsUnit') }}</span>
              </div>
            </div>
          </v-col>
          <v-col cols="12" sm="4">
            <div class="gpms-inner-panel h-100">
              <div class="text-caption text-medium-emphasis mb-1">{{ $t('gpms.teams.supervisor') }}</div>
              <div class="text-body-2 font-weight-bold text-on-surface gpms-wrap-text">
                {{ myTeam.supervisor_name || $t('gpms.teams.pendingAssignment') }}
              </div>
            </div>
          </v-col>
          <v-col cols="12" sm="4">
            <div class="gpms-inner-panel h-100">
              <div class="text-caption text-medium-emphasis mb-1">{{ $t('gpms.portal.proposalStatusLabel') }}</div>
              <div class="d-flex align-center flex-wrap ga-1">
                <GPMSStatusBadge
                  v-if="myProposal"
                  domain="proposal"
                  :value="myProposal.status"
                  :label="myProposal.status_label"
                  size="x-small"
                />
                <v-chip v-else size="x-small" color="secondary" variant="tonal" label class="font-weight-bold">
                  {{ $t('gpms.portal.proposalNotSubmitted') }}
                </v-chip>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- Workflow Timeline -->
        <div class="mb-4">
          <GPMSWorkflowTimeline domain="team" :current="myTeam.status" />
        </div>

        <!-- Next Recommended Step CTA + Quick Links -->
        <div class="d-flex flex-column flex-md-row align-md-center justify-space-between ga-3 pt-3 border-t">
          <div class="min-w-0">
            <div class="text-caption font-weight-bold text-primary mb-1">
              <v-icon size="14" class="me-1">mdi-compass-rose</v-icon>
              {{ $t('gpms.portal.nextStepLabel') }}
            </div>
            <div class="text-body-2 text-medium-emphasis gpms-wrap-text">
              {{ nextRecommendedStep.hint }}
            </div>
          </div>
          <div class="d-flex flex-wrap align-center ga-2 flex-shrink-0">
            <v-btn
              color="primary"
              variant="flat"
              rounded="lg"
              size="small"
              class="font-weight-bold px-4"
              :prepend-icon="nextRecommendedStep.icon"
              @click="executeNextStep"
            >
              {{ nextRecommendedStep.cta }}
            </v-btn>
            <v-btn
              v-if="canAccess('gpms-teams') && nextRecommendedStep.routeName !== 'gpms-teams'"
              color="primary"
              variant="tonal"
              rounded="lg"
              size="small"
              class="font-weight-bold"
              prepend-icon="mdi-account-group-outline"
              @click="$router.push({ name: 'gpms-teams' })"
            >
              {{ $t('gpms.portal.myTeamBtn') }}
            </v-btn>
            <v-btn
              v-if="canAccess('gpms-proposals') && nextRecommendedStep.routeName !== 'gpms-proposals'"
              color="primary"
              variant="tonal"
              rounded="lg"
              size="small"
              class="font-weight-bold"
              prepend-icon="mdi-file-document-outline"
              @click="$router.push({ name: 'gpms-proposals' })"
            >
              {{ $t('gpms.portal.myProposalBtn') }}
            </v-btn>
            <v-btn
              v-if="canAccess('gpms-yearly-roadmaps') && nextRecommendedStep.routeName !== 'gpms-yearly-roadmaps'"
              color="primary"
              variant="tonal"
              rounded="lg"
              size="small"
              class="font-weight-bold"
              prepend-icon="mdi-timeline-clock-outline"
              @click="$router.push({ name: 'gpms-yearly-roadmaps' })"
            >
              {{ $t('gpms.portal.roadmapLinkBtn') }}
            </v-btn>
          </div>
        </div>
      </template>

      <!-- Student WITHOUT a Team -->
      <template v-else>
        <p class="text-body-2 text-medium-emphasis mb-4 gpms-wrap-text">
          {{ $t('gpms.portal.noTeamHeroDesc') }}
        </p>
        <div class="d-flex flex-wrap align-center ga-2">
          <v-btn
            color="primary"
            variant="flat"
            rounded="lg"
            size="small"
            class="font-weight-bold px-4"
            prepend-icon="mdi-folder-search-outline"
            @click="scrollToEligibleProjects"
          >
            {{ $t('gpms.portal.browseEligibleCta') }}
          </v-btn>
          <v-btn
            v-if="canAccess('gpms-teams')"
            color="primary"
            variant="tonal"
            rounded="lg"
            size="small"
            class="font-weight-bold"
            prepend-icon="mdi-account-group-outline"
            @click="$router.push({ name: 'gpms-teams' })"
          >
            {{ $t('gpms.portal.exploreTeamsBtn') }}
          </v-btn>
        </div>
      </template>
    </v-card>

    <!-- TAB 1: MY STATUS & ELIGIBLE PROJECTS -->
    <div v-if="activeTab === 'eligible'" ref="eligibleSection">
      <v-row v-if="loading">
        <v-col cols="12" md="6" lg="4" v-for="n in 3" :key="n">
          <v-skeleton-loader type="article, actions" class="gpms-card pa-2" />
        </v-col>
      </v-row>
      <template v-else>
        <!-- Eligibility Banner (ALWAYS displays clear localized status + reason) -->
        <div
          v-if="studentProfile"
          class="gpms-review-record mb-4 text-body-2"
          :class="isStudentEligible ? 'gpms-review-record--success' : 'gpms-review-record--warning'"
        >
          <v-icon
            size="20"
            :color="isStudentEligible ? 'success' : 'warning'"
            class="flex-shrink-0 mt-1"
          >
            {{ isStudentEligible ? 'mdi-check-decagram-outline' : 'mdi-alert-outline' }}
          </v-icon>
          <div class="min-w-0 flex-grow-1">
            <div class="d-flex flex-wrap align-center ga-2 mb-1">
              <strong class="text-on-surface">{{ $t('gpms.portal.eligibilityBannerTitle') }}</strong>
              <v-chip
                size="x-small"
                :color="isStudentEligible ? 'success' : 'warning'"
                variant="flat"
                label
                class="font-weight-bold"
              >
                {{ isStudentEligible ? $t('gpms.portal.eligibleBadge') : $t('gpms.portal.ineligibleBadge') }}
              </v-chip>
            </div>
            <div class="text-medium-emphasis gpms-wrap-text">
              {{ eligibilitySummaryText }}
            </div>
            <div v-if="eligibilityReasonText" class="text-caption mt-1 font-weight-medium" :class="isStudentEligible ? 'text-success' : 'text-warning'">
              {{ eligibilityReasonText }}
            </div>
          </div>
        </div>

        <GPMSErrorState
          v-if="tabErrors.eligible"
          class="mb-4"
          :title="$t('gpms.common.errorTitle')"
          :message="tabErrors.eligible"
          :loading="loading"
          @retry="loadPortalData"
        />

        <v-card v-else-if="eligibleProjects.length === 0" class="gpms-card pa-10 text-center" elevation="0">
          <v-avatar color="surface-variant" size="68" class="mb-3">
            <v-icon size="34" color="primary">mdi-folder-open-outline</v-icon>
          </v-avatar>
          <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.portal.emptyEligibleTitle') }}</h3>
          <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.portal.emptyEligibleDesc') }}</p>
        </v-card>

        <v-row v-else>
          <v-col cols="12" md="6" lg="4" v-for="p in eligibleProjects" :key="p.id">
            <v-card class="project-card gpms-card h-100 d-flex flex-column overflow-hidden" elevation="0">
              <div class="pa-4 py-3 gpms-card-top gpms-card-header">
                <v-chip size="x-small" variant="flat" label class="gpms-id-chip">
                  <span class="gpms-ltr-token">{{ p.number || `#${p.id}` }}</span>
                </v-chip>
                <v-chip size="x-small" color="success" variant="tonal" label class="font-weight-bold">
                  {{ $t('gpms.portal.availableForRegistration') }}
                </v-chip>
              </div>
              <div class="pa-4 flex-grow-1 d-flex flex-column">
                <h3 class="text-subtitle-1 font-weight-bold mb-1 text-on-surface gpms-wrap-text">{{ p.title }}</h3>
                <div class="text-caption text-primary font-weight-bold mb-2 gpms-wrap-text">
                  {{ pickLocalized(p, 'track_name', $i18n.locale) }}
                  <template v-if="pickLocalized(p, 'output_type_name', $i18n.locale)">
                    — {{ pickLocalized(p, 'output_type_name', $i18n.locale) }}
                  </template>
                </div>
                <p class="text-body-2 text-medium-emphasis flex-grow-1 mb-3 gpms-wrap-text">{{ p.description }}</p>
                <div class="d-flex flex-wrap justify-space-between align-center ga-2 pt-3 border-t">
                  <span class="text-caption font-weight-bold text-medium-emphasis">
                    <v-icon size="15" color="primary" class="me-1">mdi-account-group-outline</v-icon>
                    {{ $t('gpms.portal.capacityRange', { min: p.min_team_size || 1, max: p.max_team_size || 5 }) }}
                  </span>
                  <template v-if="studentProfile">
                    <v-tooltip v-if="hasActiveTeam" location="top" :text="$t('gpms.portal.alreadyInTeamTooltip')">
                      <template #activator="{ props: tipProps }">
                        <v-chip
                          v-bind="tipProps"
                          size="small"
                          color="secondary"
                          variant="tonal"
                          label
                          class="font-weight-bold"
                          prepend-icon="mdi-account-check-outline"
                        >
                          {{ $t('gpms.portal.alreadyInTeamChip') }}
                        </v-chip>
                      </template>
                    </v-tooltip>
                    <v-btn
                      v-else
                      size="small"
                      color="primary"
                      variant="flat"
                      rounded="lg"
                      prepend-icon="mdi-account-multiple-plus"
                      class="font-weight-bold"
                      :disabled="!isStudentEligible"
                      :loading="formingProjectId === p.id"
                      @click="formTeam(p)"
                    >
                      {{ $t('gpms.portal.formTeamBtn') }}
                    </v-btn>
                  </template>
                </div>
              </div>
            </v-card>
          </v-col>
        </v-row>
      </template>
    </div>

    <!-- TAB 2: TRACKS & CAREER PATHS -->
    <div v-else-if="activeTab === 'tracks'">
      <GPMSErrorState
        v-if="tabErrors.tracks"
        class="mb-4"
        :title="$t('gpms.common.errorTitle')"
        :message="tabErrors.tracks"
        :loading="loading"
        @retry="loadPortalData"
      />
      <v-card v-else-if="!loading && tracks.length === 0" class="gpms-card pa-10 text-center" elevation="0">
        <v-avatar color="surface-variant" size="68" class="mb-3">
          <v-icon size="34" color="primary">mdi-transit-connection-variant</v-icon>
        </v-avatar>
        <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.portal.emptyTracksTitle') }}</h3>
        <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.common.noData') }}</p>
      </v-card>
      <v-row v-else>
        <v-col cols="12" md="6" v-for="tr in tracks" :key="tr.id">
          <v-card class="gpms-card pa-5 h-100" elevation="0">
            <div class="d-flex align-center ga-3 mb-3">
              <v-avatar color="primary" variant="tonal" size="42" rounded="lg" class="flex-shrink-0">
                <v-icon color="primary" size="22">{{ tr.icon || 'mdi-robot' }}</v-icon>
              </v-avatar>
              <div class="min-w-0">
                <h3 class="text-subtitle-1 font-weight-bold mb-0 gpms-wrap-text">{{ pickLocalized(tr, 'name', $i18n.locale) }}</h3>
              </div>
            </div>
            <p class="text-body-2 text-medium-emphasis mb-3 gpms-wrap-text">{{ tr.description }}</p>
            <div class="mb-2" v-if="tr.skills && tr.skills.length">
              <div class="text-caption font-weight-bold text-medium-emphasis mb-1">{{ $t('gpms.portal.skillsLabel') }}</div>
              <div class="d-flex flex-wrap ga-1">
                <v-chip v-for="(s, i) in tr.skills" :key="i" size="x-small" color="secondary" variant="tonal" label>{{ s }}</v-chip>
              </div>
            </div>
            <div v-if="tr.career_paths && tr.career_paths.length">
              <div class="text-caption font-weight-bold text-medium-emphasis mb-1">{{ $t('gpms.portal.careersLabel') }}</div>
              <div class="d-flex flex-wrap ga-1">
                <v-chip v-for="(c, i) in tr.career_paths" :key="i" size="x-small" color="primary" variant="tonal" label>{{ c }}</v-chip>
              </div>
            </div>
          </v-card>
        </v-col>
      </v-row>
    </div>

    <!-- TAB 3: ECOSYSTEM & SHARED SERVICES -->
    <div v-else-if="activeTab === 'ecosystem'">
      <GPMSErrorState
        v-if="tabErrors.ecosystem"
        class="mb-4"
        :title="$t('gpms.common.errorTitle')"
        :message="tabErrors.ecosystem"
        :loading="loading"
        @retry="loadPortalData"
      />
      <template v-else>
        <h3 class="text-subtitle-1 font-weight-bold mb-3">{{ $t('gpms.portal.ecosystemTitle') }}</h3>
        <v-card v-if="!loading && ecosystemNodes.length === 0" class="gpms-card pa-6 text-center mb-6" elevation="0">
          <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.common.noData') }}</p>
        </v-card>
        <v-row v-else class="mb-6">
          <v-col cols="12" md="4" v-for="node in ecosystemNodes" :key="node.id">
            <v-card class="gpms-card pa-4 h-100" elevation="0">
              <div class="d-flex align-center ga-3 mb-2">
                <v-avatar color="primary" variant="tonal" size="38" rounded="lg" class="flex-shrink-0">
                  <v-icon color="primary" size="20">{{ node.icon || 'mdi-domain' }}</v-icon>
                </v-avatar>
                <div class="min-w-0">
                  <div class="font-weight-bold text-body-2 gpms-wrap-text">{{ pickLocalized(node, 'name', $i18n.locale) }}</div>
                  <div class="text-caption text-medium-emphasis">{{ localizeNodeType(node.node_type) }}</div>
                </div>
              </div>
              <p class="text-body-2 text-medium-emphasis mb-0 gpms-wrap-text">{{ node.description }}</p>
            </v-card>
          </v-col>
        </v-row>

        <h3 class="text-subtitle-1 font-weight-bold mb-3">{{ $t('gpms.portal.sharedServicesTitle') }}</h3>
        <v-card v-if="!loading && sharedServices.length === 0" class="gpms-card pa-6 text-center" elevation="0">
          <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.common.noData') }}</p>
        </v-card>
        <v-row v-else>
          <v-col cols="12" md="6" v-for="srv in sharedServices" :key="srv.id">
            <v-card class="gpms-card pa-4 h-100" elevation="0">
              <div class="gpms-card-header mb-2">
                <div class="font-weight-bold text-body-2 gpms-wrap-text">{{ pickLocalized(srv, 'name', $i18n.locale) }}</div>
                <v-chip size="x-small" :color="srv.is_future ? 'warning' : 'success'" variant="tonal" label class="font-weight-bold">
                  {{ srv.is_future ? $t('gpms.portal.futureService') : $t('gpms.portal.currentlyAvailable') }}
                </v-chip>
              </div>
              <p class="text-body-2 text-medium-emphasis mb-0 gpms-wrap-text">{{ srv.description }}</p>
            </v-card>
          </v-col>
        </v-row>
      </template>
    </div>

    <!-- TAB 4: CONTACT & INQUIRIES -->
    <div v-else-if="activeTab === 'inquiries'">
      <v-row>
        <v-col cols="12" md="5">
          <v-card class="gpms-card pa-5" elevation="0">
            <h3 class="text-subtitle-1 font-weight-bold mb-3">{{ $t('gpms.portal.inquiryFormTitle') }}</h3>
            <v-text-field
              v-model="inquiryForm.name"
              :label="$t('gpms.portal.fullNameLabel')"
              variant="outlined"
              density="compact"
              rounded="lg"
              class="mb-3"
            />
            <v-text-field
              v-model="inquiryForm.email"
              :label="$t('gpms.portal.emailLabel')"
              :placeholder="$t('gpms.portal.emailPlaceholder')"
              type="email"
              variant="outlined"
              density="compact"
              rounded="lg"
              class="mb-3"
            />
            <v-text-field
              v-model="inquiryForm.inquiry_type"
              :label="$t('gpms.portal.inquiryTopicLabel')"
              variant="outlined"
              density="compact"
              rounded="lg"
              class="mb-3"
            />
            <v-textarea
              v-model="inquiryForm.message"
              :label="$t('gpms.portal.inquiryMessageLabel')"
              variant="outlined"
              density="compact"
              rows="3"
              rounded="lg"
              class="mb-3"
            />
            <v-btn block color="primary" variant="flat" rounded="lg" class="font-weight-bold" :loading="saving" @click="submitInquiry">
              {{ $t('gpms.portal.sendInquiryBtn') }}
            </v-btn>
          </v-card>
        </v-col>

        <v-col cols="12" md="7">
          <v-card class="gpms-card pa-5 h-100" elevation="0">
            <h3 class="text-subtitle-1 font-weight-bold mb-3">{{ $t('gpms.portal.inquiriesLogTitle') }}</h3>
            <GPMSErrorState
              v-if="tabErrors.inquiries"
              :title="$t('gpms.common.errorTitle')"
              :message="tabErrors.inquiries"
              :loading="loading"
              @retry="loadPortalData"
            />
            <div v-else-if="!loading && inquiries.length === 0" class="py-8 text-center text-body-2 text-medium-emphasis">
              <v-icon size="36" color="secondary" class="mb-2">mdi-message-text-outline</v-icon>
              <div>{{ $t('gpms.portal.emptyInquiriesDesc') }}</div>
            </div>
            <div v-else class="d-flex flex-column ga-3">
              <div v-for="inq in inquiries" :key="inq.id" class="gpms-inner-panel">
                <div class="gpms-card-header mb-1">
                  <strong class="text-body-2 gpms-wrap-text">{{ inq.name }} — {{ inq.inquiry_type }}</strong>
                  <v-chip size="x-small" :color="inq.status === 'replied' ? 'success' : 'warning'" variant="tonal" label class="font-weight-bold">
                    {{ inq.status === 'replied' ? $t('gpms.portal.repliedBadge') : $t('gpms.portal.pendingReplyBadge') }}
                  </v-chip>
                </div>
                <p class="text-body-2 text-medium-emphasis mb-2 gpms-wrap-text">{{ inq.message }}</p>
                <div v-if="inq.reply" class="pa-2 rounded bg-surface border text-caption text-success gpms-wrap-text">
                  <strong>{{ $t('gpms.portal.officialReplyLabel') }}</strong> {{ inq.reply }}
                </div>
                <div v-else-if="canReplyInquiries" class="d-flex flex-wrap ga-2 mt-2">
                  <v-text-field
                    v-model="inq._replyDraft"
                    :placeholder="$t('gpms.portal.replyPlaceholder')"
                    variant="outlined"
                    density="compact"
                    hide-details
                    rounded="lg"
                    class="flex-grow-1"
                  />
                  <v-btn color="success" variant="flat" size="small" rounded="lg" @click="replyToInquiry(inq)">
                    {{ $t('gpms.portal.sendReplyBtn') }}
                  </v-btn>
                </div>
              </div>
            </div>
          </v-card>
        </v-col>
      </v-row>
    </div>
  </div>
</template>

<script>
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import GPMSWorkflowTimeline from "@/components/gpms/GPMSWorkflowTimeline.vue";
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import { hasCoreScreenAccess, notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

const NODE_TYPE_KEY_MAP = {
  institution: "institution",
  faculty: "faculty",
  lab: "lab",
  university: "university",
  department: "department",
  center: "center",
  partner: "partner",
};

export default {
  name: "StudentPortalHubView",
  components: { GPMSPageHeader, GPMSStatusBadge, GPMSWorkflowTimeline, GPMSErrorState },
  data() {
    return {
      activeTab: "eligible",
      loading: false,
      saving: false,
      formingProjectId: null,
      studentProfile: null,
      eligibilityServerReason: "",
      myTeam: null,
      myProposal: null,
      eligibleProjects: [],
      tracks: [],
      ecosystemNodes: [],
      sharedServices: [],
      inquiries: [],
      tabErrors: {
        eligible: "",
        tracks: "",
        ecosystem: "",
        inquiries: "",
      },
      inquiryForm: {
        name: "",
        email: "",
        inquiry_type: "",
        message: "",
      },
    };
  },
  computed: {
    canReplyInquiries() {
      const authStore = shared.useAuthStore?.();
      if (!authStore || this.studentProfile) return false;
      return authStore.checkPermission("edit", "gpms-contact-inquiries");
    },
    studentDisplayName() {
      if (!this.studentProfile) return "";
      return this.studentProfile.full_name_ar || this.studentProfile.full_name || this.studentProfile.username || "";
    },
    isStudentEligible() {
      if (!this.studentProfile) return false;
      return this.studentProfile.is_eligible !== false;
    },
    hasActiveTeam() {
      if (!this.myTeam) return false;
      return Number(this.myTeam.status) !== 8;
    },
    eligibilitySummaryText() {
      if (!this.studentProfile) return "";
      const p = this.studentProfile;
      const fallback = this.$t("gpms.common.unspecified");
      return this.$t("gpms.portal.eligibilityDetails", {
        name: p.full_name_ar || p.full_name || fallback,
        no: p.academic_no || "—",
        status: p.status_label || (this.isStudentEligible ? this.$t("gpms.portal.eligibleBadge") : this.$t("gpms.portal.ineligibleBadge")),
        section: p.section_name || fallback,
        spec: p.specialization_name || fallback,
      });
    },
    eligibilityReasonText() {
      if (this.eligibilityServerReason) return this.eligibilityServerReason;
      if (!this.studentProfile) return "";
      return this.isStudentEligible
        ? this.$t("gpms.portal.eligibilityOkReason")
        : this.$t("gpms.portal.eligibilityBlockedReason");
    },
    nextRecommendedStep() {
      if (!this.myTeam) {
        return {
          cta: this.$t("gpms.portal.browseEligibleCta"),
          hint: this.$t("gpms.portal.stepNoTeamHint"),
          icon: "mdi-folder-search-outline",
          action: "browse",
          routeName: "",
        };
      }
      const st = Number(this.myTeam.status);
      const propStatus = this.myProposal ? Number(this.myProposal.status) : null;
      if (st === 1) {
        return {
          cta: this.$t("gpms.portal.stepManageTeamCta"),
          hint: this.$t("gpms.portal.stepFormingHint"),
          icon: "mdi-account-group-outline",
          action: "route",
          routeName: "gpms-teams",
        };
      }
      if (st === 2 || st === 3) {
        return {
          cta: this.$t("gpms.portal.stepTrackApprovalCta"),
          hint: this.$t("gpms.portal.stepPendingApprovalHint"),
          icon: "mdi-clock-check-outline",
          action: "route",
          routeName: "gpms-teams",
        };
      }
      if (st === 4) {
        if (!this.myProposal || propStatus === 1 || propStatus === 4) {
          return {
            cta: this.$t("gpms.portal.stepSubmitProposalCta"),
            hint: propStatus === 4
              ? this.$t("gpms.portal.stepReviseProposalHint")
              : this.$t("gpms.portal.stepApprovedNoProposalHint"),
            icon: "mdi-file-upload-outline",
            action: "route",
            routeName: "gpms-proposals",
          };
        }
        if (propStatus === 6) {
          return {
            cta: this.$t("gpms.portal.stepUploadProgressCta"),
            hint: this.$t("gpms.portal.stepInProgressHint"),
            icon: "mdi-timeline-plus-outline",
            action: "route",
            routeName: "gpms-yearly-roadmaps",
          };
        }
        return {
          cta: this.$t("gpms.portal.stepTrackProposalCta"),
          hint: this.$t("gpms.portal.stepProposalPendingHint"),
          icon: "mdi-file-search-outline",
          action: "route",
          routeName: "gpms-proposals",
        };
      }
      if (st === 5) {
        return {
          cta: this.$t("gpms.portal.stepUploadProgressCta"),
          hint: this.$t("gpms.portal.stepInProgressHint"),
          icon: "mdi-timeline-plus-outline",
          action: "route",
          routeName: "gpms-yearly-roadmaps",
        };
      }
      if (st === 6 || st === 7) {
        return {
          cta: this.$t("gpms.portal.stepViewExecutedCta"),
          hint: this.$t("gpms.portal.stepCompletedHint"),
          icon: "mdi-archive-check-outline",
          action: "route",
          routeName: "gpms-executed-projects",
        };
      }
      return {
        cta: this.$t("gpms.portal.browseEligibleCta"),
        hint: this.$t("gpms.portal.stepRejectedHint"),
        icon: "mdi-folder-search-outline",
        action: "browse",
        routeName: "",
      };
    },
  },
  mounted() {
    this.inquiryForm.inquiry_type = this.$t("gpms.portal.defaultInquiryTopic");
    this.loadPortalData();
  },
  methods: {
    pickLocalized,
    canAccess(routeName) {
      const authStore = shared.useAuthStore?.();
      return hasCoreScreenAccess(this.$router, authStore, this.$state, routeName);
    },
    localizeNodeType(nodeType) {
      if (!nodeType) return "";
      const key = NODE_TYPE_KEY_MAP[String(nodeType).trim().toLowerCase()];
      if (key) {
        const tKey = `gpms.portal.nodeTypes.${key}`;
        const translated = this.$t(tKey);
        if (translated && translated !== tKey) return translated;
      }
      return nodeType;
    },
    extractList(res) {
      const d = res?.data?.data || res?.data?.results || res?.data || [];
      return Array.isArray(d) ? d : [];
    },
    errorMessage(err) {
      return err?.response?.data?.message || this.$t("gpms.common.fetchError");
    },
    scrollToEligibleProjects() {
      this.activeTab = "eligible";
      this.$nextTick(() => {
        this.$refs.eligibleSection?.scrollIntoView?.({ behavior: "smooth", block: "start" });
      });
    },
    executeNextStep() {
      const step = this.nextRecommendedStep;
      if (step.action === "browse") {
        this.scrollToEligibleProjects();
      } else if (step.routeName && this.canAccess(step.routeName)) {
        this.$router.push({ name: step.routeName });
      } else if (step.routeName) {
        this.$router.push({ name: step.routeName });
      }
    },
    async loadPortalData() {
      this.loading = true;
      this.eligibilityServerReason = "";
      this.tabErrors = { eligible: "", tracks: "", ecosystem: "", inquiries: "" };

      const [pubRes, trRes, ecoRes, srvRes, inqRes, lookRes, myTeamRes] = await Promise.allSettled([
        shared.api.get("gpms/suggested-project/public-catalog/"),
        shared.api.get("gpms/project-track/"),
        shared.api.get("gpms/ecosystem-node/"),
        shared.api.get("gpms/shared-service/"),
        shared.api.get("gpms/contact-inquiry/"),
        shared.api.get("gpms/ums-lookups/"),
        shared.api.get("gpms/team/my-team/"),
      ]);

      this.myTeam = myTeamRes.status === "fulfilled" ? myTeamRes.value?.data?.data || null : null;
      this.myProposal = null;

      if (this.myTeam?.id) {
        try {
          const propRes = await shared.api.get("gpms/proposal/");
          const list = this.extractList(propRes);
          this.myProposal = list.find((p) => Number(p.fk_team) === Number(this.myTeam.id)) || list[0] || null;
        } catch {
          this.myProposal = null;
        }
      }

      const uCtx = lookRes.status === "fulfilled" ? lookRes.value?.data?.data?.current_user : null;
      const authStore = shared.useAuthStore?.();

      if (uCtx?.student_profile) {
        this.studentProfile = { ...uCtx.student_profile };
        try {
          const elRes = await shared.api.get("gpms/suggested-project/eligible-for-me/");
          if (elRes?.data?.data?.projects) {
            this.studentProfile = {
              ...uCtx.student_profile,
              ...(elRes.data.data.student_profile || {}),
            };
            this.eligibleProjects = elRes.data.data.projects;
          } else if (pubRes.status === "fulfilled") {
            this.eligibleProjects = this.extractList(pubRes.value);
          } else {
            this.eligibleProjects = [];
            this.tabErrors.eligible = this.errorMessage(pubRes.reason);
          }
        } catch (elErr) {
          const serverMsg = elErr?.response?.data?.message || "";
          if (elErr?.response?.status === 400 || elErr?.response?.status === 403) {
            this.eligibilityServerReason = serverMsg;
            if (serverMsg && this.studentProfile.is_eligible !== false) {
              this.studentProfile = { ...this.studentProfile, is_eligible: false };
            }
          }
          if (pubRes.status === "fulfilled") {
            this.eligibleProjects = this.extractList(pubRes.value);
          } else {
            this.eligibleProjects = [];
            this.tabErrors.eligible = serverMsg || this.errorMessage(elErr);
          }
        }
      } else {
        this.studentProfile = null;
        if (pubRes.status === "fulfilled") {
          this.eligibleProjects = this.extractList(pubRes.value);
        } else {
          this.eligibleProjects = [];
          this.tabErrors.eligible = this.errorMessage(pubRes.reason);
        }
      }

      // Prefill real user name and email (never fabricated username@gpms.edu)
      if (!this.inquiryForm.name) {
        this.inquiryForm.name =
          uCtx?.full_name_ar ||
          uCtx?.student_profile?.full_name_ar ||
          authStore?.userDisplayName ||
          uCtx?.username ||
          "";
      }
      if (!this.inquiryForm.email) {
        const realEmail =
          uCtx?.email ||
          uCtx?.student_profile?.email ||
          authStore?.user?.email ||
          "";
        if (realEmail) {
          this.inquiryForm.email = realEmail;
        }
      }

      if (trRes.status === "fulfilled") {
        this.tracks = this.extractList(trRes.value);
      } else {
        this.tracks = [];
        this.tabErrors.tracks = this.errorMessage(trRes.reason);
      }

      if (ecoRes.status === "fulfilled" || srvRes.status === "fulfilled") {
        this.ecosystemNodes = ecoRes.status === "fulfilled" ? this.extractList(ecoRes.value) : [];
        this.sharedServices = srvRes.status === "fulfilled" ? this.extractList(srvRes.value) : [];
      } else {
        this.ecosystemNodes = [];
        this.sharedServices = [];
        this.tabErrors.ecosystem = this.errorMessage(ecoRes.reason);
      }

      if (inqRes.status === "fulfilled") {
        this.inquiries = this.extractList(inqRes.value);
      } else {
        this.inquiries = [];
        this.tabErrors.inquiries = this.errorMessage(inqRes.reason);
      }

      this.loading = false;
    },
    async formTeam(project) {
      if (this.hasActiveTeam) {
        this.showToast(this.$t("gpms.portal.alreadyInTeamTooltip"), "warning");
        return;
      }
      this.formingProjectId = project.id;
      try {
        await shared.api.post("gpms/team/create-by-student/", { fk_project: project.id });
        this.showToast(this.$t("gpms.portal.teamCreatedSuccess"), "success");
        setTimeout(() => this.$router.push({ name: "gpms-teams" }), 800);
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.portal.teamCreateError");
        this.showToast(msg, "error");
      } finally {
        this.formingProjectId = null;
      }
    },
    async submitInquiry() {
      if (!this.inquiryForm.name?.trim() || !this.inquiryForm.email?.trim() || !this.inquiryForm.message?.trim()) {
        this.showToast(this.$t("gpms.portal.inquiryValidation"), "warning");
        return;
      }
      this.saving = true;
      try {
        const payload = {
          name: this.inquiryForm.name.trim(),
          email: this.inquiryForm.email.trim(),
          inquiry_type: (this.inquiryForm.inquiry_type || this.$t("gpms.portal.defaultInquiryTopic")).trim(),
          message: this.inquiryForm.message.trim(),
        };
        if (this.studentProfile?.student_id) {
          payload.fk_student_id = this.studentProfile.student_id;
        }
        if (this.studentProfile?.branch_name) {
          payload.university = this.studentProfile.branch_name;
        }
        await shared.api.post("gpms/contact-inquiry/", payload);
        this.showToast(this.$t("gpms.portal.inquirySentSuccess"), "success");
        this.inquiryForm.message = "";
        await this.loadPortalData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.portal.inquirySendError");
        this.showToast(msg, "error");
      } finally {
        this.saving = false;
      }
    },
    async replyToInquiry(inq) {
      if (!inq._replyDraft?.trim()) return;
      try {
        await shared.api.post(`gpms/contact-inquiry/${inq.id}/reply/`, {
          reply: inq._replyDraft.trim(),
        });
        this.showToast(this.$t("gpms.portal.replySentSuccess"), "success");
        await this.loadPortalData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.portal.replyPermissionError");
        this.showToast(msg, "error");
      }
    },
    showToast(text, color = "success") {
      notifyToast(text, color);
    },
  },
};
</script>

<style scoped>
.min-w-0 {
  min-width: 0;
}

.gpms-wrap-text {
  overflow-wrap: anywhere;
}

.project-hub-hero {
  border-inline-start: 4px solid rgb(var(--v-theme-primary));
}

.gpms-wrap-chip {
  height: auto;
  min-height: 28px;
  padding-block: 4px;
  max-width: 100%;
}

.gpms-wrap-chip :deep(.v-chip__content) {
  white-space: normal;
  overflow-wrap: anywhere;
  line-height: 1.4;
}
</style>
