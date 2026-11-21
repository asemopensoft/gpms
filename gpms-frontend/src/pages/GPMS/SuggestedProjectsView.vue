<template>
  <div class="suggested-projects-view pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- Top Header -->
    <GPMSPageHeader
      :title="$t('gpms.projects.title')"
      :description="$t('gpms.projects.description')"
      icon="mdi-folder-star-outline"
    >
      <template #actions>
        <!-- View Toggle -->
        <v-btn-toggle v-model="viewMode" mandatory density="comfortable" color="primary" variant="outlined" rounded="lg">
          <v-btn value="cards" prepend-icon="mdi-view-grid-outline">{{ $t('gpms.projects.cardsView') }}</v-btn>
          <v-btn value="table" prepend-icon="mdi-table">{{ $t('gpms.projects.tableView') }}</v-btn>
        </v-btn-toggle>

        <!-- Add Project Button -->
        <v-btn
          v-if="canEditProjects"
          color="primary"
          prepend-icon="mdi-plus"
          rounded="lg"
          class="font-weight-bold"
          @click="openCreateDialog"
        >
          {{ $t('gpms.projects.addDraftBtn') }}
        </v-btn>

        <!-- Refresh -->
        <v-btn icon="mdi-refresh" :aria-label="$t('gpms.common.refreshData')" variant="tonal" rounded="lg" :loading="loading" @click="fetchAllData"></v-btn>
      </template>
      <!-- Filter Controls Bar -->
      <v-divider class="my-4"></v-divider>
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

        <v-col cols="12" md="4">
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

        <v-col cols="12" md="4">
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

    <!-- Loading State -->
    <v-row v-if="loading && projects.length === 0">
      <v-col cols="12" sm="6" lg="4" v-for="i in 6" :key="i">
        <v-skeleton-loader type="article, actions" class="rounded-xl border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <!-- Empty State -->
    <v-card v-else-if="filteredProjects.length === 0" class="pa-12 text-center rounded-xl border bg-surface">
      <v-avatar color="surface-variant" size="80" class="mb-4">
        <v-icon size="40" color="primary">mdi-folder-open-outline</v-icon>
      </v-avatar>
      <h3 class="text-h6 font-weight-bold mb-2">{{ $t('gpms.projects.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-6">{{ $t('gpms.projects.emptySubtitle') }}</p>
      <v-btn v-if="canEditProjects" color="primary" prepend-icon="mdi-plus" rounded="lg" @click="openCreateDialog">
        {{ $t('gpms.projects.addDraftBtn') }}
      </v-btn>
    </v-card>

    <!-- CARDS VIEW MODE -->
    <v-row v-else-if="viewMode === 'cards'">
      <v-col cols="12" sm="6" lg="4" v-for="p in filteredProjects" :key="p.id">
        <v-card class="project-card rounded-xl h-100 d-flex flex-column border elevation-1" hover>
          <!-- Card Header -->
          <div class="pa-4 pb-2 d-flex align-center justify-space-between">
            <div class="d-flex align-center ga-2">
              <v-chip size="x-small" color="primary" variant="flat" class="font-weight-bold font-mono">
                {{ p.number || ('PRJ-' + p.id) }}
              </v-chip>
              <v-chip size="x-small" color="primary" variant="tonal" class="font-weight-bold">
                {{ getDifficultyLabel(p.fk_difficulty, p) }}
              </v-chip>
            </div>

            <!-- Publication Status Badge -->
            <GPMSStatusBadge domain="publication" :value="p.publication_status" :label="p.status_label" />
          </div>

          <!-- Title & Body -->
          <v-card-text class="pt-2 pb-3 flex-grow-1">
            <h3 class="text-subtitle-1 font-weight-bold mb-1 project-title" :title="p.title">
              {{ p.title }}
            </h3>
            <div class="text-caption text-primary font-weight-bold mb-2">
              {{ pickLocalized(p, 'track_name', $i18n.locale) || p.track_name }} • {{ pickLocalized(p, 'output_type_name', $i18n.locale) || p.output_type_name }}
            </div>
            <p class="text-body-2 text-medium-emphasis mb-3 text-clamp-3">
              {{ p.description || p.problem || $t('gpms.projects.noShortDesc') }}
            </p>

            <!-- Tech Stack Chips -->
            <div class="d-flex flex-wrap ga-1 mb-3" v-if="p.suggested_tech && p.suggested_tech.length">
              <v-chip
                v-for="(tech, idx) in p.suggested_tech.slice(0, 3)"
                :key="idx"
                size="x-small"
                color="primary"
                variant="tonal"
                class="font-weight-medium"
              >
                {{ tech }}
              </v-chip>
              <v-chip v-if="p.suggested_tech.length > 3" size="x-small" color="primary" variant="tonal">
                +{{ p.suggested_tech.length - 3 }}
              </v-chip>
            </div>

            <!-- Team Capacity Indicator -->
            <div class="capacity-box pa-2 rounded-lg bg-surface-variant d-flex align-center justify-space-between">
              <div class="d-flex align-center ga-2 text-caption font-weight-bold text-on-surface-variant">
                <v-icon size="16" color="primary">mdi-account-group</v-icon>
                <span>{{ $t('gpms.projects.teamCapacity') }}</span>
              </div>
              <span class="text-caption font-weight-black text-primary">
                {{ p.min_team_size || 2 }} - {{ p.max_team_size || 5 }} {{ $t('gpms.common.studentsUnit') }}
              </span>
            </div>
          </v-card-text>

          <v-divider></v-divider>

          <!-- Card Actions Footer -->
          <div class="pa-3 bg-surface d-flex align-center justify-space-between flex-wrap ga-1">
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

            <div class="d-flex align-center ga-1">
              <v-btn
                v-if="p.is_published && (isStudentUser || isCentralUser)"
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
                :title="$t('gpms.projects.centralApproveTitle')"
                @click="openReviewDialog(p)"
              ></v-btn>

              <v-btn
                v-if="isCentralUser && p.is_published"
                color="warning"
                variant="text"
                size="small"
                icon="mdi-eye-off"
                :title="$t('gpms.projects.unpublishTitle')"
                @click="unpublishProject(p)"
              ></v-btn>

              <v-btn
                v-if="canEditProjects"
                icon="mdi-pencil-outline"
                :aria-label="$t('gpms.common.edit')"
                size="small"
                variant="text"
                color="primary"
                @click="openEditDialog(p)"
              ></v-btn>
            </div>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- TABLE VIEW MODE -->
    <v-card v-else class="rounded-xl border elevation-1 overflow-hidden">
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
            <td class="font-weight-bold font-mono">{{ p.number || ('PRJ-' + p.id) }}</td>
            <td class="font-weight-bold" style="max-width: 280px;">
              <div class="text-truncate">{{ p.title }}</div>
            </td>
            <td class="text-caption">{{ pickLocalized(p, 'track_name', $i18n.locale) || p.track_name }}</td>
            <td>
              <v-chip size="x-small" color="primary" variant="tonal">
                {{ getDifficultyLabel(p.fk_difficulty, p) }}
              </v-chip>
            </td>
            <td>{{ p.min_team_size || 2 }} - {{ p.max_team_size || 5 }} {{ $t('gpms.common.studentsUnit') }}</td>
            <td>
              <GPMSStatusBadge domain="publication" :value="p.publication_status" :label="p.status_label" size="x-small" />
            </td>
            <td class="text-center">
              <v-btn icon="mdi-eye" :aria-label="$t('gpms.common.viewDetails')" size="small" variant="text" color="primary" @click="openDetails(p)"></v-btn>
              <v-btn v-if="canEditProjects" icon="mdi-pencil" :aria-label="$t('gpms.common.edit')" size="small" variant="text" color="primary" @click="openEditDialog(p)"></v-btn>
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <!-- PROJECT DETAILS DIALOG -->
    <v-dialog v-model="detailsDialog" max-width="850" scrollable>
      <v-card v-if="selectedProject" class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-icon class="me-2">mdi-folder-star</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ $t('gpms.projects.detailsHeader', { number: selectedProject.number, rev: selectedProject.current_revision || 1 }) }}
          </v-toolbar-title>
          <v-spacer></v-spacer>
          <v-btn icon="mdi-close" :aria-label="$t('gpms.common.close')" variant="text" @click="detailsDialog = false"></v-btn>
        </v-toolbar>

        <v-card-text class="pa-6">
          <div class="d-flex align-center justify-space-between mb-4">
            <h2 class="text-h6 font-weight-black text-on-surface mb-0">{{ selectedProject.title }}</h2>
            <GPMSStatusBadge domain="publication" :value="selectedProject.publication_status" :label="selectedProject.status_label" />
          </div>

          <GPMSWorkflowTimeline
            domain="publication"
            :current="selectedProject.publication_status"
            class="mb-4"
          />

          <v-row class="mb-4">
            <v-col cols="12" sm="4">
              <v-card variant="tonal" color="primary" class="pa-3 rounded-lg text-center">
                <div class="text-caption">{{ $t('gpms.projects.outputType') }}</div>
                <div class="font-weight-black text-body-2">{{ pickLocalized(selectedProject, 'output_type_name', $i18n.locale) || selectedProject.output_type_name }}</div>
              </v-card>
            </v-col>
            <v-col cols="12" sm="4">
              <v-card variant="tonal" color="primary" class="pa-3 rounded-lg text-center">
                <div class="text-caption">{{ $t('gpms.projects.colCapacity') }}</div>
                <div class="font-weight-black text-body-1">{{ selectedProject.min_team_size }} - {{ selectedProject.max_team_size }} {{ $t('gpms.common.studentsUnit') }}</div>
              </v-card>
            </v-col>
            <v-col cols="12" sm="4">
              <v-card variant="tonal" color="warning" class="pa-3 rounded-lg text-center">
                <div class="text-caption">{{ $t('gpms.projects.trackLabel') }}</div>
                <div class="font-weight-black text-body-2">{{ pickLocalized(selectedProject, 'track_name', $i18n.locale) || selectedProject.track_name }}</div>
              </v-card>
            </v-col>
          </v-row>

          <div class="mb-4">
            <h4 class="text-subtitle-2 font-weight-black text-primary mb-1">{{ $t('gpms.projects.problemHeading') }}</h4>
            <p class="text-body-2 bg-surface-variant pa-3 rounded-lg border text-on-surface-variant">
              {{ selectedProject.problem || $t('gpms.projects.noProblemDetail') }}
            </p>
          </div>

          <div class="mb-4">
            <h4 class="text-subtitle-2 font-weight-black text-primary mb-1">{{ $t('gpms.projects.solutionHeading') }}</h4>
            <p class="text-body-2 bg-surface-variant pa-3 rounded-lg border text-on-surface-variant">
              {{ selectedProject.description || $t('gpms.projects.noExtraDesc') }}
            </p>
          </div>

          <div v-if="projectRevisions.length > 0" class="mt-4">
            <h4 class="text-subtitle-2 font-weight-black text-primary mb-2">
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
                  <v-btn
                    size="x-small"
                    color="success"
                    variant="flat"
                    class="me-1"
                    @click="reviewProjectRevision(rev, true)"
                  >
                    {{ $t('gpms.projects.approveRevisionBtn') }}
                  </v-btn>
                  <v-btn
                    size="x-small"
                    color="error"
                    variant="outlined"
                    @click="reviewProjectRevision(rev, false)"
                  >
                    {{ $t('gpms.projects.rejectBtn') }}
                  </v-btn>
                </template>
              </v-list-item>
            </v-list>
          </div>
        </v-card-text>

        <v-divider></v-divider>
        <v-card-actions class="pa-4 bg-surface d-flex justify-space-between">
          <div class="d-flex ga-2">
            <v-btn
              v-if="selectedProject.is_published && (isStudentUser || isCentralUser)"
              color="primary"
              variant="flat"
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
              prepend-icon="mdi-check-decagram"
              class="font-weight-bold px-4"
              @click="openReviewDialog(selectedProject); detailsDialog = false"
            >
              {{ $t('gpms.projects.reviewPublishBtn') }}
            </v-btn>
          </div>
          <v-btn variant="plain" @click="detailsDialog = false">{{ $t('gpms.common.close') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- CENTRAL PUBLICATION REVIEW DIALOG -->
    <v-dialog v-model="reviewDialog" max-width="550">
      <v-card v-if="selectedProject" class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-icon class="me-2">mdi-check-decagram</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ $t('gpms.projects.centralReviewDialogTitle', { number: selectedProject.number }) }}
          </v-toolbar-title>
        </v-toolbar>
        <v-card-text class="pa-6">
          <v-select
            v-model="reviewDecision"
            :items="reviewDecisionOptions"
            item-title="title"
            item-value="value"
            :label="$t('gpms.projects.centralDecisionLabel')"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          ></v-select>
          <v-textarea
            v-model="reviewReason"
            :label="$t('gpms.projects.decisionReasonLabel')"
            variant="outlined"
            density="compact"
            rows="3"
            rounded="lg"
          ></v-textarea>
        </v-card-text>
        <v-divider></v-divider>
        <v-card-actions class="pa-4 d-flex justify-end ga-2">
          <v-btn variant="plain" @click="reviewDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn color="primary" variant="flat" class="font-weight-bold px-6" :loading="saving" @click="submitCentralReview">
            {{ $t('gpms.projects.confirmCentralDecision') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- CREATE / EDIT DIALOG -->
    <v-dialog v-model="formDialog" max-width="720" persistent>
      <v-card class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-icon class="me-2">{{ isEditing ? 'mdi-pencil' : 'mdi-plus' }}</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ isEditing ? $t('gpms.projects.editDialogTitle') : $t('gpms.projects.createDialogTitle') }}
          </v-toolbar-title>
          <v-spacer></v-spacer>
          <v-btn icon="mdi-close" :aria-label="$t('gpms.common.close')" variant="text" @click="formDialog = false"></v-btn>
        </v-toolbar>

        <v-card-text class="pa-6">
          <v-alert
            v-if="!isEditing"
            type="info"
            variant="tonal"
            density="compact"
            class="mb-4 text-caption"
          >
            {{ $t('gpms.projects.draftNotice') }}
          </v-alert>

          <v-form ref="projectForm" @submit.prevent="saveProject">
            <v-text-field
              v-model="formData.title"
              :label="$t('gpms.projects.projectTitleLabel')"
              variant="outlined"
              density="compact"
              class="mb-3"
              rounded="lg"
            ></v-text-field>

            <v-row dense>
              <v-col cols="12" sm="6">
                <v-select
                  v-model="formData.fk_output_type"
                  :items="outputTypeOptions"
                  :item-title="(item) => pickLocalized(item, 'name', $i18n.locale)"
                  item-value="id"
                  :label="$t('gpms.projects.outputTypeRequired')"
                  variant="outlined"
                  density="compact"
                  class="mb-3"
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
                  variant="outlined"
                  density="compact"
                  class="mb-3"
                  rounded="lg"
                ></v-select>
              </v-col>
            </v-row>

            <v-row dense>
              <v-col cols="12" sm="4">
                <v-select
                  v-model="formData.fk_difficulty"
                  :items="difficultyOptions"
                  :item-title="(item) => pickLocalized(item, 'name', $i18n.locale)"
                  item-value="id"
                  :label="$t('gpms.projects.difficultyRequired')"
                  variant="outlined"
                  density="compact"
                  class="mb-3"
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
                  variant="outlined"
                  density="compact"
                  class="mb-3"
                  rounded="lg"
                ></v-select>
              </v-col>
              <v-col cols="6" sm="2">
                <v-text-field
                  v-model.number="formData.min_team_size"
                  :label="$t('gpms.projects.minSizeLabel')"
                  type="number"
                  min="1"
                  variant="outlined"
                  density="compact"
                  class="mb-3"
                  rounded="lg"
                ></v-text-field>
              </v-col>
              <v-col cols="6" sm="2">
                <v-text-field
                  v-model.number="formData.max_team_size"
                  :label="$t('gpms.projects.maxSizeLabel')"
                  type="number"
                  min="1"
                  variant="outlined"
                  density="compact"
                  class="mb-3"
                  rounded="lg"
                ></v-text-field>
              </v-col>
            </v-row>

            <v-textarea
              v-model="formData.problem"
              :label="$t('gpms.projects.problemInputLabel')"
              variant="outlined"
              density="compact"
              rows="2"
              class="mb-3"
              rounded="lg"
            ></v-textarea>

            <v-textarea
              v-model="formData.description"
              :label="$t('gpms.projects.descriptionInputLabel')"
              variant="outlined"
              density="compact"
              rows="3"
              class="mb-3"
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
              class="mb-2"
              rounded="lg"
            ></v-combobox>
          </v-form>
        </v-card-text>

        <v-divider></v-divider>
        <v-card-actions class="pa-4 bg-surface d-flex justify-end ga-2">
          <v-btn variant="plain" @click="formDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn color="primary" variant="flat" class="font-weight-bold px-6" :loading="saving" @click="saveProject">
            {{ isEditing ? $t('gpms.common.saveChanges') : $t('gpms.projects.saveAsDraft') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- ADMIN CREATE TEAM ON BEHALF OF STUDENT DIALOG -->
    <v-dialog v-model="teamStudentDialog" max-width="520">
      <v-card v-if="teamDialogProject" class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-icon class="me-2">mdi-account-multiple-plus</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ $t('gpms.projects.teamForStudentTitle') }}
          </v-toolbar-title>
          <v-spacer></v-spacer>
          <v-btn icon="mdi-close" :aria-label="$t('gpms.common.close')" variant="text" @click="teamStudentDialog = false"></v-btn>
        </v-toolbar>

        <v-card-text class="pa-6">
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
        </v-card-text>

        <v-divider></v-divider>
        <v-card-actions class="pa-4 bg-surface d-flex justify-end ga-2">
          <v-btn variant="plain" @click="teamStudentDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn
            color="primary"
            variant="flat"
            class="font-weight-bold px-6"
            :disabled="!selectedStudentForTeam"
            :loading="actionLoadingId === teamDialogProject.id"
            @click="confirmCreateTeamForStudent"
          >
            {{ $t('gpms.projects.createTeamBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- NOTIFICATION SNACKBAR -->
    <v-snackbar v-model="snackbar.show" :color="snackbar.color" timeout="3500" location="bottom start">
      {{ snackbar.text }}
      <template v-slot:actions>
        <v-btn icon="mdi-close" :aria-label="$t('gpms.common.close')" variant="text" @click="snackbar.show = false"></v-btn>
      </template>
    </v-snackbar>
  </div>
</template>

<script>
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import GPMSWorkflowTimeline from "@/components/gpms/GPMSWorkflowTimeline.vue";
import { getStatusMeta } from "@/utils/gpmsStatus";
import { pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  components: { GPMSPageHeader, GPMSStatusBadge, GPMSWorkflowTimeline },
  name: "SuggestedProjectsView",
  data() {
    return {
      viewMode: "cards",
      loading: false,
      saving: false,
      actionLoadingId: null,
      projects: [],
      outputTypeOptions: [],
      trackOptions: [],
      difficultyOptions: [],
      sectorOptions: [],
      studentsOptions: [],
      userRoles: [],
      isCentralUser: false,
      isStudentUser: false,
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
      formData: {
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
      },
      snackbar: { show: false, text: "", color: "success" },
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
    async fetchAllData() {
      this.loading = true;
      try {
        const [projRes, otRes, trRes, dfRes, scRes, lookRes] = await Promise.all([
          shared.api.get("gpms/suggested-project/"),
          shared.api.get("gpms/output-type/"),
          shared.api.get("gpms/project-track/"),
          shared.api.get("gpms/difficulty-level/"),
          shared.api.get("gpms/target-sector/"),
          shared.api.get("gpms/ums-lookups/").catch(() => null),
        ]);
        this.projects = this.extractList(projRes);
        this.outputTypeOptions = this.extractList(otRes);
        this.trackOptions = this.extractList(trRes);
        this.difficultyOptions = this.extractList(dfRes);
        this.sectorOptions = this.extractList(scRes);

        const lookData = lookRes?.data?.data || {};
        this.studentsOptions = Array.isArray(lookData.students) ? lookData.students : [];
        const uCtx = lookData.current_user;
        if (uCtx) {
          this.userRoles = uCtx.roles || [];
          this.isCentralUser = !!uCtx.is_central;
          this.isStudentUser = !!uCtx.student_profile;
        }
      } catch (err) {
        console.error("Error fetching projects data", err);
        this.showToast(this.$t("gpms.common.fetchError"), "error");
      } finally {
        this.loading = false;
      }
    },
    async openDetails(project) {
      this.selectedProject = project;
      this.projectRevisions = [];
      this.detailsDialog = true;
      try {
        const res = await shared.api.get(`gpms/suggested-project/${project.id}/revisions/`);
        this.projectRevisions = this.extractList(res);
      } catch (e) {
        this.projectRevisions = [];
      }
    },
    openCreateDialog() {
      this.isEditing = false;
      this.formData = {
        id: null,
        title: "",
        fk_output_type: this.outputTypeOptions[0]?.id || null,
        fk_track: this.trackOptions[0]?.id || null,
        fk_difficulty: this.difficultyOptions[0]?.id || null,
        fk_sector: this.sectorOptions[0]?.id || null,
        min_team_size: 2,
        max_team_size: 4,
        problem: "",
        description: "",
        suggested_tech: [],
      };
      this.formDialog = true;
    },
    openEditDialog(project) {
      this.isEditing = true;
      this.formData = {
        id: project.id,
        title: project.title,
        fk_output_type: project.fk_output_type,
        fk_track: project.fk_track,
        fk_difficulty: project.fk_difficulty,
        fk_sector: project.fk_sector,
        min_team_size: project.min_team_size || 2,
        max_team_size: project.max_team_size || 4,
        problem: project.problem || "",
        description: project.description || "",
        suggested_tech: Array.isArray(project.suggested_tech) ? [...project.suggested_tech] : [],
      };
      this.formDialog = true;
    },
    async saveProject() {
      if (!this.formData.title || !this.formData.fk_output_type || !this.formData.fk_track) {
        this.showToast(this.$t("gpms.projects.validationRequiredFields"), "warning");
        return;
      }
      if (this.formData.min_team_size > this.formData.max_team_size) {
        this.showToast(this.$t("gpms.projects.validationTeamSize"), "warning");
        return;
      }
      this.saving = true;
      try {
        const payload = {
          ...this.formData,
          problem: this.formData.problem || this.formData.description || this.formData.title,
          description: this.formData.description || this.formData.problem || this.formData.title,
        };
        if (this.isEditing) {
          await shared.api.patch(`gpms/suggested-project/${this.formData.id}/`, payload);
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
      this.reviewReason = this.$t("gpms.projects.defaultReviewReason");
      this.reviewDialog = true;
    },
    async submitCentralReview() {
      if (!this.selectedProject) return;
      this.saving = true;
      try {
        await shared.api.post(`gpms/suggested-project/${this.selectedProject.id}/review-publication/`, {
          decision: this.reviewDecision,
          reason: this.reviewReason,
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
    async unpublishProject(project) {
      try {
        await shared.api.patch(`gpms/suggested-project/${project.id}/unpublish/`, {
          reason: this.$t("gpms.projects.unpublishedSuccess"),
        });
        this.showToast(this.$t("gpms.projects.unpublishedSuccess"), "info");
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.projects.unpublishError");
        this.showToast(msg, "error");
      }
    },
    async reviewProjectRevision(rev, approve) {
      try {
        await shared.api.post(`gpms/suggested-project/${this.selectedProject.id}/review-revision/`, {
          revision_id: rev.id,
          approve,
          reason: approve ? this.$t("gpms.projects.approveRevisionBtn") : this.$t("gpms.projects.rejectBtn"),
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
      if (proj) return pickLocalized(proj, "difficulty_name", this.$i18n.locale) || proj.difficulty_name || this.$t("gpms.common.general");
      return this.$t("gpms.common.general");
    },
    getStatusLabel(status) {
      return getStatusMeta("publication", Number(status), this.$t).label;
    },
    getStatusColor(status) {
      return getStatusMeta("publication", Number(status)).color;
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
.project-card {
  transition: all 0.2s ease-in-out;
  }

.project-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 24px -8px rgba(0, 0, 0, 0.12) !important;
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
  line-height: 1.4;
  height: 2.8em;
}

.font-mono {
  font-family: monospace;
}
</style>
