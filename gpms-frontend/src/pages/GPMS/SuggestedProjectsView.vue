<template>
  <div class="suggested-projects-view gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.projects.title')"
      :description="$t('gpms.projects.description')"
      icon="mdi-folder-star-outline"
      show-refresh
      :loading="loading"
      @refresh="fetchAllData"
    >
      <template #actions>
        <v-btn-toggle v-model="viewMode" mandatory density="compact" color="primary" variant="outlined" rounded="lg">
          <v-btn value="cards" size="small" prepend-icon="mdi-view-grid-outline">{{ $t('gpms.projects.cardsView') }}</v-btn>
          <v-btn value="table" size="small" prepend-icon="mdi-table">{{ $t('gpms.projects.tableView') }}</v-btn>
        </v-btn-toggle>

        <v-btn
          v-if="canEditProjects"
          color="primary"
          variant="flat"
          prepend-icon="mdi-plus"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          @click="openCreateDialog"
        >
          {{ $t('gpms.projects.addDraftBtn') }}
        </v-btn>
      </template>

      <!-- Filter Controls Bar -->
      <v-row dense align="center">
        <v-col cols="12" md="4">
          <v-text-field
            v-model="searchQuery"
            prepend-inner-icon="mdi-magnify"
            :label="$t('gpms.projects.searchPlaceholder')"
            variant="outlined"
            density="compact"
            hide-details
            clearable
            rounded="lg"
          ></v-text-field>
        </v-col>

        <v-col cols="12" sm="6" md="4">
          <v-select
            v-model="selectedStatus"
            :items="statusOptions"
            item-title="title"
            item-value="value"
            :label="$t('gpms.projects.publicationStatusFilter')"
            variant="outlined"
            density="compact"
            hide-details
            rounded="lg"
          ></v-select>
        </v-col>

        <v-col cols="12" sm="6" md="4">
          <v-select
            v-model="selectedDifficulty"
            :items="difficultyFilterOptions"
            item-title="title"
            item-value="value"
            :label="$t('gpms.projects.difficultyFilter')"
            variant="outlined"
            density="compact"
            hide-details
            rounded="lg"
          ></v-select>
        </v-col>
      </v-row>
    </GPMSPageHeader>

    <!-- Error State (fetch failed — never shown as empty list) -->
    <GPMSErrorState
      v-if="loadError"
      :message="loadError"
      :loading="loading"
      class="mb-4"
      @retry="fetchAllData"
    />

    <!-- Loading State -->
    <v-row v-else-if="loading && projects.length === 0">
      <v-col cols="12" sm="6" lg="4" v-for="i in 6" :key="i">
        <v-skeleton-loader type="article, actions" class="rounded-lg border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <!-- Empty State -->
    <v-card v-else-if="filteredProjects.length === 0" class="gpms-card pa-10 text-center" elevation="0">
      <v-avatar color="surface-variant" size="72" class="mb-3">
        <v-icon size="36" color="primary">mdi-folder-open-outline</v-icon>
      </v-avatar>
      <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.projects.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-5">{{ $t('gpms.projects.emptySubtitle') }}</p>
      <v-btn v-if="canEditProjects" color="primary" variant="flat" prepend-icon="mdi-plus" rounded="lg" @click="openCreateDialog">
        {{ $t('gpms.projects.addDraftBtn') }}
      </v-btn>
    </v-card>

    <!-- CARDS VIEW MODE (VQA-005 & VQA-013: Unclipped badges, Arabic tracks, clean metadata) -->
    <v-row v-else-if="viewMode === 'cards'">
      <v-col cols="12" sm="6" lg="4" v-for="p in filteredProjects" :key="p.id">
        <v-card class="project-card gpms-card h-100 d-flex flex-column overflow-hidden" elevation="0">
          <!-- Card Header: Luminous tinted band + Sky ID chip + Semantic Status -->
          <div class="pa-4 py-3 gpms-card-top gpms-card-header">
            <v-chip size="x-small" variant="flat" label class="gpms-id-chip gpms-ltr-token" dir="ltr">
              {{ p.number || ('PRJ-' + p.id) }}
            </v-chip>
            <GPMSStatusBadge domain="publication" :value="p.publication_status" :label="p.status_label" />
          </div>

          <!-- Title & Body -->
          <v-card-text class="pt-3 pb-3 flex-grow-1 d-flex flex-column">
            <h3 class="text-subtitle-1 font-weight-bold mb-1 project-title text-on-surface" :title="p.title">
              {{ p.title }}
            </h3>

            <div class="text-caption text-primary font-weight-bold mb-2">
              {{ pickLocalized(p, 'track_name', $i18n.locale) }} — {{ pickLocalized(p, 'output_type_name', $i18n.locale) }}
            </div>

            <p class="text-body-2 text-medium-emphasis mb-3 text-clamp-3 flex-grow-1">
              {{ p.description || p.problem || $t('gpms.projects.noShortDesc') }}
            </p>

            <!-- Tech Stack (compact, max 3) -->
            <div class="d-flex flex-wrap ga-1 mb-3" v-if="p.suggested_tech && p.suggested_tech.length">
              <v-chip
                v-for="(tech, idx) in p.suggested_tech.slice(0, 3)"
                :key="idx"
                size="x-small"
                color="info"
                variant="tonal"
                label
                class="font-weight-medium"
              >
                {{ tech }}
              </v-chip>
              <v-chip
                v-if="p.suggested_tech.length > 3"
                size="x-small"
                color="info"
                variant="tonal"
                label
                class="gpms-ltr-token"
                dir="ltr"
              >
                +{{ p.suggested_tech.length - 3 }}
              </v-chip>
            </div>

            <!-- Clean Metadata Footer -->
            <div class="pt-2 border-t">
              <div class="gpms-meta-row">
                <span class="gpms-meta-row__label">
                  <v-icon size="14" color="primary">mdi-account-group-outline</v-icon>
                  {{ $t('gpms.projects.teamCapacity') }}
                </span>
                <span class="gpms-meta-row__value text-primary">
                  {{ p.min_team_size || 2 }} – {{ p.max_team_size || 5 }} {{ $t('gpms.common.studentsUnit') }}
                </span>
              </div>
              <div class="gpms-meta-row">
                <span class="gpms-meta-row__label">
                  <v-icon size="14" color="info">mdi-signal-cellular-2</v-icon>
                  {{ $t('gpms.projects.colDifficulty') }}
                </span>
                <span class="gpms-meta-row__value">
                  {{ getDifficultyLabel(p.fk_difficulty, p) }}
                </span>
              </div>
            </div>
          </v-card-text>

          <v-divider />

          <!-- Card Actions Footer -->
          <div class="pa-3 d-flex align-center justify-space-between flex-wrap ga-2">
            <v-btn
              variant="tonal"
              color="primary"
              size="small"
              prepend-icon="mdi-eye-outline"
              class="font-weight-bold rounded-lg"
              @click="openDetails(p)"
            >
              {{ $t('gpms.common.details') }}
            </v-btn>

            <div class="d-flex align-center flex-wrap ga-1">
              <v-chip
                v-if="p.is_published && isStudentUser && !isCentralUser && studentHasActiveTeam"
                size="small"
                color="secondary"
                variant="tonal"
                label
                prepend-icon="mdi-account-check-outline"
                class="font-weight-bold"
                :title="$t('gpms.portal.alreadyInTeamTooltip')"
              >
                {{ $t('gpms.portal.alreadyInTeamChip') }}
              </v-chip>
              <v-btn
                v-else-if="p.is_published && (isStudentUser || isCentralUser)"
                color="primary"
                variant="flat"
                size="small"
                prepend-icon="mdi-account-multiple-plus"
                class="font-weight-bold rounded-lg"
                :loading="actionLoadingId === p.id"
                @click="createTeamOnProject(p)"
              >
                {{ $t('gpms.portal.formTeamBtn') }}
              </v-btn>

              <v-btn
                v-if="canEditProjects && (p.publication_status === 1 || p.publication_status === 7)"
                color="warning"
                variant="tonal"
                size="small"
                prepend-icon="mdi-send-check"
                class="font-weight-bold rounded-lg"
                @click="submitForCentralReview(p)"
              >
                {{ $t('gpms.projects.submitForReview') }}
              </v-btn>

              <v-btn
                v-if="isCentralUser && !p.is_published"
                color="success"
                variant="tonal"
                size="small"
                icon="mdi-check-decagram"
                :aria-label="$t('gpms.projects.centralApproveTitle')"
                :title="$t('gpms.projects.centralApproveTitle')"
                @click="openReviewDialog(p)"
              />

              <v-btn
                v-if="isCentralUser && p.is_published"
                color="warning"
                variant="text"
                size="small"
                icon="mdi-eye-off"
                :aria-label="$t('gpms.projects.unpublishTitle')"
                :title="$t('gpms.projects.unpublishTitle')"
                @click="promptUnpublish(p)"
              />

              <v-btn
                v-if="canEditProjects"
                icon="mdi-pencil-outline"
                :aria-label="$t('gpms.common.edit')"
                size="small"
                variant="text"
                color="primary"
                @click="openEditDialog(p)"
              />
            </div>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- TABLE VIEW MODE -->
    <v-card v-else class="gpms-card overflow-hidden" elevation="0">
      <div class="projects-table-wrap">
        <v-table density="comfortable" hover>
          <thead>
            <tr class="bg-surface-variant">
              <th class="font-weight-bold text-start">{{ $t('gpms.projects.colCode') }}</th>
              <th class="font-weight-bold text-start">{{ $t('gpms.projects.colTitle') }}</th>
              <th class="font-weight-bold text-start">{{ $t('gpms.projects.colTrackOutput') }}</th>
              <th class="font-weight-bold text-start">{{ $t('gpms.projects.colDifficulty') }}</th>
              <th class="font-weight-bold text-start">{{ $t('gpms.projects.colCapacity') }}</th>
              <th class="font-weight-bold text-start">{{ $t('gpms.projects.colStatus') }}</th>
              <th class="font-weight-bold text-center">{{ $t('gpms.common.actions') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in filteredProjects" :key="p.id">
              <td class="font-weight-bold font-mono text-no-wrap">
                <span class="gpms-ltr-token" dir="ltr">{{ p.number || ('PRJ-' + p.id) }}</span>
              </td>
              <td class="font-weight-bold" style="max-width: 260px;">
                <div class="text-truncate" :title="p.title">{{ p.title }}</div>
              </td>
              <td class="text-caption text-no-wrap">
                {{ pickLocalized(p, 'track_name', $i18n.locale) }}
              </td>
              <td class="text-no-wrap">
                <span class="text-caption font-weight-medium">{{ getDifficultyLabel(p.fk_difficulty, p) }}</span>
              </td>
              <td class="text-no-wrap">{{ p.min_team_size || 2 }} – {{ p.max_team_size || 5 }} {{ $t('gpms.common.studentsUnit') }}</td>
              <td class="text-no-wrap">
                <GPMSStatusBadge domain="publication" :value="p.publication_status" :label="p.status_label" size="x-small" />
              </td>
              <td class="text-center text-no-wrap">
                <div class="d-inline-flex align-center ga-1 flex-nowrap">
                  <v-btn
                    icon="mdi-eye-outline"
                    :aria-label="$t('gpms.common.viewDetails')"
                    :title="$t('gpms.common.viewDetails')"
                    size="small"
                    variant="text"
                    color="primary"
                    @click="openDetails(p)"
                  />
                  <v-btn
                    v-if="p.is_published && (isStudentUser || isCentralUser)"
                    icon="mdi-account-multiple-plus"
                    :aria-label="isStudentUser && !isCentralUser && studentHasActiveTeam ? $t('gpms.portal.alreadyInTeamTooltip') : $t('gpms.portal.formTeamBtn')"
                    :title="isStudentUser && !isCentralUser && studentHasActiveTeam ? $t('gpms.portal.alreadyInTeamTooltip') : $t('gpms.portal.formTeamBtn')"
                    size="small"
                    variant="tonal"
                    color="primary"
                    :disabled="isStudentUser && !isCentralUser && studentHasActiveTeam"
                    :loading="actionLoadingId === p.id"
                    @click="createTeamOnProject(p)"
                  />
                  <v-btn
                    v-if="canEditProjects && (p.publication_status === 1 || p.publication_status === 7)"
                    icon="mdi-send-check"
                    :aria-label="$t('gpms.projects.submitForReview')"
                    :title="$t('gpms.projects.submitForReview')"
                    size="small"
                    variant="tonal"
                    color="warning"
                    @click="submitForCentralReview(p)"
                  />
                  <v-btn
                    v-if="isCentralUser && !p.is_published"
                    icon="mdi-check-decagram"
                    :aria-label="$t('gpms.projects.centralApproveTitle')"
                    :title="$t('gpms.projects.centralApproveTitle')"
                    size="small"
                    variant="tonal"
                    color="success"
                    @click="openReviewDialog(p)"
                  />
                  <v-btn
                    v-if="isCentralUser && p.is_published"
                    icon="mdi-eye-off"
                    :aria-label="$t('gpms.projects.unpublishTitle')"
                    :title="$t('gpms.projects.unpublishTitle')"
                    size="small"
                    variant="text"
                    color="warning"
                    @click="promptUnpublish(p)"
                  />
                  <v-btn
                    v-if="canEditProjects"
                    icon="mdi-pencil-outline"
                    :aria-label="$t('gpms.common.edit')"
                    :title="$t('gpms.common.edit')"
                    size="small"
                    variant="text"
                    color="primary"
                    @click="openEditDialog(p)"
                  />
                </div>
              </td>
            </tr>
          </tbody>
        </v-table>
      </div>
    </v-card>

    <!-- PROJECT DETAILS DIALOG (OpenSoft Core CustomDialog — VQA-016) -->
    <custom-dialog
      v-model="detailsDialog"
      :title="selectedProject ? $t('gpms.projects.detailsHeader', { number: selectedProject.number, rev: selectedProject.current_revision || 1 }) : ''"
      width="820"
      height="auto"
    >
      <template v-if="selectedProject">
        <div class="gpms-card-header mb-4">
          <h2 class="text-h6 font-weight-bold text-on-surface mb-0">{{ selectedProject.title }}</h2>
          <GPMSStatusBadge domain="publication" :value="selectedProject.publication_status" :label="selectedProject.status_label" />
        </div>

        <GPMSWorkflowTimeline
          domain="publication"
          :current="selectedProject.publication_status"
          class="mb-4"
        />

        <v-row dense class="mb-4">
          <v-col cols="12" sm="4">
            <div class="gpms-inner-panel text-center h-100">
              <div class="text-caption text-medium-emphasis mb-1">{{ $t('gpms.projects.outputType') }}</div>
              <div class="font-weight-bold text-body-2 text-primary">{{ pickLocalized(selectedProject, 'output_type_name', $i18n.locale) }}</div>
            </div>
          </v-col>
          <v-col cols="12" sm="4">
            <div class="gpms-inner-panel text-center h-100">
              <div class="text-caption text-medium-emphasis mb-1">{{ $t('gpms.projects.colCapacity') }}</div>
              <div class="font-weight-bold text-body-2 text-on-surface">{{ selectedProject.min_team_size }} – {{ selectedProject.max_team_size }} {{ $t('gpms.common.studentsUnit') }}</div>
            </div>
          </v-col>
          <v-col cols="12" sm="4">
            <div class="gpms-inner-panel text-center h-100">
              <div class="text-caption text-medium-emphasis mb-1">{{ $t('gpms.projects.trackLabel') }}</div>
              <div class="font-weight-bold text-body-2 text-on-surface">{{ pickLocalized(selectedProject, 'track_name', $i18n.locale) }}</div>
            </div>
          </v-col>
        </v-row>

        <div class="mb-4">
          <h4 class="text-subtitle-2 font-weight-bold text-primary mb-1">{{ $t('gpms.projects.problemHeading') }}</h4>
          <p class="text-body-2 gpms-inner-panel mb-0">
            {{ selectedProject.problem || $t('gpms.projects.noProblemDetail') }}
          </p>
        </div>

        <div class="mb-4">
          <h4 class="text-subtitle-2 font-weight-bold text-primary mb-1">{{ $t('gpms.projects.solutionHeading') }}</h4>
          <p class="text-body-2 gpms-inner-panel mb-0">
            {{ selectedProject.description || $t('gpms.projects.noExtraDesc') }}
          </p>
        </div>

        <div v-if="selectedProject.example" class="mb-4">
          <h4 class="text-subtitle-2 font-weight-bold text-primary mb-1">{{ $t('gpms.projects.exampleLabel') }}</h4>
          <p class="text-body-2 gpms-inner-panel mb-0">{{ selectedProject.example }}</p>
        </div>

        <div v-if="Array.isArray(selectedProject.student_benefits) && selectedProject.student_benefits.length" class="mb-4">
          <h4 class="text-subtitle-2 font-weight-bold text-primary mb-1">{{ $t('gpms.projects.studentBenefitsLabel') }}</h4>
          <div class="d-flex flex-wrap ga-1">
            <v-chip
              v-for="(benefit, bIdx) in selectedProject.student_benefits"
              :key="bIdx"
              size="small"
              color="success"
              variant="tonal"
              label
            >
              {{ benefit }}
            </v-chip>
          </div>
        </div>

        <div v-if="selectedProject.community_impact" class="mb-4">
          <h4 class="text-subtitle-2 font-weight-bold text-primary mb-1">{{ $t('gpms.projects.communityImpactLabel') }}</h4>
          <p class="text-body-2 gpms-inner-panel mb-0">{{ selectedProject.community_impact }}</p>
        </div>

        <div v-if="projectRevisions.length > 0" class="mt-4">
          <h4 class="text-subtitle-2 font-weight-bold text-primary mb-2">
            <v-icon start size="18">mdi-history</v-icon>
            {{ $t('gpms.projects.revisionsHeading') }}
          </h4>
          <v-list density="compact" class="border rounded-lg pa-0">
            <v-list-item v-for="rev in projectRevisions" :key="rev.id" class="border-b">
              <v-list-item-title class="font-weight-bold text-body-2">
                {{ $t('gpms.projects.revisionItem', { no: rev.revision_no, reason: rev.reason }) }}
              </v-list-item-title>
              <v-list-item-subtitle class="text-caption">
                {{ $t('gpms.projects.revisionMeta', { status: rev.review_status_label, by: rev.changed_by_name }) }}
              </v-list-item-subtitle>
              <template v-slot:append v-if="isCentralUser && rev.review_status === 1">
                <v-btn size="x-small" color="success" variant="flat" class="me-1" @click="reviewProjectRevision(rev, true)">
                  {{ $t('gpms.projects.approveRevisionBtn') }}
                </v-btn>
                <v-btn size="x-small" color="error" variant="outlined" @click="promptRejectRevision(rev)">
                  {{ $t('gpms.projects.rejectBtn') }}
                </v-btn>
              </template>
            </v-list-item>
          </v-list>
        </div>
      </template>

      <template #actions>
        <div v-if="selectedProject" class="d-flex flex-wrap align-center justify-space-between w-100 ga-2">
          <div class="d-flex flex-wrap ga-2">
            <v-chip
              v-if="selectedProject.is_published && isStudentUser && !isCentralUser && studentHasActiveTeam"
              size="small"
              color="secondary"
              variant="tonal"
              label
              prepend-icon="mdi-account-check-outline"
              class="font-weight-bold"
              :title="$t('gpms.portal.alreadyInTeamTooltip')"
            >
              {{ $t('gpms.portal.alreadyInTeamChip') }}
            </v-chip>
            <v-btn
              v-else-if="selectedProject.is_published && (isStudentUser || isCentralUser)"
              color="primary"
              variant="flat"
              rounded="lg"
              prepend-icon="mdi-account-multiple-plus"
              class="font-weight-bold px-4"
              @click="createTeamOnProject(selectedProject); detailsDialog = false"
            >
              {{ $t('gpms.projects.formTeamOnProjectBtn') }}
            </v-btn>
            <v-btn
              v-if="isCentralUser && !selectedProject.is_published"
              color="success"
              variant="flat"
              rounded="lg"
              prepend-icon="mdi-check-decagram"
              class="font-weight-bold px-4"
              @click="openReviewDialog(selectedProject); detailsDialog = false"
            >
              {{ $t('gpms.projects.reviewPublishBtn') }}
            </v-btn>
          </div>
          <v-btn variant="text" @click="detailsDialog = false">{{ $t('gpms.common.close') }}</v-btn>
        </div>
      </template>
    </custom-dialog>

    <!-- CENTRAL PUBLICATION REVIEW DIALOG (Core CustomDialog — VQA-016) -->
    <custom-dialog
      v-model="reviewDialog"
      :title="selectedProject ? $t('gpms.projects.centralReviewDialogTitle', { number: selectedProject.number }) : ''"
      width="560"
      height="auto"
    >
      <template v-if="selectedProject">
        <v-select
          v-model="reviewDecision"
          :items="reviewDecisionOptions"
          item-title="title"
          item-value="value"
          :label="$t('gpms.projects.centralDecisionLabel')"
          variant="outlined"
          density="compact"
          hide-details="auto"
          rounded="lg"
          class="mb-3"
        ></v-select>
        <v-textarea
          v-model="reviewReason"
          :label="isReviewReasonRequired ? $t('gpms.projects.decisionReasonLabel') : $t('gpms.projects.decisionReasonOptionalLabel')"
          :placeholder="$t('gpms.projects.decisionReasonPlaceholder')"
          variant="outlined"
          density="compact"
          hide-details="auto"
          rows="3"
          rounded="lg"
        ></v-textarea>
      </template>

      <template #actions>
        <v-btn variant="text" @click="reviewDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn
          :color="reviewDecision === 5 ? 'error' : 'primary'"
          variant="flat"
          rounded="lg"
          class="font-weight-bold px-6"
          :loading="saving"
          @click="submitCentralReview"
        >
          {{ reviewDecision === 5 ? $t('gpms.projects.rejectBtn') : $t('gpms.projects.confirmCentralDecision') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- CREATE / EDIT DIALOG (Core CustomDialog — VQA-016) -->
    <custom-dialog
      v-model="formDialog"
      :title="isEditing ? $t('gpms.projects.editDialogTitle') : $t('gpms.projects.createDialogTitle')"
      width="740"
      height="auto"
    >
      <v-alert
        v-if="!isEditing"
        type="info"
        variant="tonal"
        density="compact"
        rounded="lg"
        class="mb-3 text-caption"
      >
        {{ $t('gpms.projects.draftNotice') }}
      </v-alert>

      <v-form ref="projectForm" class="project-form-compact" @submit.prevent="saveProject">
        <v-text-field
          v-model="formData.title"
          :label="$t('gpms.projects.projectTitleLabel')"
          :placeholder="$t('gpms.projects.projectTitlePlaceholder')"
          variant="outlined"
          density="compact"
          hide-details="auto"
          class="mb-2"
          rounded="lg"
        ></v-text-field>

        <v-row dense class="mb-1">
          <v-col cols="12" sm="6">
            <v-select
              v-model="formData.fk_output_type"
              :items="outputTypeOptions"
              :item-title="(item) => pickLocalized(item, 'name', $i18n.locale)"
              item-value="id"
              :label="$t('gpms.projects.outputTypeRequired')"
              :placeholder="$t('gpms.projects.selectOutputTypePlaceholder')"
              variant="outlined"
              density="compact"
              hide-details="auto"
              clearable
              rounded="lg"
            ></v-select>
          </v-col>
          <v-col cols="12" sm="6">
            <v-select
              v-model="formData.fk_track"
              :items="trackOptions"
              :item-title="(item) => pickLocalized(item, 'name', $i18n.locale)"
              item-value="id"
              :label="$t('gpms.projects.trackRequired')"
              :placeholder="$t('gpms.projects.selectTrackPlaceholder')"
              variant="outlined"
              density="compact"
              hide-details="auto"
              clearable
              rounded="lg"
            ></v-select>
          </v-col>
        </v-row>

        <v-row dense class="mb-1">
          <v-col cols="12" sm="4">
            <v-select
              v-model="formData.fk_difficulty"
              :items="difficultyOptions"
              :item-title="(item) => pickLocalized(item, 'name', $i18n.locale)"
              item-value="id"
              :label="$t('gpms.projects.difficultyRequired')"
              :placeholder="$t('gpms.projects.selectDifficultyPlaceholder')"
              variant="outlined"
              density="compact"
              hide-details="auto"
              clearable
              rounded="lg"
            ></v-select>
          </v-col>
          <v-col cols="12" sm="4">
            <v-select
              v-model="formData.fk_sector"
              :items="sectorOptions"
              :item-title="(item) => pickLocalized(item, 'name', $i18n.locale)"
              item-value="id"
              :label="$t('gpms.projects.targetSectorLabel')"
              :placeholder="$t('gpms.projects.selectSectorPlaceholder')"
              variant="outlined"
              density="compact"
              hide-details="auto"
              clearable
              rounded="lg"
            ></v-select>
          </v-col>
          <v-col cols="6" sm="2">
            <v-text-field
              v-model.number="formData.min_team_size"
              :label="$t('gpms.projects.minSizeLabel')"
              type="number"
              min="1"
              max="20"
              variant="outlined"
              density="compact"
              hide-details="auto"
              rounded="lg"
            ></v-text-field>
          </v-col>
          <v-col cols="6" sm="2">
            <v-text-field
              v-model.number="formData.max_team_size"
              :label="$t('gpms.projects.maxSizeLabel')"
              type="number"
              min="1"
              max="20"
              variant="outlined"
              density="compact"
              hide-details="auto"
              rounded="lg"
            ></v-text-field>
          </v-col>
        </v-row>

        <v-textarea
          v-model="formData.problem"
          :label="$t('gpms.projects.problemInputLabel')"
          variant="outlined"
          density="compact"
          hide-details="auto"
          rows="2"
          class="mb-2"
          rounded="lg"
        ></v-textarea>

        <v-textarea
          v-model="formData.description"
          :label="$t('gpms.projects.descriptionInputLabel')"
          variant="outlined"
          density="compact"
          hide-details="auto"
          rows="2"
          class="mb-2"
          rounded="lg"
        ></v-textarea>

        <v-combobox
          v-model="formData.suggested_tech"
          :label="$t('gpms.projects.techInputLabel')"
          multiple
          chips
          closable-chips
          variant="outlined"
          density="compact"
          hide-details="auto"
          class="mb-2"
          rounded="lg"
        ></v-combobox>

        <!-- Collapsible Targeting & Rich Metadata -->
        <v-expansion-panels v-model="metadataPanel" variant="accordion" class="mt-2">
          <v-expansion-panel value="targeting" elevation="0" class="border rounded-lg overflow-hidden">
            <v-expansion-panel-title class="py-2 px-3 text-body-2 font-weight-bold">
              <div class="d-flex align-center ga-2">
                <v-icon size="18" color="primary">mdi-tune-variant</v-icon>
                <span>{{ $t('gpms.projects.targetingMetadataTitle') }}</span>
              </div>
            </v-expansion-panel-title>
            <v-expansion-panel-text class="pt-2">
              <v-progress-linear v-if="editDetailLoading" indeterminate color="primary" class="mb-3" />

              <!-- Targeting Scopes -->
              <div class="text-caption font-weight-bold text-primary mb-1">
                {{ $t('gpms.projects.targetingSectionLabel') }}
              </div>
              <v-row dense class="mb-2">
                <v-col cols="12" sm="4">
                  <v-switch
                    v-model="formData.is_all_universities"
                    :label="$t('gpms.projects.allUniversitiesLabel')"
                    color="primary"
                    density="compact"
                    hide-details
                  />
                </v-col>
                <v-col cols="12" sm="4">
                  <v-switch
                    v-model="formData.is_all_specializations"
                    :label="$t('gpms.projects.allSpecializationsLabel')"
                    color="primary"
                    density="compact"
                    hide-details
                  />
                </v-col>
                <v-col cols="12" sm="4">
                  <v-switch
                    v-model="formData.is_all_levels"
                    :label="$t('gpms.projects.allLevelsLabel')"
                    color="primary"
                    density="compact"
                    hide-details
                  />
                </v-col>
              </v-row>

              <v-autocomplete
                v-if="!formData.is_all_universities"
                v-model="formData.university_branch_ids"
                :items="branchOptions"
                :item-title="(item) => pickLocalized(item, 'name', $i18n.locale)"
                item-value="id"
                :label="$t('gpms.projects.targetUniversitiesLabel')"
                :placeholder="$t('gpms.projects.selectUniversitiesPlaceholder')"
                multiple
                chips
                closable-chips
                variant="outlined"
                density="compact"
                hide-details="auto"
                class="mb-2"
                rounded="lg"
              />

              <v-autocomplete
                v-if="!formData.is_all_specializations"
                v-model="formData.specialization_ids"
                :items="specializationOptions"
                :item-title="(item) => pickLocalized(item, 'name', $i18n.locale)"
                item-value="id"
                :label="$t('gpms.projects.targetSpecializationsLabel')"
                :placeholder="$t('gpms.projects.selectSpecializationsPlaceholder')"
                multiple
                chips
                closable-chips
                variant="outlined"
                density="compact"
                hide-details="auto"
                class="mb-2"
                rounded="lg"
              />

              <v-select
                v-if="!formData.is_all_levels"
                v-model="formData.level_numbers"
                :items="academicLevelOptions"
                item-title="title"
                item-value="value"
                :label="$t('gpms.projects.targetLevelsLabel')"
                :placeholder="$t('gpms.projects.selectLevelsPlaceholder')"
                multiple
                chips
                closable-chips
                variant="outlined"
                density="compact"
                hide-details="auto"
                class="mb-2"
                rounded="lg"
              />

              <v-divider class="my-2" />

              <!-- Rich Metadata -->
              <div class="text-caption font-weight-bold text-primary mb-2">
                {{ $t('gpms.projects.richMetadataSectionLabel') }}
              </div>

              <v-autocomplete
                v-model="formData.tag_ids"
                :items="tagOptions"
                item-title="name"
                item-value="id"
                :label="$t('gpms.projects.tagsLabel')"
                :placeholder="$t('gpms.projects.tagsPlaceholder')"
                multiple
                chips
                closable-chips
                variant="outlined"
                density="compact"
                hide-details="auto"
                class="mb-2"
                rounded="lg"
              />

              <v-textarea
                v-model="formData.example"
                :label="$t('gpms.projects.exampleLabel')"
                :placeholder="$t('gpms.projects.examplePlaceholder')"
                variant="outlined"
                density="compact"
                hide-details="auto"
                rows="2"
                class="mb-2"
                rounded="lg"
              />

              <v-combobox
                v-model="formData.student_benefits"
                :label="$t('gpms.projects.studentBenefitsLabel')"
                :placeholder="$t('gpms.projects.studentBenefitsPlaceholder')"
                multiple
                chips
                closable-chips
                variant="outlined"
                density="compact"
                hide-details="auto"
                class="mb-2"
                rounded="lg"
              />

              <v-textarea
                v-model="formData.community_impact"
                :label="$t('gpms.projects.communityImpactLabel')"
                :placeholder="$t('gpms.projects.communityImpactPlaceholder')"
                variant="outlined"
                density="compact"
                hide-details="auto"
                rows="2"
                rounded="lg"
              />
            </v-expansion-panel-text>
          </v-expansion-panel>
        </v-expansion-panels>
      </v-form>

      <template #actions>
        <v-btn variant="text" @click="formDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="saving" @click="saveProject">
          {{ isEditing ? $t('gpms.common.saveChanges') : $t('gpms.projects.saveAsDraft') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- ADMIN CREATE TEAM ON BEHALF OF STUDENT DIALOG (Core CustomDialog — VQA-016) -->
    <custom-dialog
      v-model="teamStudentDialog"
      :title="$t('gpms.projects.teamForStudentTitle')"
      width="520"
      height="auto"
    >
      <template v-if="teamDialogProject">
        <div class="text-body-2 font-weight-bold mb-1">{{ teamDialogProject.title }}</div>
        <div class="text-caption text-medium-emphasis mb-4">
          {{ $t('gpms.projects.teamForStudentHelp') }}
        </div>

        <v-autocomplete
          v-model="selectedStudentForTeam"
          :items="studentsOptions"
          :item-title="(s) => `${s.full_name_ar} (${s.academic_no || s.username}) — ${s.specialization_name || ''}`"
          item-value="student_id"
          :label="$t('gpms.projects.studentRepLabel')"
          variant="outlined"
          density="comfortable"
          rounded="lg"
          clearable
          :no-data-text="$t('gpms.projects.noStudentsAvailable')"
        ></v-autocomplete>
      </template>

      <template #actions>
        <v-btn variant="text" @click="teamStudentDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn
          color="primary"
          variant="flat"
          rounded="lg"
          class="font-weight-bold px-6"
          :disabled="!selectedStudentForTeam"
          :loading="teamDialogProject && actionLoadingId === teamDialogProject.id"
          @click="confirmCreateTeamForStudent"
        >
          {{ $t('gpms.projects.createTeamBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- Core Global ConfirmDialog: Unpublish Project -->
    <ConfirmDialog
      v-model="unpublishConfirmDialog"
      type="warning"
      :title="$t('gpms.projects.unpublishConfirmTitle')"
      :message="unpublishTarget ? $t('gpms.projects.unpublishConfirmMsg', { title: unpublishTarget.title }) : ''"
      :text_right="$t('gpms.projects.unpublishTitle')"
      :text_left="$t('gpms.common.cancel')"
      :confirmBtn="performUnpublish"
    >
      <template #body>
        <v-textarea
          v-model="unpublishReason"
          :label="$t('gpms.projects.unpublishReasonLabel')"
          :placeholder="$t('gpms.projects.unpublishReasonPlaceholder')"
          variant="outlined"
          density="compact"
          hide-details="auto"
          rows="2"
          rounded="lg"
          class="mt-3 text-start"
        />
      </template>
    </ConfirmDialog>

    <!-- Core Global ConfirmDialog: Reject Publication -->
    <ConfirmDialog
      v-model="rejectPubConfirmDialog"
      type="error"
      :title="$t('gpms.projects.rejectConfirmTitle')"
      :message="selectedProject ? $t('gpms.projects.rejectPubConfirmMsg', { title: selectedProject.title }) : ''"
      :text_right="$t('gpms.projects.rejectBtn')"
      :text_left="$t('gpms.common.cancel')"
      :confirmBtn="performCentralReview"
    >
      <template #body>
        <div v-if="reviewReason.trim()" class="gpms-inner-panel mt-3 text-start text-body-2">
          <div class="text-caption text-medium-emphasis mb-1">{{ $t('gpms.projects.rejectReasonPreviewLabel') }}</div>
          <div>{{ reviewReason.trim() }}</div>
        </div>
      </template>
    </ConfirmDialog>

    <!-- Core Global ConfirmDialog: Reject Project Revision with Real Reason -->
    <ConfirmDialog
      v-model="rejectRevisionConfirmDialog"
      type="error"
      :title="$t('gpms.projects.rejectRevisionConfirmTitle')"
      :message="rejectRevisionTarget ? $t('gpms.projects.rejectRevisionConfirmMsg', { no: rejectRevisionTarget.revision_no }) : ''"
      :text_right="$t('gpms.projects.rejectBtn')"
      :text_left="$t('gpms.common.cancel')"
      :confirmBtn="performRejectRevision"
    >
      <template #body>
        <v-textarea
          v-model="rejectRevisionReason"
          :label="$t('gpms.projects.rejectReasonRequiredLabel')"
          :placeholder="$t('gpms.projects.rejectReasonPlaceholder')"
          :error-messages="rejectRevisionError"
          variant="outlined"
          density="compact"
          hide-details="auto"
          rows="2"
          rounded="lg"
          class="mt-3 text-start"
          @update:model-value="rejectRevisionError = ''"
        />
      </template>
    </ConfirmDialog>
  </div>
</template>

<script>
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import GPMSWorkflowTimeline from "@/components/gpms/GPMSWorkflowTimeline.vue";
import { getStatusMeta } from "@/utils/gpmsStatus";
import { notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

const emptyProjectForm = () => ({
  id: null,
  title: "",
  fk_output_type: null,
  fk_track: null,
  fk_difficulty: null,
  fk_sector: null,
  min_team_size: 2,
  max_team_size: 4,
  problem: "",
  description: "",
  suggested_tech: [],
  is_all_universities: true,
  is_all_specializations: true,
  is_all_levels: true,
  university_branch_ids: [],
  specialization_ids: [],
  level_numbers: [],
  tag_ids: [],
  example: "",
  student_benefits: [],
  community_impact: "",
});

export default {
  components: { GPMSPageHeader, GPMSErrorState, GPMSStatusBadge, GPMSWorkflowTimeline },
  name: "SuggestedProjectsView",
  data() {
    return {
      viewMode: "cards",
      loading: false,
      saving: false,
      editDetailLoading: false,
      loadError: "",
      actionLoadingId: null,
      projects: [],
      outputTypeOptions: [],
      trackOptions: [],
      difficultyOptions: [],
      sectorOptions: [],
      tagOptions: [],
      branchOptions: [],
      specializationOptions: [],
      umsLevelOptions: [],
      studentsOptions: [],
      userRoles: [],
      isCentralUser: false,
      isStudentUser: false,
      studentHasActiveTeam: false,
      teamStudentDialog: false,
      teamDialogProject: null,
      selectedStudentForTeam: null,
      searchQuery: "",
      selectedStatus: "all",
      selectedDifficulty: "all",
      detailsDialog: false,
      reviewDialog: false,
      reviewDecision: 4,
      reviewReason: "",
      selectedProject: null,
      projectRevisions: [],
      formDialog: false,
      isEditing: false,
      metadataPanel: null,
      formData: emptyProjectForm(),
      unpublishConfirmDialog: false,
      unpublishTarget: null,
      unpublishReason: "",
      rejectPubConfirmDialog: false,
      rejectRevisionConfirmDialog: false,
      rejectRevisionTarget: null,
      rejectRevisionReason: "",
      rejectRevisionError: "",
    };
  },
  computed: {
    statusOptions() {
      return [
        { title: this.$t("gpms.projects.allStatuses"), value: "all" },
        { title: this.$t("gpms.projects.statusPublished"), value: 4 },
        { title: this.$t("gpms.projects.statusDraft"), value: 1 },
        { title: this.$t("gpms.projects.statusPendingReview"), value: 2 },
        { title: this.$t("gpms.projects.statusChangesRequested"), value: 7 },
      ];
    },
    reviewDecisionOptions() {
      return [
        { title: this.$t("gpms.projects.decisionPublished"), value: 4 },
        { title: this.$t("gpms.projects.decisionChanges"), value: 7 },
        { title: this.$t("gpms.projects.decisionRejected"), value: 5 },
        { title: this.$t("gpms.projects.decisionArchived"), value: 6 },
      ];
    },
    isReviewReasonRequired() {
      return this.reviewDecision === 5 || this.reviewDecision === 7;
    },
    academicLevelOptions() {
      const labelByNumber = new Map(
        (this.umsLevelOptions || []).map((lvl) => [
          Number(lvl.level_number),
          pickLocalized(lvl, "name", this.$i18n.locale) ||
            this.$t("gpms.projects.academicLevelItem", { level: lvl.level_number }),
        ])
      );
      if (!this.formData.is_all_specializations && Array.isArray(this.formData.specialization_ids) && this.formData.specialization_ids.length) {
        const selectedSpecs = this.specializationOptions.filter((sp) =>
          this.formData.specialization_ids.includes(sp.id)
        );
        const levelSet = new Set();
        selectedSpecs.forEach((sp) => {
          const startL = Math.max(1, Number(sp.start_from_level || 1));
          const maxL = Math.min(8, Number(sp.number_of_levels || 4));
          for (let n = startL; n <= maxL; n += 1) levelSet.add(n);
        });
        if (levelSet.size) {
          return Array.from(levelSet)
            .sort((a, b) => a - b)
            .map((n) => ({
              title: labelByNumber.get(n) || this.$t("gpms.projects.academicLevelItem", { level: n }),
              value: n,
            }));
        }
      }
      return (this.umsLevelOptions || []).map((lvl) => ({
        title:
          pickLocalized(lvl, "name", this.$i18n.locale) ||
          this.$t("gpms.projects.academicLevelItem", { level: lvl.level_number }),
        value: Number(lvl.level_number),
      }));
    },
    canEditProjects() {
      const authStore = shared.useAuthStore?.();
      if (authStore) {
        return authStore.checkPermission("add", "gpms-suggested-projects") || authStore.checkPermission("edit", "gpms-suggested-projects");
      }
      return false;
    },
    difficultyFilterOptions() {
      return [
        { title: this.$t("gpms.projects.allLevels"), value: "all" },
        ...this.difficultyOptions.map((d) => ({ title: pickLocalized(d, "name", this.$i18n.locale), value: d.id })),
      ];
    },
    filteredProjects() {
      return this.projects.filter((p) => {
        if (this.searchQuery) {
          const q = this.searchQuery.toLowerCase();
          const matchTitle = p.title && p.title.toLowerCase().includes(q);
          const matchNum = p.number && p.number.toLowerCase().includes(q);
          const matchDesc = p.description && p.description.toLowerCase().includes(q);
          if (!matchTitle && !matchNum && !matchDesc) return false;
        }
        if (this.selectedStatus !== "all" && p.publication_status !== Number(this.selectedStatus)) {
          return false;
        }
        if (this.selectedDifficulty !== "all" && p.fk_difficulty !== Number(this.selectedDifficulty)) {
          return false;
        }
        return true;
      });
    },
  },
  mounted() {
    this.fetchAllData();
  },
  methods: {
    pickLocalized,
    extractList(res) {
      const d = res?.data?.data || res?.data?.results || res?.data || [];
      return Array.isArray(d) ? d : [];
    },
    normalizeBenefits(val) {
      if (Array.isArray(val)) return val.map((x) => String(x)).filter((s) => s.trim());
      if (typeof val === "string" && val.trim()) return [val.trim()];
      return [];
    },
    async fetchAllData() {
      this.loading = true;
      this.loadError = "";
      try {
        const [projRes, otRes, trRes, dfRes, scRes, tagRes, lookRes] = await Promise.all([
          shared.api.get("gpms/suggested-project/"),
          shared.api.get("gpms/output-type/").catch(() => null),
          shared.api.get("gpms/project-track/").catch(() => null),
          shared.api.get("gpms/difficulty-level/").catch(() => null),
          shared.api.get("gpms/target-sector/").catch(() => null),
          shared.api.get("gpms/tag/").catch(() => null),
          shared.api.get("gpms/ums-lookups/").catch(() => null),
        ]);
        this.projects = this.extractList(projRes);
        if (otRes) this.outputTypeOptions = this.extractList(otRes);
        if (trRes) this.trackOptions = this.extractList(trRes);
        if (dfRes) this.difficultyOptions = this.extractList(dfRes);
        if (scRes) this.sectorOptions = this.extractList(scRes);
        if (tagRes) this.tagOptions = this.extractList(tagRes).filter((t) => t.is_active !== false);

        const lookData = lookRes?.data?.data || {};
        this.studentsOptions = Array.isArray(lookData.students) ? lookData.students : [];
        this.branchOptions = Array.isArray(lookData.branches) ? lookData.branches : [];
        this.specializationOptions = Array.isArray(lookData.specializations) ? lookData.specializations : [];
        this.umsLevelOptions = Array.isArray(lookData.levels) ? lookData.levels : [];
        const uCtx = lookData.current_user;
        if (uCtx) {
          this.userRoles = uCtx.roles || [];
          this.isCentralUser = !!uCtx.is_central;
          this.isStudentUser = !!uCtx.student_profile;
        }
        if (this.isStudentUser && !this.isCentralUser) {
          const teamRes = await shared.api.get("gpms/team/").catch(() => null);
          const myTeams = teamRes ? this.extractList(teamRes) : [];
          const stuId = uCtx?.student_profile?.student_id;
          this.studentHasActiveTeam = myTeams.some((t) => {
            if (Number(t.status) === 8) return false;
            if (t.is_current_user_member === true) return true;
            return stuId != null && (t.members || []).some((m) => Number(m.fk_student_id) === Number(stuId) && Number(m.status) === 1);
          });
        } else {
          this.studentHasActiveTeam = false;
        }
      } catch (err) {
        console.error("Error fetching projects data", err);
        this.loadError = err?.response?.data?.message || this.$t("gpms.common.fetchError");
      } finally {
        this.loading = false;
      }
    },
    async openDetails(project) {
      this.selectedProject = project;
      this.projectRevisions = [];
      this.detailsDialog = true;
      try {
        const [detailRes, revRes] = await Promise.all([
          shared.api.get(`gpms/suggested-project/${project.id}/`).catch(() => null),
          shared.api.get(`gpms/suggested-project/${project.id}/revisions/`).catch(() => null),
        ]);
        const detail = detailRes?.data?.data || detailRes?.data;
        if (detail && detail.id === project.id) {
          this.selectedProject = { ...project, ...detail };
        }
        const revs = revRes ? this.extractList(revRes) : (Array.isArray(detail?.revisions) ? detail.revisions : []);
        this.projectRevisions = revs;
      } catch (e) {
        this.projectRevisions = [];
      }
    },
    openCreateDialog() {
      this.isEditing = false;
      this.metadataPanel = null;
      this.editDetailLoading = false;
      this.formData = emptyProjectForm();
      this.formDialog = true;
    },
    async openEditDialog(project) {
      this.isEditing = true;
      this.metadataPanel = null;
      this.formData = {
        ...emptyProjectForm(),
        id: project.id,
        title: project.title || "",
        fk_output_type: project.fk_output_type ?? null,
        fk_track: project.fk_track ?? null,
        fk_difficulty: project.fk_difficulty ?? null,
        fk_sector: project.fk_sector ?? null,
        min_team_size: project.min_team_size || 2,
        max_team_size: project.max_team_size || 4,
        problem: project.problem || "",
        description: project.description || "",
        suggested_tech: Array.isArray(project.suggested_tech) ? [...project.suggested_tech] : [],
        is_all_universities: project.is_all_universities !== false,
        is_all_specializations: project.is_all_specializations !== false,
        is_all_levels: project.is_all_levels !== false,
        student_benefits: this.normalizeBenefits(project.student_benefits),
      };
      this.formDialog = true;
      this.editDetailLoading = true;
      try {
        const res = await shared.api.get(`gpms/suggested-project/${project.id}/`);
        const detail = res?.data?.data || res?.data;
        if (!detail || this.formData.id !== project.id) return;
        this.formData = {
          ...this.formData,
          is_all_universities: detail.is_all_universities !== false,
          is_all_specializations: detail.is_all_specializations !== false,
          is_all_levels: detail.is_all_levels !== false,
          university_branch_ids: Array.isArray(detail.universities)
            ? detail.universities.map((u) => u.fk_branch_id).filter(Boolean)
            : [],
          specialization_ids: Array.isArray(detail.specializations)
            ? detail.specializations.map((s) => s.fk_specialization_id).filter(Boolean)
            : [],
          level_numbers: Array.isArray(detail.levels)
            ? detail.levels.map((l) => l.level_number).filter(Boolean)
            : [],
          tag_ids: Array.isArray(detail.tags)
            ? detail.tags.map((t) => (typeof t === "object" ? t.id : t)).filter(Boolean)
            : [],
          example: detail.example || "",
          student_benefits: this.normalizeBenefits(detail.student_benefits),
          community_impact: detail.community_impact || "",
        };
      } catch (err) {
        console.error("Error hydrating project details", err);
      } finally {
        this.editDetailLoading = false;
      }
    },
    async saveProject() {
      if (!this.formData.title?.trim() || !this.formData.fk_output_type || !this.formData.fk_track) {
        this.showToast(this.$t("gpms.projects.validationRequiredFields"), "warning");
        return;
      }
      if (Number(this.formData.min_team_size) > Number(this.formData.max_team_size)) {
        this.showToast(this.$t("gpms.projects.validationTeamSize"), "warning");
        return;
      }
      this.saving = true;
      try {
        const { id, ...raw } = this.formData;
        const payload = {
          ...raw,
          title: raw.title.trim(),
          problem: (raw.problem || raw.description || raw.title).trim(),
          description: (raw.description || raw.problem || raw.title).trim(),
          suggested_tech: Array.isArray(raw.suggested_tech)
            ? raw.suggested_tech.map((t) => String(t).trim()).filter(Boolean)
            : [],
          student_benefits: this.normalizeBenefits(raw.student_benefits),
          example: (raw.example || "").trim(),
          community_impact: (raw.community_impact || "").trim(),
          is_all_universities: !!raw.is_all_universities,
          is_all_specializations: !!raw.is_all_specializations,
          is_all_levels: !!raw.is_all_levels,
          university_branch_ids: raw.is_all_universities ? [] : (raw.university_branch_ids || []),
          specialization_ids: raw.is_all_specializations ? [] : (raw.specialization_ids || []),
          level_numbers: raw.is_all_levels ? [] : (raw.level_numbers || []),
          tag_ids: Array.isArray(raw.tag_ids) ? raw.tag_ids : [],
        };
        if (this.isEditing && id) {
          await shared.api.patch(`gpms/suggested-project/${id}/`, payload);
          this.showToast(this.$t("gpms.projects.updatedSuccess"), "success");
        } else {
          await shared.api.post("gpms/suggested-project/", payload);
          this.showToast(this.$t("gpms.projects.createdSuccess"), "success");
        }
        this.formDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.projects.saveProjectError");
        this.showToast(msg, "error");
      } finally {
        this.saving = false;
      }
    },
    async submitForCentralReview(project) {
      try {
        await shared.api.post(`gpms/suggested-project/${project.id}/submit-for-review/`, {
          reason: this.$t("gpms.projects.sentForReviewSuccess"),
        });
        this.showToast(this.$t("gpms.projects.sentForReviewSuccess"), "success");
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.projects.sentForReviewError");
        this.showToast(msg, "error");
      }
    },
    openReviewDialog(project) {
      this.selectedProject = project;
      this.reviewDecision = 4;
      this.reviewReason = "";
      this.reviewDialog = true;
    },
    submitCentralReview() {
      if (!this.selectedProject) return;
      if (this.isReviewReasonRequired && !this.reviewReason.trim()) {
        this.showToast(this.$t("gpms.projects.validationRejectReason"), "warning");
        return;
      }
      if (this.reviewDecision === 5) {
        this.rejectPubConfirmDialog = true;
        return;
      }
      this.performCentralReview();
    },
    async performCentralReview() {
      if (!this.selectedProject) return;
      this.saving = true;
      try {
        await shared.api.post(`gpms/suggested-project/${this.selectedProject.id}/review-publication/`, {
          decision: this.reviewDecision,
          reason: this.reviewReason.trim(),
        });
        this.showToast(this.$t("gpms.projects.centralDecisionSaved"), "success");
        this.reviewDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.projects.centralDecisionError");
        this.showToast(msg, "error");
      } finally {
        this.saving = false;
      }
    },
    promptUnpublish(project) {
      this.unpublishTarget = project;
      this.unpublishReason = "";
      this.unpublishConfirmDialog = true;
    },
    async performUnpublish() {
      const project = this.unpublishTarget;
      if (!project) return;
      try {
        await shared.api.patch(`gpms/suggested-project/${project.id}/unpublish/`, {
          reason: this.unpublishReason.trim(),
        });
        this.showToast(this.$t("gpms.projects.unpublishedSuccess"), "info");
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.projects.unpublishError");
        this.showToast(msg, "error");
      } finally {
        this.unpublishTarget = null;
        this.unpublishReason = "";
      }
    },
    promptRejectRevision(rev) {
      this.rejectRevisionTarget = rev;
      this.rejectRevisionReason = "";
      this.rejectRevisionError = "";
      this.rejectRevisionConfirmDialog = true;
    },
    async performRejectRevision() {
      const rev = this.rejectRevisionTarget;
      if (!rev || !this.selectedProject) return;
      const reason = this.rejectRevisionReason.trim();
      if (!reason) {
        this.rejectRevisionError = this.$t("gpms.projects.validationRejectReason");
        this.showToast(this.$t("gpms.projects.validationRejectReason"), "warning");
        setTimeout(() => {
          this.rejectRevisionConfirmDialog = true;
        }, 0);
        return;
      }
      await this.reviewProjectRevision(rev, false, reason);
      this.rejectRevisionTarget = null;
      this.rejectRevisionReason = "";
      this.rejectRevisionError = "";
    },
    async reviewProjectRevision(rev, approve, reason = "") {
      try {
        await shared.api.post(`gpms/suggested-project/${this.selectedProject.id}/review-revision/`, {
          revision_id: rev.id,
          approve,
          reason: approve ? (reason || this.$t("gpms.projects.approveRevisionBtn")) : reason,
        });
        this.showToast(approve ? this.$t("gpms.projects.revisionApproved") : this.$t("gpms.projects.revisionRejected"), "success");
        await this.openDetails(this.selectedProject);
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.projects.revisionError");
        this.showToast(msg, "error");
      }
    },
    async createTeamOnProject(project) {
      if (!this.isStudentUser && this.isCentralUser) {
        this.teamDialogProject = project;
        this.selectedStudentForTeam = null;
        this.teamStudentDialog = true;
        return;
      }

      this.actionLoadingId = project.id;
      try {
        await shared.api.post("gpms/team/create-by-student/", {
          fk_project: project.id,
        });
        this.showToast(this.$t("gpms.projects.teamCreatedRedirect"), "success");
        setTimeout(() => {
          this.$router.push({ name: "gpms-teams" });
        }, 900);
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.projects.teamCreateEligibilityError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoadingId = null;
      }
    },
    async confirmCreateTeamForStudent() {
      if (!this.teamDialogProject || !this.selectedStudentForTeam) return;
      this.actionLoadingId = this.teamDialogProject.id;
      try {
        await shared.api.post("gpms/team/create-by-student/", {
          fk_project: this.teamDialogProject.id,
          student_id: this.selectedStudentForTeam,
        });
        this.teamStudentDialog = false;
        this.showToast(this.$t("gpms.projects.teamCreatedForStudentRedirect"), "success");
        setTimeout(() => {
          this.$router.push({ name: "gpms-teams" });
        }, 900);
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.projects.teamCreateEligibilityError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoadingId = null;
      }
    },
    getDifficultyLabel(val, proj = null) {
      const found = this.difficultyOptions.find((d) => d.id === val);
      if (found) return pickLocalized(found, "name", this.$i18n.locale);
      if (proj) return pickLocalized(proj, "difficulty_name", this.$i18n.locale) || this.$t("gpms.common.general");
      return this.$t("gpms.common.general");
    },
    getStatusLabel(status) {
      return getStatusMeta("publication", Number(status), this.$t).label;
    },
    getStatusColor(status) {
      return getStatusMeta("publication", Number(status)).color;
    },
    showToast(text, color = "success") {
      notifyToast(text, color);
    },
  },
};
</script>

<style scoped>
.projects-table-wrap {
  width: 100%;
  max-width: 100%;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

.text-clamp-3 {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.project-title {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  line-height: 1.45;
  min-height: 2.9em;
}
</style>
