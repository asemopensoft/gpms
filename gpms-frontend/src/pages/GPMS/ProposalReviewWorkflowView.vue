<template>
  <div class="proposal-review-workflow gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.proposals.title')"
      :description="$t('gpms.proposals.description')"
      icon="mdi-file-check-outline"
      show-refresh
      :loading="loading"
      @refresh="fetchProposals"
    >
      <template #actions>
        <v-btn
          v-if="canSubmitProposal"
          color="primary"
          variant="flat"
          prepend-icon="mdi-file-upload-outline"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          @click="openUploadVersionDialog"
        >
          {{ $t('gpms.proposals.uploadVersionBtn') }}
        </v-btn>
      </template>
    </GPMSPageHeader>

    <GPMSErrorState
      v-if="fetchError"
      :message="fetchError"
      :loading="loading"
      class="mb-4"
      @retry="fetchProposals"
    />

    <v-row v-else-if="loading && proposals.length === 0">
      <v-col cols="12" md="5" lg="4">
        <v-skeleton-loader type="list-item-two-line@4" class="rounded-lg border" />
      </v-col>
      <v-col cols="12" md="7" lg="8">
        <v-skeleton-loader type="article, paragraph, actions" class="rounded-lg border" />
      </v-col>
    </v-row>

    <v-row v-else>
      <!-- MASTER COLUMN -->
      <v-col cols="12" md="5" lg="4">
        <v-card class="gpms-card h-100 pa-4" elevation="0">
          <div class="gpms-card-header mb-3">
            <h3 class="text-subtitle-1 font-weight-bold mb-0">{{ $t('gpms.proposals.submittedListTitle') }}</h3>
            <v-chip size="x-small" color="primary" variant="tonal" label class="font-weight-bold">
              {{ filteredProposals.length }}
            </v-chip>
          </div>

          <v-select
            v-model="statusFilter"
            :items="statusOptions"
            item-title="title"
            item-value="value"
            :label="$t('gpms.proposals.filterByStatus')"
            variant="outlined"
            density="compact"
            hide-details
            rounded="lg"
            class="mb-3"
          />

          <v-divider class="mb-3" />

          <div v-if="filteredProposals.length === 0" class="py-8 px-3 text-center">
            <v-avatar color="surface-variant" size="56" class="mb-3">
              <v-icon size="28" color="primary">mdi-file-document-outline</v-icon>
            </v-avatar>
            <h4 class="text-subtitle-2 font-weight-bold mb-1">{{ $t('gpms.proposals.emptyFilteredTitle') }}</h4>
            <p class="text-caption text-medium-emphasis mb-3">{{ $t('gpms.proposals.emptyFilteredSubtitle') }}</p>
            <div class="d-flex flex-wrap justify-center ga-2">
              <v-btn
                v-if="statusFilter !== 'all'"
                color="primary"
                variant="tonal"
                size="small"
                rounded="lg"
                class="font-weight-bold"
                @click="statusFilter = 'all'"
              >
                {{ $t('gpms.proposals.resetFilterBtn') }}
              </v-btn>
              <v-btn
                v-else-if="canSubmitProposal"
                color="primary"
                variant="flat"
                size="small"
                rounded="lg"
                prepend-icon="mdi-file-upload-outline"
                class="font-weight-bold"
                @click="openUploadVersionDialog"
              >
                {{ $t('gpms.proposals.uploadVersionBtn') }}
              </v-btn>
            </div>
          </div>

          <div v-else class="proposal-master-list d-flex flex-column ga-2">
            <button
              v-for="p in filteredProposals"
              :key="p.id"
              type="button"
              class="proposal-master-item text-start"
              :class="{ 'is-selected': selectedProposal && selectedProposal.id === p.id }"
              @click="selectProposal(p)"
            >
              <div class="proposal-master-item__title">
                {{ p.title }}
              </div>
              <div class="proposal-master-item__meta">
                <span class="text-caption text-medium-emphasis font-weight-medium">
                  <v-icon size="13" class="me-1">mdi-account-group-outline</v-icon>
                  {{ p.team_label || $t('gpms.teams.teamBadge', { id: p.fk_team }) }}
                </span>
                <GPMSStatusBadge domain="proposal" :value="p.status" :label="p.status_label" size="x-small" />
              </div>
            </button>
          </div>
        </v-card>
      </v-col>

      <!-- DETAIL REVIEW CONSOLE -->
      <v-col cols="12" md="7" lg="8">
        <v-card v-if="!selectedProposal" class="gpms-card pa-8 pa-md-10 text-center h-100 d-flex flex-column align-center justify-center" elevation="0">
          <v-avatar color="surface-variant" size="72" class="mb-3">
            <v-icon size="36" color="primary">mdi-file-find-outline</v-icon>
          </v-avatar>
          <h3 class="text-subtitle-1 font-weight-bold mb-1">
            {{ filteredProposals.length === 0 ? $t('gpms.proposals.emptyFilteredTitle') : $t('gpms.proposals.emptySelectionTitle') }}
          </h3>
          <p class="text-body-2 text-medium-emphasis mb-0">
            {{ filteredProposals.length === 0 ? $t('gpms.proposals.emptyFilteredSubtitle') : $t('gpms.proposals.emptySelectionSubtitle') }}
          </p>
        </v-card>

        <v-card v-else class="gpms-card overflow-hidden" elevation="0">
          <!-- Proposal Header -->
          <div class="pa-4 pa-md-5 gpms-card-top">
            <div class="gpms-card-header mb-2">
              <div class="gpms-card-header__start">
                <v-chip size="x-small" variant="flat" label class="gpms-id-chip">
                  {{ $t('gpms.proposals.proposalBadge', { id: selectedProposal.id }) }}
                </v-chip>
                <v-chip size="x-small" color="info" variant="tonal" label class="font-weight-bold">
                  {{ $t('gpms.proposals.activeVersion', { version: selectedProposal.current_version || 1 }) }}
                </v-chip>
              </div>

              <div class="d-flex flex-wrap align-center ga-2">
                <GPMSStatusBadge domain="proposal" :value="selectedProposal.status" :label="selectedProposal.status_label" />
                <v-btn
                  v-if="canReopenProposal && selectedProposal.status === 7"
                  color="warning"
                  variant="flat"
                  size="small"
                  rounded="lg"
                  prepend-icon="mdi-lock-open-variant-outline"
                  class="font-weight-bold"
                  @click="openReopenDialog"
                >
                  {{ $t('gpms.proposals.reopenBtn') }}
                </v-btn>
              </div>
            </div>

            <h2 class="text-h6 font-weight-bold text-on-surface mb-2">{{ selectedProposal.title }}</h2>

            <div class="d-flex flex-wrap ga-4 text-caption text-medium-emphasis">
              <span>
                <v-icon size="14" color="primary" class="me-1">mdi-account-group-outline</v-icon>
                <strong class="text-on-surface">{{ selectedProposal.team_label || $t('gpms.teams.teamBadge', { id: selectedProposal.fk_team }) }}</strong>
              </span>
              <span>
                <v-icon size="14" color="primary" class="me-1">mdi-account-tie-outline</v-icon>
                {{ $t('gpms.proposals.supervisorPrefix', { name: selectedProposal.supervisor_employee_id && selectedProposal.supervisor_name ? selectedProposal.supervisor_name : $t('gpms.teams.pendingAssignment') }) }}
              </span>
            </div>
          </div>

          <div class="pa-4 pa-md-5">
            <GPMSWorkflowTimeline domain="proposal" :current="selectedProposal.status" class="mb-4" />

            <!-- Version Switcher & Active Version PDF Actions -->
            <div v-if="proposalVersions.length > 0" class="mb-4">
              <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-3">
                <div class="d-flex align-center flex-wrap ga-2">
                  <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.proposals.versionsHistory') }}</span>
                  <v-btn-toggle v-model="selectedVersionId" mandatory density="compact" color="primary" variant="outlined" rounded="lg" class="flex-wrap">
                    <v-btn v-for="v in proposalVersions" :key="v.id" :value="v.id" size="small" class="font-weight-bold">
                      {{ $t('gpms.proposals.versionBtn', { version: v.version_number }) }}
                    </v-btn>
                  </v-btn-toggle>
                </div>

                <div v-if="currentVersion && currentVersion.file" class="d-flex flex-wrap align-center ga-2">
                  <v-btn
                    color="info"
                    variant="tonal"
                    size="small"
                    rounded="lg"
                    prepend-icon="mdi-eye-outline"
                    class="font-weight-bold"
                    :loading="pdfActionVersionId === currentVersion.id && pdfActionType === 'preview'"
                    @click="previewProtectedPdf(currentVersion)"
                  >
                    {{ $t('gpms.proposals.previewPdfBtn', { version: currentVersion.version_number }) }}
                  </v-btn>
                  <v-btn
                    color="primary"
                    variant="tonal"
                    size="small"
                    rounded="lg"
                    prepend-icon="mdi-file-pdf-box"
                    class="font-weight-bold"
                    :loading="pdfActionVersionId === currentVersion.id && pdfActionType === 'download'"
                    @click="downloadProtectedPdf(currentVersion)"
                  >
                    {{ $t('gpms.proposals.downloadPdfBtn', { version: currentVersion.version_number }) }}
                  </v-btn>
                </div>
              </div>

              <!-- Per-Version PDF Files List (Preview + Download on every ProposalVersion) -->
              <div class="gpms-inner-panel pa-3">
                <div class="text-caption font-weight-bold text-medium-emphasis mb-2 d-flex align-center ga-1">
                  <v-icon size="15">mdi-folder-multiple-outline</v-icon>
                  <span>{{ $t('gpms.proposals.versionFilesTitle') }}</span>
                </div>
                <div class="d-flex flex-column ga-2">
                  <div
                    v-for="v in proposalVersions"
                    :key="`file-${v.id}`"
                    class="proposal-version-row"
                    :class="{ 'proposal-version-row--active': currentVersion && currentVersion.id === v.id }"
                  >
                    <div class="d-flex align-center flex-wrap ga-2 min-w-0">
                      <v-chip size="x-small" :color="currentVersion && currentVersion.id === v.id ? 'primary' : 'default'" variant="tonal" label class="font-weight-bold">
                        v{{ v.version_number }}
                      </v-chip>
                      <span class="text-caption text-medium-emphasis text-truncate">
                        {{ $t('gpms.proposals.versionSubmittedBy', { name: v.submitted_by_name || $t('gpms.common.unspecified') }) }}
                      </span>
                      <span v-if="v.submitted_at" class="text-caption text-medium-emphasis gpms-date">
                        · {{ formatDate(v.submitted_at) }}
                      </span>
                    </div>

                    <div class="d-flex align-center flex-wrap ga-1 flex-shrink-0">
                      <template v-if="v.file">
                        <v-btn
                          color="info"
                          variant="text"
                          size="x-small"
                          rounded="lg"
                          prepend-icon="mdi-eye-outline"
                          class="font-weight-bold"
                          :loading="pdfActionVersionId === v.id && pdfActionType === 'preview'"
                          @click="previewProtectedPdf(v)"
                        >
                          {{ $t('gpms.common.view') }}
                        </v-btn>
                        <v-btn
                          color="primary"
                          variant="text"
                          size="x-small"
                          rounded="lg"
                          prepend-icon="mdi-download-outline"
                          class="font-weight-bold"
                          :loading="pdfActionVersionId === v.id && pdfActionType === 'download'"
                          @click="downloadProtectedPdf(v)"
                        >
                          {{ $t('gpms.common.download') }}
                        </v-btn>
                      </template>
                      <span v-else class="text-caption text-disabled">{{ $t('gpms.proposals.noPdfAttached') }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <template v-if="currentVersion">
              <div class="mb-4">
                <h4 class="gpms-section-heading mb-1">
                  <v-icon size="16" class="text-medium-emphasis">mdi-alert-box-outline</v-icon>
                  <span>{{ $t('gpms.proposals.sec1Title') }}</span>
                </h4>
                <div class="gpms-inner-panel text-body-2">
                  {{ currentVersion.problem_statement || $t('gpms.proposals.sec1Empty') }}
                </div>
              </div>

              <div class="mb-4">
                <h4 class="gpms-section-heading mb-1">
                  <v-icon size="16" class="text-medium-emphasis">mdi-lightbulb-on-outline</v-icon>
                  <span>{{ $t('gpms.proposals.sec2Title') }}</span>
                </h4>
                <div class="gpms-inner-panel text-body-2">
                  {{ currentVersion.proposed_solution || $t('gpms.proposals.sec2Empty') }}
                </div>
              </div>

              <v-row class="mb-4">
                <v-col cols="12" md="6">
                  <h4 class="gpms-section-heading mb-1">
                    <v-icon size="16" class="text-medium-emphasis">mdi-cog-sync-outline</v-icon>
                    <span>{{ $t('gpms.proposals.sec3Title') }}</span>
                  </h4>
                  <div class="gpms-inner-panel text-body-2 h-100">
                    {{ currentVersion.methodology || $t('gpms.proposals.sec3Empty') }}
                  </div>
                </v-col>

                <v-col cols="12" md="6">
                  <h4 class="gpms-section-heading mb-1">
                    <v-icon size="16" class="text-medium-emphasis">mdi-calendar-clock</v-icon>
                    <span>{{ $t('gpms.proposals.sec4Title') }}</span>
                  </h4>
                  <div class="gpms-inner-panel text-body-2 h-100">
                    {{ currentVersion.work_plan || $t('gpms.proposals.sec4Empty') }}
                  </div>
                </v-col>
              </v-row>

              <div v-if="Array.isArray(currentVersion.technologies) && currentVersion.technologies.length" class="mb-4">
                <h4 class="gpms-section-heading mb-2">
                  <v-icon size="16" class="text-medium-emphasis">mdi-chip</v-icon>
                  <span>{{ $t('gpms.proposals.sec5Title') }}</span>
                </h4>
                <div class="d-flex flex-wrap ga-2">
                  <v-chip
                    v-for="(tech, idx) in currentVersion.technologies"
                    :key="`tech-${idx}`"
                    size="small"
                    color="secondary"
                    variant="tonal"
                    label
                    class="font-weight-medium"
                  >
                    {{ tech }}
                  </v-chip>
                </div>
              </div>

              <div v-if="currentVersion.reviews && currentVersion.reviews.length" class="mb-4">
                <h4 class="gpms-section-heading mb-2">
                  <v-icon size="16" class="text-medium-emphasis">mdi-comment-check-outline</v-icon>
                  <span>{{ $t('gpms.proposals.reviewsHistoryTitle', { version: currentVersion.version_number }) }}</span>
                </h4>
                <div
                  v-for="rev in currentVersion.reviews"
                  :key="rev.id"
                  class="gpms-review-record mb-2 text-body-2"
                  :class="rev.decision === 1 ? 'gpms-review-record--success' : (rev.decision === 3 ? 'gpms-review-record--warning' : 'gpms-review-record--error')"
                >
                  <v-icon
                    size="18"
                    :color="rev.decision === 1 ? 'success' : (rev.decision === 3 ? 'warning' : 'error')"
                    class="flex-shrink-0 mt-1"
                  >
                    {{ rev.decision === 1 ? 'mdi-check-circle-outline' : (rev.decision === 3 ? 'mdi-alert-circle-outline' : 'mdi-close-circle-outline') }}
                  </v-icon>
                  <div class="min-w-0 flex-grow-1">
                    <div>
                      <strong class="text-on-surface">{{ rev.reviewer_name }} ({{ rev.decision_label }} — {{ $t('gpms.proposals.scoreLabel', { score: rev.score ?? '-' }) }}):</strong>
                      <span class="ms-1 text-medium-emphasis">{{ rev.review_notes }}</span>
                    </div>
                    <div v-if="rev.criteria_set_name" class="text-caption text-medium-emphasis mt-1">
                      {{ $t('gpms.proposals.rubricUsedLabel', { name: rev.criteria_set_name }) }}
                    </div>
                  </div>
                </div>
              </div>

              <div v-if="proposalChairDecisions.length" class="mb-4">
                <h4 class="gpms-section-heading mb-2">
                  <v-icon size="16" class="text-medium-emphasis">mdi-seal-variant</v-icon>
                  <span>{{ $t('gpms.proposals.chairTab') }}</span>
                </h4>
                <div
                  v-for="dec in proposalChairDecisions"
                  :key="dec.id"
                  class="gpms-review-record mb-2 text-body-2"
                  :class="dec.decision === 1 ? 'gpms-review-record--success' : (dec.decision === 3 ? 'gpms-review-record--warning' : 'gpms-review-record--error')"
                >
                  <v-icon
                    size="18"
                    :color="dec.decision === 1 ? 'success' : (dec.decision === 3 ? 'warning' : 'error')"
                    class="flex-shrink-0 mt-1"
                  >
                    {{ dec.decision === 1 ? 'mdi-check-circle-outline' : (dec.decision === 3 ? 'mdi-alert-circle-outline' : 'mdi-close-circle-outline') }}
                  </v-icon>
                  <div class="flex-grow-1 min-w-0">
                    <div class="d-flex justify-space-between align-center flex-wrap ga-1">
                      <strong class="text-on-surface">
                        {{ dec.actor_name || $t('gpms.common.system') }} ({{ dec.decision_label }}<template v-if="dec.version_number || selectedProposal?.current_version"> — v{{ dec.version_number || selectedProposal?.current_version }}</template>)
                      </strong>
                      <span class="text-caption text-medium-emphasis gpms-date">{{ formatDate(dec.decided_at) }}</span>
                    </div>
                    <div v-if="dec.reason" class="mt-1 text-medium-emphasis">{{ dec.reason }}</div>
                  </div>
                </div>
              </div>
            </template>

            <v-divider v-if="showDecisionConsole" class="my-5" />

            <!-- ROLE-FILTERED & STAGE-GATED WORKFLOW DECISION CONSOLE -->
            <div v-if="showDecisionConsole" class="gpms-inner-panel pa-4">
              <div class="gpms-card-header mb-3">
                <div class="d-flex align-center ga-2">
                  <v-icon color="primary" size="20">mdi-gavel</v-icon>
                  <h3 class="text-subtitle-1 font-weight-bold mb-0">{{ $t('gpms.proposals.decisionConsoleTitle') }}</h3>
                </div>
                <span class="text-caption text-medium-emphasis">{{ $t('gpms.proposals.decisionConsoleSubtitle') }}</span>
              </div>

              <v-tabs
                v-if="showSupervisorTab && showChairTab"
                v-model="decisionRole"
                color="primary"
                density="comfortable"
                class="mb-4"
              >
                <v-tab value="supervisor" class="font-weight-bold">
                  <v-icon start size="18">mdi-account-tie</v-icon>
                  {{ $t('gpms.proposals.supervisorTab') }}
                </v-tab>
                <v-tab value="chair" class="font-weight-bold">
                  <v-icon start size="18">mdi-seal</v-icon>
                  {{ $t('gpms.proposals.chairTab') }}
                </v-tab>
              </v-tabs>

              <div v-else class="mb-3">
                <v-chip color="primary" variant="tonal" size="small" label class="font-weight-bold">
                  <v-icon start size="16">{{ showSupervisorTab ? 'mdi-account-tie' : 'mdi-seal' }}</v-icon>
                  {{ showSupervisorTab ? $t('gpms.proposals.supervisorTab') : $t('gpms.proposals.chairTab') }}
                </v-chip>
              </div>

              <!-- SUPERVISOR REVIEW TAB -->
              <div v-if="decisionRole === 'supervisor' && showSupervisorTab">
                <v-alert
                  v-if="!canSubmitSupervisorReview"
                  type="info"
                  variant="tonal"
                  density="comfortable"
                  rounded="lg"
                  class="text-body-2"
                >
                  {{ $t('gpms.proposals.stageNotReadySupervisor', { version: selectedProposal.current_version || 1 }) }}
                </v-alert>

                <template v-else>
                  <v-row dense class="mb-2">
                    <v-col cols="12" :sm="hasRubricCriteria ? 6 : 4">
                      <v-select
                        v-model="supervisorDecision"
                        :items="decisionOptions"
                        item-title="title"
                        item-value="value"
                        :label="$t('gpms.proposals.supervisorDecisionLabel')"
                        variant="outlined"
                        density="compact"
                        rounded="lg"
                      />
                    </v-col>
                    <v-col cols="12" :sm="hasRubricCriteria ? 6 : 4">
                      <v-select
                        v-model="selectedCriteriaSetId"
                        :items="availableCriteriaSets"
                        :item-title="(c) => pickLocalized(c, 'name', $i18n.locale)"
                        item-value="id"
                        :label="$t('gpms.proposals.criteriaSetLabel')"
                        variant="outlined"
                        density="compact"
                        clearable
                        rounded="lg"
                        :loading="criteriaLoading"
                        @update:model-value="onCriteriaSetChanged"
                      />
                    </v-col>
                    <v-col v-if="!hasRubricCriteria" cols="12" sm="4">
                      <v-text-field
                        v-model.number="supervisorScore"
                        :label="$t('gpms.proposals.scoreInputLabel')"
                        type="number"
                        max="100"
                        min="0"
                        placeholder="0 - 100"
                        variant="outlined"
                        density="compact"
                        rounded="lg"
                      />
                    </v-col>
                  </v-row>

                  <!-- WEIGHTED CRITERIA RUBRIC -->
                  <div v-if="hasRubricCriteria" class="proposal-rubric-box mb-4 pa-3">
                    <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-3">
                      <div class="d-flex align-center flex-wrap ga-2">
                        <v-icon size="18" color="primary">mdi-scale-balance</v-icon>
                        <span class="text-subtitle-2 font-weight-bold text-on-surface">
                          {{ $t('gpms.proposals.rubricTitle') }}
                        </span>
                        <v-chip
                          v-if="isUsingAutoResolvedRubric"
                          size="x-small"
                          color="success"
                          variant="tonal"
                          label
                          class="font-weight-bold"
                        >
                          {{ $t('gpms.proposals.rubricAutoResolved') }}
                        </v-chip>
                      </div>
                      <span class="text-caption text-medium-emphasis">
                        {{ $t('gpms.proposals.rubricProgress', { scored: scoredCriteriaCount, total: activeCriteria.length }) }}
                      </span>
                    </div>

                    <div class="d-flex flex-column ga-3">
                      <div
                        v-for="crit in activeCriteria"
                        :key="crit.id"
                        class="proposal-criterion-row pa-3"
                      >
                        <div class="d-flex align-start justify-space-between flex-wrap ga-2 mb-2">
                          <div class="min-w-0 flex-grow-1">
                            <div class="text-body-2 font-weight-bold text-on-surface">
                              {{ pickLocalized(crit, 'name', $i18n.locale) }}
                            </div>
                            <div v-if="crit.description" class="text-caption text-medium-emphasis mt-1">
                              {{ crit.description }}
                            </div>
                          </div>
                          <v-chip size="x-small" color="primary" variant="tonal" label class="font-weight-bold flex-shrink-0">
                            {{ $t('gpms.proposals.rubricWeightBadge', { weight: formatWeight(crit.weight) }) }}
                          </v-chip>
                        </div>

                        <div class="d-flex align-center flex-wrap ga-3">
                          <div class="flex-grow-1 proposal-criterion-slider">
                            <v-slider
                              :model-value="criterionScores[crit.id] ?? 0"
                              min="0"
                              max="100"
                              step="1"
                              color="primary"
                              thumb-label
                              hide-details
                              density="compact"
                              @update:model-value="(val) => setCriterionScore(crit.id, val)"
                            />
                          </div>
                          <v-text-field
                            :model-value="criterionScores[crit.id]"
                            type="number"
                            min="0"
                            max="100"
                            step="1"
                            :label="$t('gpms.proposals.rubricCriterionScore')"
                            placeholder="0-100"
                            variant="outlined"
                            density="compact"
                            hide-details
                            rounded="lg"
                            class="proposal-criterion-input"
                            @update:model-value="(val) => setCriterionScore(crit.id, val)"
                          />
                        </div>
                      </div>
                    </div>

                    <v-divider class="my-3" />

                    <div class="d-flex align-center justify-space-between flex-wrap ga-2">
                      <span class="text-body-2 font-weight-bold text-on-surface">
                        {{ $t('gpms.proposals.rubricWeightedTotal') }}
                      </span>
                      <v-chip
                        :color="liveWeightedScore !== null ? 'primary' : 'default'"
                        variant="flat"
                        size="small"
                        label
                        class="font-weight-bold gpms-ltr-token"
                        dir="ltr"
                      >
                        {{ liveWeightedScore !== null ? `${liveWeightedScore.toFixed(2)} / 100` : '— / 100' }}
                      </v-chip>
                    </div>
                  </div>

                  <v-textarea
                    v-model="supervisorNotes"
                    :label="$t('gpms.proposals.supervisorNotesLabel')"
                    variant="outlined"
                    density="compact"
                    rows="3"
                    rounded="lg"
                    class="mb-3"
                  />

                  <div class="d-flex justify-end">
                    <v-btn
                      color="primary"
                      variant="flat"
                      rounded="lg"
                      class="font-weight-bold px-6"
                      prepend-icon="mdi-send-check"
                      :loading="actionLoading"
                      :disabled="!canSubmitSupervisorReview"
                      @click="submitSupervisorReview"
                    >
                      {{ $t('gpms.proposals.submitSupervisorBtn') }}
                    </v-btn>
                  </div>
                </template>
              </div>

              <!-- DEPARTMENT CHAIR DECISION TAB -->
              <div v-else-if="decisionRole === 'chair' && showChairTab">
                <v-alert
                  v-if="!canSubmitChairDecision"
                  type="info"
                  variant="tonal"
                  density="comfortable"
                  rounded="lg"
                  class="text-body-2"
                >
                  {{ $t('gpms.proposals.stageNotReadyChair', { version: selectedProposal.current_version || 1 }) }}
                </v-alert>

                <template v-else>
                  <v-select
                    v-model="chairDecision"
                    :items="chairDecisionOptions"
                    item-title="title"
                    item-value="value"
                    :label="$t('gpms.proposals.chairDecisionLabel')"
                    variant="outlined"
                    density="compact"
                    rounded="lg"
                    class="mb-3"
                  />

                  <v-textarea
                    v-model="chairNotes"
                    :label="$t('gpms.proposals.chairNotesLabel')"
                    variant="outlined"
                    density="compact"
                    rows="3"
                    rounded="lg"
                    class="mb-3"
                  />

                  <div class="d-flex justify-end">
                    <v-btn
                      color="primary"
                      variant="flat"
                      rounded="lg"
                      class="font-weight-bold px-6"
                      prepend-icon="mdi-seal-variant"
                      :loading="actionLoading"
                      :disabled="!canSubmitChairDecision"
                      @click="submitChairDecision"
                    >
                      {{ $t('gpms.proposals.submitChairBtn') }}
                    </v-btn>
                  </div>
                </template>
              </div>
            </div>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- UPLOAD PROPOSAL VERSION DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="uploadDialog"
      :title="$t('gpms.proposals.uploadDialogTitle')"
      width="680"
      height="auto"
    >
      <v-alert type="info" variant="tonal" density="compact" rounded="lg" class="mb-4 text-caption">
        {{ $t('gpms.proposals.uploadInfo') }}
      </v-alert>

      <v-alert
        v-if="isStudentOnly && selectableTeams.length === 0 && !uploadForm.proposal_id"
        type="warning"
        variant="tonal"
        density="compact"
        rounded="lg"
        class="mb-4 text-caption"
      >
        {{ $t('gpms.proposals.noOwnTeamWarning') }}
      </v-alert>

      <v-select
        v-model="uploadForm.proposal_id"
        :items="proposals"
        item-title="title"
        item-value="id"
        :label="$t('gpms.proposals.existingProposalLabel')"
        variant="outlined"
        density="compact"
        clearable
        rounded="lg"
        class="mb-3"
      />

      <v-row v-if="!uploadForm.proposal_id" dense>
        <v-col cols="12" sm="6">
          <v-select
            v-model="uploadForm.fk_team"
            :items="selectableTeams"
            :item-title="formatTeamOptionTitle"
            item-value="id"
            :label="$t('gpms.proposals.teamLabel')"
            :readonly="isStudentOnly"
            :hint="isStudentOnly && uploadForm.fk_team ? $t('gpms.proposals.ownTeamAutoSelected') : ''"
            :persistent-hint="isStudentOnly && Boolean(uploadForm.fk_team)"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
        <v-col cols="12" sm="6">
          <v-text-field
            v-model="uploadForm.new_title"
            :label="$t('gpms.proposals.newProposalTitleLabel')"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
      </v-row>

      <v-file-input
        v-model="uploadForm.pdfFile"
        accept=".pdf,application/pdf"
        :label="$t('gpms.proposals.pdfFileLabel')"
        :hint="$t('gpms.proposals.pdfSizeHint', { max: maxPdfSizeMb })"
        persistent-hint
        show-size
        prepend-icon="mdi-file-pdf-box"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />

      <v-textarea
        v-model="uploadForm.problem_statement"
        :label="$t('gpms.proposals.problemStatementLabel')"
        variant="outlined"
        density="compact"
        rows="2"
        rounded="lg"
        class="mb-3"
      />

      <v-textarea
        v-model="uploadForm.proposed_solution"
        :label="$t('gpms.proposals.proposedSolutionLabel')"
        variant="outlined"
        density="compact"
        rows="2"
        rounded="lg"
        class="mb-3"
      />

      <v-textarea
        v-model="uploadForm.methodology"
        :label="$t('gpms.proposals.methodologyPlanLabel')"
        variant="outlined"
        density="compact"
        rows="2"
        rounded="lg"
        class="mb-3"
      />

      <v-textarea
        v-model="uploadForm.work_plan"
        :label="$t('gpms.proposals.workPlanLabel')"
        variant="outlined"
        density="compact"
        rows="2"
        rounded="lg"
        class="mb-3"
      />

      <v-combobox
        v-model="uploadForm.technologies"
        :label="$t('gpms.proposals.technologiesLabel')"
        :placeholder="$t('gpms.proposals.technologiesPlaceholder')"
        chips
        closable-chips
        multiple
        hide-no-data
        variant="outlined"
        density="compact"
        rounded="lg"
      />

      <template #actions>
        <v-btn variant="text" @click="uploadDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn
          color="primary"
          variant="flat"
          rounded="lg"
          class="font-weight-bold px-6"
          :loading="actionLoading"
          :disabled="!uploadForm.proposal_id && !uploadForm.fk_team"
          @click="submitProposalVersionUpload"
        >
          {{ $t('gpms.proposals.uploadAndSubmitBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- INLINE PDF PREVIEW DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="previewDialog"
      :title="previewTitle"
      width="920"
      height="85vh"
    >
      <div v-if="previewLoading" class="d-flex flex-column align-center justify-center py-12 ga-3">
        <v-progress-circular indeterminate color="primary" size="42" />
        <span class="text-body-2 text-medium-emphasis">{{ $t('gpms.proposals.loadingPdf') }}</span>
      </div>
      <iframe
        v-else-if="previewBlobUrl"
        :src="previewBlobUrl"
        :title="previewTitle"
        class="proposal-pdf-iframe"
      />
      <template #actions>
        <v-btn
          v-if="previewVersion"
          color="primary"
          variant="tonal"
          rounded="lg"
          prepend-icon="mdi-download-outline"
          class="font-weight-bold"
          @click="downloadProtectedPdf(previewVersion)"
        >
          {{ $t('gpms.common.download') }}
        </v-btn>
        <v-btn variant="text" @click="previewDialog = false">{{ $t('gpms.common.close') }}</v-btn>
      </template>
    </custom-dialog>

    <!-- REOPEN REJECTED PROPOSAL DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="reopenDialog"
      :title="$t('gpms.proposals.reopenBtn')"
      width="500"
      height="auto"
    >
      <v-textarea
        v-model="reopenReason"
        :label="$t('gpms.proposals.chairNotesLabel')"
        variant="outlined"
        density="compact"
        rows="3"
        rounded="lg"
        hide-details="auto"
      />

      <template #actions>
        <v-btn variant="text" @click="reopenDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="warning" variant="flat" rounded="lg" class="font-weight-bold px-5" :loading="actionLoading" @click="reopenRejectedProposal">
          {{ $t('gpms.proposals.reopenBtn') }}
        </v-btn>
      </template>
    </custom-dialog>
  </div>
</template>

<script>
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import GPMSWorkflowTimeline from "@/components/gpms/GPMSWorkflowTimeline.vue";
import { getStatusMeta } from "@/utils/gpmsStatus";
import { formatStandardDate, notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  components: { GPMSErrorState, GPMSPageHeader, GPMSStatusBadge, GPMSWorkflowTimeline },
  name: "ProposalReviewWorkflowView",
  data() {
    return {
      loading: false,
      actionLoading: false,
      criteriaLoading: false,
      fetchError: null,
      proposals: [],
      teamsList: [],
      criteriaSets: [],
      resolvedCriteriaSet: null,
      resolvedCriteriaLevel: null,
      criteriaItemsCache: {},
      projectMetaCache: {},
      currentUser: null,
      policies: {},
      selectedProposal: null,
      selectedVersionId: null,
      statusFilter: "all",
      decisionRole: "supervisor",
      supervisorDecision: 1,
      selectedCriteriaSetId: null,
      criterionScores: {},
      supervisorScore: null,
      supervisorNotes: "",
      chairDecision: 1,
      chairNotes: "",
      reopenDialog: false,
      reopenReason: "",
      uploadDialog: false,
      uploadForm: {
        proposal_id: null,
        fk_team: null,
        new_title: "",
        pdfFile: null,
        problem_statement: "",
        proposed_solution: "",
        methodology: "",
        work_plan: "",
        technologies: [],
      },
      previewDialog: false,
      previewLoading: false,
      previewBlobUrl: null,
      previewVersion: null,
      pdfActionVersionId: null,
      pdfActionType: null,
    };
  },
  computed: {
    statusOptions() {
      return [
        { title: this.$t("gpms.projects.allStatuses"), value: "all" },
        { title: this.$t("gpms.status.proposal.2"), value: 2 },
        { title: this.$t("gpms.status.proposal.3"), value: 3 },
        { title: this.$t("gpms.status.proposal.4"), value: 4 },
        { title: this.$t("gpms.status.proposal.5"), value: 5 },
        { title: this.$t("gpms.status.proposal.6"), value: 6 },
        { title: this.$t("gpms.status.proposal.7"), value: 7 },
        { title: this.$t("gpms.status.proposal.8"), value: 8 },
      ];
    },
    decisionOptions() {
      return [
        { title: this.$t("gpms.proposals.supApproveOption"), value: 1 },
        { title: this.$t("gpms.proposals.supChangesOption"), value: 3 },
        { title: this.$t("gpms.proposals.supRejectOption"), value: 2 },
      ];
    },
    chairDecisionOptions() {
      return [
        { title: this.$t("gpms.proposals.chairApproveOption"), value: 1 },
        { title: this.$t("gpms.proposals.chairChangesOption"), value: 3 },
        { title: this.$t("gpms.proposals.chairRejectOption"), value: 2 },
      ];
    },
    userRoleCodes() {
      if (!this.currentUser) return [];
      if (Array.isArray(this.currentUser.role_codes) && this.currentUser.role_codes.length) {
        return this.currentUser.role_codes.map((c) => String(c).toUpperCase());
      }
      if (Array.isArray(this.currentUser.roles)) {
        return this.currentUser.roles
          .map((r) => (typeof r === "string" ? r : r?.code))
          .filter(Boolean)
          .map((c) => String(c).toUpperCase());
      }
      return [];
    },
    isAdminOrCoordinator() {
      const authStore = shared.useAuthStore?.();
      if (authStore?.isSuperUser || this.currentUser?.is_central) return true;
      return this.userRoleCodes.some((c) => ["R01", "R02", "R04"].includes(c));
    },
    isSupervisorRole() {
      return this.userRoleCodes.includes("R06");
    },
    isChairRole() {
      return (
        this.userRoleCodes.includes("R05") ||
        Boolean(this.currentUser?.employee_profile?.is_department_head)
      );
    },
    isStudentUser() {
      return (
        Number(this.$state?.fk_user_type) === 2 ||
        this.userRoleCodes.includes("R07") ||
        Boolean(this.currentUser?.student_profile)
      );
    },
    isStudentOnly() {
      return this.isStudentUser && !this.isAdminOrCoordinator;
    },
    canSubmitProposal() {
      const authStore = shared.useAuthStore?.();
      if (!authStore || !authStore.checkPermission("add", "gpms-proposals")) return false;
      return authStore.isSuperUser || this.isStudentUser;
    },
    canReviewProposals() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("edit", "gpms-proposals") : false;
    },
    showSupervisorTab() {
      if (!this.canReviewProposals) return false;
      if (this.isAdminOrCoordinator) return true;
      if (this.isSupervisorRole) return true;
      if (!this.isChairRole && !this.isStudentUser && this.userRoleCodes.length === 0) return true;
      return false;
    },
    showChairTab() {
      if (!this.canReviewProposals) return false;
      if (this.isAdminOrCoordinator) return true;
      if (this.isChairRole) return true;
      if (!this.isSupervisorRole && !this.isStudentUser && this.userRoleCodes.length === 0) return true;
      return false;
    },
    canReopenProposal() {
      return this.canReviewProposals && (this.isAdminOrCoordinator || this.isChairRole);
    },
    showDecisionConsole() {
      return (
        Boolean(this.selectedProposal) &&
        (this.showSupervisorTab || this.showChairTab) &&
        ![6, 7, 8].includes(Number(this.selectedProposal.status))
      );
    },
    isLatestVersionSelected() {
      if (!this.selectedProposal || !this.currentVersion) return false;
      return Number(this.currentVersion.version_number) === Number(this.selectedProposal.current_version);
    },
    canSubmitSupervisorReview() {
      return (
        this.showSupervisorTab &&
        Boolean(this.selectedProposal) &&
        Number(this.selectedProposal.status) === 3 &&
        this.isLatestVersionSelected
      );
    },
    canSubmitChairDecision() {
      return (
        this.showChairTab &&
        Boolean(this.selectedProposal) &&
        Number(this.selectedProposal.status) === 5 &&
        this.isLatestVersionSelected
      );
    },
    publishedCriteriaSets() {
      return this.criteriaSets.filter((c) => c.is_published);
    },
    availableCriteriaSets() {
      const list = [...this.publishedCriteriaSets];
      if (this.resolvedCriteriaSet && !list.some((c) => Number(c.id) === Number(this.resolvedCriteriaSet.id))) {
        list.unshift(this.resolvedCriteriaSet);
      }
      return list;
    },
    selectedCriteriaSet() {
      if (!this.selectedCriteriaSetId) return null;
      return (
        this.availableCriteriaSets.find((c) => Number(c.id) === Number(this.selectedCriteriaSetId)) ||
        (this.resolvedCriteriaSet && Number(this.resolvedCriteriaSet.id) === Number(this.selectedCriteriaSetId)
          ? this.resolvedCriteriaSet
          : null)
      );
    },
    activeCriteria() {
      if (!this.selectedCriteriaSetId) return [];
      const cached = this.criteriaItemsCache[this.selectedCriteriaSetId];
      const list = Array.isArray(cached)
        ? cached
        : Array.isArray(this.selectedCriteriaSet?.criteria)
          ? this.selectedCriteriaSet.criteria
          : [];
      return list.filter((c) => !c.is_deleted);
    },
    hasRubricCriteria() {
      return this.activeCriteria.length > 0;
    },
    isUsingAutoResolvedRubric() {
      return (
        Boolean(this.resolvedCriteriaSet) &&
        Number(this.selectedCriteriaSetId) === Number(this.resolvedCriteriaSet.id)
      );
    },
    scoredCriteriaCount() {
      return this.activeCriteria.filter((c) => {
        const val = this.criterionScores[c.id];
        return val !== null && val !== undefined && val !== "" && !Number.isNaN(Number(val));
      }).length;
    },
    liveWeightedScore() {
      if (!this.activeCriteria.length || this.scoredCriteriaCount === 0) return null;
      let total = 0;
      for (const crit of this.activeCriteria) {
        const raw = this.criterionScores[crit.id];
        if (raw === null || raw === undefined || raw === "" || Number.isNaN(Number(raw))) continue;
        const scoreNum = Math.min(100, Math.max(0, Number(raw)));
        const weightNum = Number(crit.weight || 0);
        total += (scoreNum * weightNum) / 100;
      }
      return Math.round(total * 100) / 100;
    },
    studentOwnTeams() {
      const myStudentId = this.currentUser?.student_profile?.student_id;
      return this.teamsList.filter((t) => {
        if (t.is_current_user_representative || t.is_current_user_member) return true;
        if (myStudentId && Array.isArray(t.members)) {
          return t.members.some((m) => Number(m.fk_student_id) === Number(myStudentId));
        }
        return false;
      });
    },
    selectableTeams() {
      if (this.isStudentOnly) {
        return this.studentOwnTeams;
      }
      return this.teamsList;
    },
    maxPdfSizeMb() {
      const val = Number(this.policies?.proposal_max_file_size_mb);
      return Number.isFinite(val) && val > 0 ? val : 10;
    },
    filteredProposals() {
      if (this.statusFilter === "all") return this.proposals;
      return this.proposals.filter((p) => Number(p.status) === parseInt(this.statusFilter, 10));
    },
    proposalVersions() {
      return this.selectedProposal?.versions || [];
    },
    proposalChairDecisions() {
      const topLevel = this.selectedProposal?.chair_decisions || [];
      if (topLevel.length) return topLevel;
      return this.currentVersion?.chair_decisions || [];
    },
    currentVersion() {
      if (!this.proposalVersions.length) return null;
      return (
        this.proposalVersions.find((v) => v.id === this.selectedVersionId) ||
        this.proposalVersions[this.proposalVersions.length - 1]
      );
    },
    previewTitle() {
      if (!this.previewVersion) return this.$t("gpms.proposals.title");
      return this.$t("gpms.proposals.previewDialogTitle", {
        version: this.previewVersion.version_number,
      });
    },
  },
  watch: {
    previewDialog(isOpen) {
      if (!isOpen) {
        this.revokePreviewUrl();
      }
    },
    filteredProposals(list) {
      if (!list.length) {
        this.selectedProposal = null;
        this.selectedVersionId = null;
        return;
      }
      if (!this.selectedProposal || !list.some((p) => p.id === this.selectedProposal.id)) {
        this.selectProposal(list[0]);
      }
    },
  },
  mounted() {
    this.fetchProposals();
  },
  beforeUnmount() {
    this.revokePreviewUrl();
  },
  methods: {
    pickLocalized,
    formatDate(val) {
      return formatStandardDate(val);
    },
    formatWeight(val) {
      const num = Number(val);
      return Number.isFinite(num) ? (Number.isInteger(num) ? num : num.toFixed(1)) : val;
    },
    formatTeamOptionTitle(team) {
      if (!team) return "";
      const proj = team.project_title ? ` — ${team.project_title}` : "";
      return `${this.$t("gpms.teams.teamBadge", { id: team.id })}${proj}`;
    },
    extractList(res) {
      const d = res?.data?.data || res?.data?.results || res?.data || [];
      return Array.isArray(d) ? d : [];
    },
    syncDecisionRoleForProposal(proposal) {
      if (this.showSupervisorTab && !this.showChairTab) {
        this.decisionRole = "supervisor";
        return;
      }
      if (this.showChairTab && !this.showSupervisorTab) {
        this.decisionRole = "chair";
        return;
      }
      if (this.showSupervisorTab && this.showChairTab) {
        if (proposal && Number(proposal.status) === 5) {
          this.decisionRole = "chair";
        } else {
          this.decisionRole = "supervisor";
        }
      }
    },
    resetReviewInputs() {
      this.supervisorScore = null;
      this.supervisorNotes = "";
      this.chairNotes = "";
      this.criterionScores = {};
    },
    initCriterionScoresForSet(criteriaList) {
      const next = {};
      for (const c of criteriaList || []) {
        if (!c.is_deleted) next[c.id] = null;
      }
      this.criterionScores = next;
    },
    setCriterionScore(criterionId, rawVal) {
      if (rawVal === "" || rawVal === null || rawVal === undefined) {
        this.criterionScores = { ...this.criterionScores, [criterionId]: null };
        return;
      }
      const num = Number(rawVal);
      if (Number.isNaN(num)) return;
      const clamped = Math.min(100, Math.max(0, num));
      this.criterionScores = { ...this.criterionScores, [criterionId]: clamped };
    },
    async fetchProposals() {
      this.loading = true;
      this.fetchError = null;
      try {
        const [propRes, critRes, teamRes, lookRes] = await Promise.all([
          shared.api.get("gpms/proposal/"),
          shared.api.get("gpms/criteria-set/").catch(() => null),
          shared.api.get("gpms/team/").catch(() => null),
          shared.api.get("gpms/ums-lookups/").catch(() => null),
        ]);
        this.proposals = this.extractList(propRes);
        this.criteriaSets = this.extractList(critRes);
        this.teamsList = this.extractList(teamRes);

        const lookupData = lookRes?.data?.data || lookRes?.data || {};
        this.currentUser = lookupData.current_user || null;
        this.policies = lookupData.policies || {};

        if (this.selectedProposal) {
          const refreshed = this.proposals.find((p) => p.id === this.selectedProposal.id);
          if (refreshed) {
            await this.selectProposal(refreshed);
          } else if (this.filteredProposals.length > 0) {
            await this.selectProposal(this.filteredProposals[0]);
          } else {
            this.selectedProposal = null;
            this.selectedVersionId = null;
          }
        } else if (this.filteredProposals.length > 0) {
          await this.selectProposal(this.filteredProposals[0]);
        }
      } catch (err) {
        console.error("Error fetching proposals", err);
        this.fetchError = err?.response?.data?.message || this.$t("gpms.proposals.fetchError");
      } finally {
        this.loading = false;
      }
    },
    async selectProposal(proposal) {
      this.selectedProposal = proposal;
      const vers = proposal?.versions || [];
      this.selectedVersionId = vers.length > 0 ? vers[vers.length - 1].id : null;
      this.resetReviewInputs();
      this.syncDecisionRoleForProposal(proposal);
      if (proposal && this.showSupervisorTab) {
        await this.resolveCriteriaForProposal(proposal);
      }
    },
    async resolveCriteriaForProposal(proposal) {
      this.criteriaLoading = true;
      this.resolvedCriteriaSet = null;
      this.resolvedCriteriaLevel = null;
      try {
        const team = this.teamsList.find((t) => Number(t.id) === Number(proposal.fk_team));
        const params = {};
        const branchId = proposal.fk_branch || team?.fk_branch;
        if (branchId) params.branch_id = branchId;

        let outputTypeId = proposal.fk_output_type || team?.fk_output_type || null;
        let trackId = proposal.fk_track || team?.fk_track || null;

        if ((!outputTypeId || !trackId) && team?.fk_project) {
          let projMeta = this.projectMetaCache[team.fk_project];
          if (!projMeta) {
            const pRes = await shared.api.get(`gpms/suggested-project/${team.fk_project}/`).catch(() => null);
            const pData = pRes?.data?.data || pRes?.data || null;
            if (pData) {
              projMeta = {
                fk_output_type: pData.fk_output_type || null,
                fk_track: pData.fk_track || null,
              };
              this.projectMetaCache = { ...this.projectMetaCache, [team.fk_project]: projMeta };
            }
          }
          if (projMeta) {
            outputTypeId = outputTypeId || projMeta.fk_output_type;
            trackId = trackId || projMeta.fk_track;
          }
        }

        if (outputTypeId) params.output_type_id = outputTypeId;
        if (trackId) params.track_id = trackId;

        const res = await shared.api.get("gpms/criteria-set/resolve/", { params }).catch(() => null);
        const payload = res?.data?.data || res?.data || null;

        if (payload?.found && payload.criteria_set) {
          this.resolvedCriteriaSet = payload.criteria_set;
          this.resolvedCriteriaLevel = payload.resolution_level || null;
          this.selectedCriteriaSetId = payload.criteria_set.id;
          if (Array.isArray(payload.criteria_set.criteria)) {
            this.criteriaItemsCache = {
              ...this.criteriaItemsCache,
              [payload.criteria_set.id]: payload.criteria_set.criteria,
            };
          }
          await this.ensureCriteriaLoaded(payload.criteria_set.id);
        } else if (this.publishedCriteriaSets.length > 0) {
          this.selectedCriteriaSetId = this.publishedCriteriaSets[0].id;
          await this.ensureCriteriaLoaded(this.selectedCriteriaSetId);
        } else {
          this.selectedCriteriaSetId = null;
          this.criterionScores = {};
        }
      } finally {
        this.criteriaLoading = false;
      }
    },
    async onCriteriaSetChanged(setId) {
      if (!setId) {
        this.criterionScores = {};
        return;
      }
      await this.ensureCriteriaLoaded(setId);
    },
    async ensureCriteriaLoaded(setId) {
      if (!setId) {
        this.criterionScores = {};
        return;
      }
      const existing =
        this.criteriaItemsCache[setId] ||
        this.availableCriteriaSets.find((c) => Number(c.id) === Number(setId))?.criteria;

      if (Array.isArray(existing) && existing.length > 0) {
        this.initCriterionScoresForSet(existing);
        return;
      }

      this.criteriaLoading = true;
      try {
        const res = await shared.api.get(`gpms/criteria-set/${setId}/criteria/`).catch(() => null);
        const items = this.extractList(res);
        this.criteriaItemsCache = { ...this.criteriaItemsCache, [setId]: items };
        this.initCriterionScoresForSet(items);
      } finally {
        this.criteriaLoading = false;
      }
    },
    openUploadVersionDialog() {
      const ownRepTeam = this.studentOwnTeams.find((t) => t.is_current_user_representative);
      const preferredTeam = this.isStudentOnly
        ? ownRepTeam || this.studentOwnTeams[0] || null
        : this.teamsList.find((t) => Number(t.id) === Number(this.selectedProposal?.fk_team)) || this.teamsList[0] || null;

      const defaultProposalId = this.selectedProposal?.id || null;
      const defaultTechs = Array.isArray(this.currentVersion?.technologies)
        ? [...this.currentVersion.technologies]
        : [];

      this.uploadForm = {
        proposal_id: defaultProposalId,
        fk_team: preferredTeam?.id || null,
        new_title: this.selectedProposal?.title || preferredTeam?.project_title || "",
        pdfFile: null,
        problem_statement: this.currentVersion?.problem_statement || "",
        proposed_solution: this.currentVersion?.proposed_solution || "",
        methodology: this.currentVersion?.methodology || "",
        work_plan: this.currentVersion?.work_plan || "",
        technologies: defaultTechs,
      };
      this.uploadDialog = true;
    },
    async submitProposalVersionUpload() {
      const fileObj = Array.isArray(this.uploadForm.pdfFile)
        ? this.uploadForm.pdfFile[0]
        : this.uploadForm.pdfFile;

      if (!fileObj) {
        this.showToast(this.$t("gpms.proposals.pdfRequiredWarning"), "warning");
        return;
      }
      if (!String(fileObj.name || "").toLowerCase().endsWith(".pdf")) {
        this.showToast(this.$t("gpms.proposals.pdfRequiredWarning"), "warning");
        return;
      }
      if (!fileObj.size || fileObj.size <= 0) {
        this.showToast(this.$t("gpms.proposals.pdfEmptyWarning"), "warning");
        return;
      }
      const maxBytes = this.maxPdfSizeMb * 1024 * 1024;
      if (fileObj.size > maxBytes) {
        const sizeMb = (fileObj.size / (1024 * 1024)).toFixed(2);
        this.showToast(
          this.$t("gpms.proposals.pdfSizeExceeded", { size: sizeMb, max: this.maxPdfSizeMb }),
          "warning"
        );
        return;
      }

      const cleanTechs = (Array.isArray(this.uploadForm.technologies) ? this.uploadForm.technologies : [])
        .map((t) => String(t || "").trim())
        .filter(Boolean);

      this.actionLoading = true;
      try {
        const targetProposalId = this.uploadForm.proposal_id;
        const fd = new FormData();
        fd.append("file", fileObj);
        fd.append("problem_statement", this.uploadForm.problem_statement || this.$t("gpms.proposals.attachedInPdf"));
        fd.append("proposed_solution", this.uploadForm.proposed_solution || this.$t("gpms.proposals.attachedInPdf"));
        fd.append("methodology", this.uploadForm.methodology || this.$t("gpms.proposals.attachedInPdf"));
        fd.append("work_plan", this.uploadForm.work_plan || "");
        fd.append("technologies", JSON.stringify(cleanTechs));

        if (!targetProposalId) {
          if (!this.uploadForm.fk_team) {
            this.showToast(this.$t("gpms.proposals.teamLabel"), "warning");
            return;
          }
          fd.append("fk_team", this.uploadForm.fk_team);
          fd.append("title", this.uploadForm.new_title || this.$t("gpms.proposals.defaultProposalTitle"));
          await shared.api.post("gpms/proposal/create-with-version/", fd, {
            headers: { "Content-Type": "multipart/form-data" },
          });
        } else {
          await shared.api.post(`gpms/proposal/${targetProposalId}/submit-version/`, fd, {
            headers: { "Content-Type": "multipart/form-data" },
          });
        }

        this.showToast(this.$t("gpms.proposals.uploadSuccess"), "success");
        this.uploadDialog = false;
        await this.fetchProposals();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.proposals.uploadError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    revokePreviewUrl() {
      if (this.previewBlobUrl) {
        window.URL.revokeObjectURL(this.previewBlobUrl);
        this.previewBlobUrl = null;
      }
    },
    async previewProtectedPdf(version) {
      if (!version) return;
      this.revokePreviewUrl();
      this.previewVersion = version;
      this.previewDialog = true;
      this.previewLoading = true;
      this.pdfActionVersionId = version.id;
      this.pdfActionType = "preview";
      try {
        const res = await shared.api.get(`gpms/proposal-version/${version.id}/download-file/`, {
          responseType: "blob",
        });
        const blob = new Blob([res.data], { type: "application/pdf" });
        this.previewBlobUrl = window.URL.createObjectURL(blob);
      } catch (err) {
        this.previewDialog = false;
        this.showToast(this.$t("gpms.proposals.downloadError"), "error");
      } finally {
        this.previewLoading = false;
        this.pdfActionVersionId = null;
        this.pdfActionType = null;
      }
    },
    async downloadProtectedPdf(version) {
      if (!version) return;
      let url = null;
      this.pdfActionVersionId = version.id;
      this.pdfActionType = "download";
      try {
        const res = await shared.api.get(`gpms/proposal-version/${version.id}/download-file/`, {
          responseType: "blob",
        });
        const blob = new Blob([res.data], { type: "application/pdf" });
        url = window.URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.setAttribute("download", `proposal_v${version.version_number}.pdf`);
        document.body.appendChild(link);
        link.click();
        link.remove();
      } catch (err) {
        this.showToast(this.$t("gpms.proposals.downloadError"), "error");
      } finally {
        this.pdfActionVersionId = null;
        this.pdfActionType = null;
        if (url) {
          setTimeout(() => window.URL.revokeObjectURL(url), 1000);
        }
      }
    },
    async submitSupervisorReview() {
      if (!this.selectedProposal || !this.currentVersion || !this.canSubmitSupervisorReview) return;

      const trimmedNotes = String(this.supervisorNotes || "").trim();
      if ([2, 3].includes(Number(this.supervisorDecision)) && !trimmedNotes) {
        this.showToast(this.$t("gpms.proposals.notesRequiredWarning"), "warning");
        return;
      }

      let finalScore = null;
      let cleanCriterionScores = null;

      if (this.hasRubricCriteria) {
        const allScored = this.scoredCriteriaCount === this.activeCriteria.length;
        if (Number(this.supervisorDecision) === 1 && !allScored) {
          this.showToast(this.$t("gpms.proposals.rubricIncompleteWarning"), "warning");
          return;
        }
        if (this.scoredCriteriaCount > 0 && !allScored) {
          this.showToast(this.$t("gpms.proposals.rubricIncompleteWarning"), "warning");
          return;
        }
        if (allScored) {
          cleanCriterionScores = {};
          for (const crit of this.activeCriteria) {
            cleanCriterionScores[String(crit.id)] = Number(this.criterionScores[crit.id]);
          }
          finalScore = this.liveWeightedScore;
        }
      } else {
        const rawScore = this.supervisorScore;
        if (rawScore !== null && rawScore !== "" && rawScore !== undefined) {
          const parsed = Number(rawScore);
          if (Number.isNaN(parsed) || parsed < 0 || parsed > 100) {
            this.showToast(this.$t("gpms.proposals.scoreRequiredWarning"), "warning");
            return;
          }
          finalScore = parsed;
        } else if (Number(this.supervisorDecision) === 1) {
          this.showToast(this.$t("gpms.proposals.scoreRequiredWarning"), "warning");
          return;
        }
      }

      const payload = {
        version_id: this.currentVersion.id,
        decision: this.supervisorDecision,
        score: finalScore,
        criteria_set_id: this.selectedCriteriaSetId || null,
        review_notes: trimmedNotes,
      };
      if (cleanCriterionScores) {
        payload.criterion_scores = cleanCriterionScores;
      }

      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/proposal/${this.selectedProposal.id}/supervisor-review/`, payload);
        this.showToast(this.$t("gpms.proposals.supervisorSaved"), "success");
        await this.fetchProposals();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.proposals.supervisorSaveError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    async submitChairDecision() {
      if (!this.selectedProposal || !this.currentVersion || !this.canSubmitChairDecision) return;
      const trimmedReason = String(this.chairNotes || "").trim();
      if ([2, 3].includes(Number(this.chairDecision)) && !trimmedReason) {
        this.showToast(this.$t("gpms.proposals.chairReasonRequiredWarning"), "warning");
        return;
      }
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/proposal/${this.selectedProposal.id}/chair-decision/`, {
          version_id: this.currentVersion.id,
          decision: this.chairDecision,
          reason: trimmedReason,
        });
        this.showToast(this.$t("gpms.proposals.chairSaved"), "success");
        await this.fetchProposals();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.proposals.chairSaveError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    openReopenDialog() {
      this.reopenReason = "";
      this.reopenDialog = true;
    },
    async reopenRejectedProposal() {
      if (!this.selectedProposal) return;
      if (!String(this.reopenReason || "").trim()) {
        this.showToast(this.$t("gpms.proposals.chairNotesLabel"), "warning");
        return;
      }
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/proposal/${this.selectedProposal.id}/reopen/`, {
          reason: this.reopenReason.trim(),
        });
        this.showToast(this.$t("gpms.proposals.reopenedSuccess"), "success");
        this.reopenDialog = false;
        await this.fetchProposals();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.proposals.reopenError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    getStatusLabel(status) {
      return getStatusMeta("proposal", Number(status), this.$t).label;
    },
    getStatusColor(status) {
      return getStatusMeta("proposal", Number(status)).color;
    },
    showToast(text, color = "success") {
      notifyToast(text, color);
    },
  },
};
</script>

<style scoped>
.proposal-master-list {
  max-height: 580px;
  overflow-y: auto;
}

.proposal-master-item {
  width: 100%;
  padding-block: 12px;
  padding-inline: 14px;
  border-radius: var(--radius-lg, 8px);
  border: 1px solid var(--color-border, rgba(var(--v-border-color), 0.12));
  background: rgb(var(--v-theme-surface));
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 8px;
  transition: border-color 0.15s ease, background-color 0.15s ease;
}

.proposal-master-item:hover {
  border-color: rgba(var(--v-theme-primary), 0.35);
  background: rgba(var(--v-theme-primary), 0.03);
}

.proposal-master-item.is-selected {
  border-color: rgb(var(--v-theme-primary));
  background: rgba(var(--v-theme-primary), 0.06);
}

.proposal-master-item__title {
  font-weight: 700;
  color: rgb(var(--v-theme-on-surface));
  line-height: 1.45;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.proposal-master-item__meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}

.proposal-version-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding-block: 6px;
  padding-inline: 10px;
  border-radius: var(--radius-md, 6px);
  border: 1px solid var(--color-border, rgba(var(--v-border-color), 0.1));
  background: rgb(var(--v-theme-surface));
}

.proposal-version-row--active {
  border-color: rgba(var(--v-theme-primary), 0.45);
  background: rgba(var(--v-theme-primary), 0.04);
}

.proposal-rubric-box {
  border-radius: var(--radius-lg, 8px);
  border: 1px solid var(--color-border, rgba(var(--v-border-color), 0.14));
  background: rgb(var(--v-theme-surface));
}

.proposal-criterion-row {
  border-radius: var(--radius-md, 6px);
  border: 1px solid var(--color-border, rgba(var(--v-border-color), 0.1));
  background: rgba(var(--v-theme-surface-variant), 0.18);
}

.proposal-criterion-slider {
  min-width: 160px;
}

.proposal-criterion-input {
  max-width: 112px;
  min-width: 96px;
}

.proposal-pdf-iframe {
  width: 100%;
  height: 68vh;
  min-height: 420px;
  border: 1px solid var(--color-border, rgba(var(--v-border-color), 0.14));
  border-radius: var(--radius-md, 6px);
  background: rgb(var(--v-theme-surface));
}
</style>
