<template>
  <div class="grading-evaluation-view gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.grading.title')"
      :description="roleResolved ? (isStudentUser ? $t('gpms.grading.studentDescription') : $t('gpms.grading.description')) : ''"
      icon="mdi-medal-outline"
      show-refresh
      :loading="loading"
      @refresh="fetchAllData"
    >
      <template #actions>
        <v-btn
          v-if="roleResolved && !isStudentUser && activeTab === 'grades'"
          variant="tonal"
          color="secondary"
          prepend-icon="mdi-printer-outline"
          rounded="lg"
          size="small"
          class="font-weight-bold gpms-no-print"
          @click="printGradeSheet"
        >
          {{ $t('gpms.grading.printBtn') }}
        </v-btn>
        <v-btn
          v-if="roleResolved && canGrade && activeTab === 'grades'"
          color="primary"
          variant="flat"
          prepend-icon="mdi-plus"
          rounded="lg"
          size="small"
          class="font-weight-bold gpms-no-print"
          @click="openCreateTeamGradeDialog"
        >
          {{ $t('gpms.grading.createTeamGradeBtn') }}
        </v-btn>
        <v-btn
          v-if="roleResolved && canManageSchemes && activeTab === 'schemes'"
          color="primary"
          variant="flat"
          prepend-icon="mdi-scale-balance"
          rounded="lg"
          size="small"
          class="font-weight-bold gpms-no-print"
          @click="openSchemeDialog()"
        >
          {{ $t('gpms.grading.createSchemeBtn') }}
        </v-btn>
      </template>

      <v-tabs
        v-if="roleResolved && !isStudentUser"
        v-model="activeTab"
        color="primary"
        align-tabs="start"
        show-arrows
        density="comfortable"
        class="gpms-no-print"
      >
        <v-tab value="grades" class="font-weight-bold">
          <v-icon start size="18">mdi-clipboard-check-outline</v-icon>
          {{ $t('gpms.grading.teamGradesTab') }}
          <v-chip size="x-small" color="primary" variant="tonal" label class="ms-2 font-weight-bold">
            {{ teamGrades.length }}
          </v-chip>
        </v-tab>
        <v-tab v-if="canViewSchemes" value="schemes" class="font-weight-bold">
          <v-icon start size="18">mdi-scale-balance</v-icon>
          {{ $t('gpms.grading.schemesTab') }}
          <v-chip size="x-small" color="primary" variant="tonal" label class="ms-2 font-weight-bold">
            {{ schemes.length }}
          </v-chip>
        </v-tab>
      </v-tabs>
    </GPMSPageHeader>

    <GPMSErrorState
      v-if="loadError"
      :title="$t('gpms.grading.fetchError')"
      :loading="loading"
      @retry="fetchAllData"
    />

    <v-row v-else-if="loading && teamGrades.length === 0 && studentGrades.length === 0 && schemes.length === 0">
      <v-col v-for="i in 2" :key="i" cols="12">
        <v-skeleton-loader type="article, actions" class="rounded-lg border" />
      </v-col>
    </v-row>

    <!-- STUDENT VIEW (R07): RATIFIED INDIVIDUAL GRADE CARD -->
    <template v-else-if="isStudentUser">
      <v-card v-if="studentGrades.length === 0" class="gpms-card pa-10 text-center" elevation="0">
        <v-avatar color="surface-variant" size="72" class="mb-3">
          <v-icon size="36" color="primary">mdi-certificate-outline</v-icon>
        </v-avatar>
        <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.grading.studentPendingTitle') }}</h3>
        <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.grading.studentPendingSubtitle') }}</p>
      </v-card>

      <v-row v-else>
        <v-col v-for="sg in studentGrades" :key="sg.id" cols="12" md="8" class="mx-auto">
          <v-card class="gpms-card overflow-hidden" elevation="0">
            <div class="pa-5 gpms-card-top">
              <div class="gpms-card-header">
                <div>
                  <v-chip size="small" variant="flat" label class="gpms-id-chip mb-2">
                    {{ $t('gpms.grading.teamChip', { id: sg.team_id }) }}
                  </v-chip>
                  <h2 class="text-h6 font-weight-bold text-on-surface mb-1">{{ sg.project_title }}</h2>
                  <div class="text-caption text-medium-emphasis">
                    {{ sg.student_name }} · <span class="gpms-ltr-token">{{ sg.academic_no }}</span>
                  </div>
                </div>
                <v-chip
                  size="large"
                  :color="sg.is_passed ? 'success' : 'error'"
                  variant="tonal"
                  label
                  class="font-weight-black"
                >
                  {{ sg.letter_grade || '—' }} ({{ formatScore(sg.final_score) }} / 100)
                </v-chip>
              </div>
            </div>

            <v-card-text class="pa-5">
              <v-row dense class="mb-4">
                <v-col cols="6" sm="3">
                  <div class="gpms-inner-panel text-center">
                    <div class="text-caption text-medium-emphasis mb-1">{{ $t('gpms.grading.supervisorScore') }}</div>
                    <p class="gpms-kpi-value text-primary">{{ formatScore(sg.supervisor_score) }}</p>
                  </div>
                </v-col>
                <v-col cols="6" sm="3">
                  <div class="gpms-inner-panel text-center">
                    <div class="text-caption text-medium-emphasis mb-1">{{ $t('gpms.grading.midtermScore') }}</div>
                    <p class="gpms-kpi-value text-info">{{ formatScore(sg.midterm_score) }}</p>
                  </div>
                </v-col>
                <v-col cols="6" sm="3">
                  <div class="gpms-inner-panel text-center">
                    <div class="text-caption text-medium-emphasis mb-1">{{ $t('gpms.grading.defenseScore') }}</div>
                    <p class="gpms-kpi-value text-primary">{{ formatScore(sg.defense_score) }}</p>
                  </div>
                </v-col>
                <v-col cols="6" sm="3">
                  <div class="gpms-inner-panel text-center">
                    <div class="text-caption text-medium-emphasis mb-1">{{ $t('gpms.grading.adjustmentScore') }}</div>
                    <p class="gpms-kpi-value text-secondary">{{ formatSigned(sg.individual_adjustment) }}</p>
                  </div>
                </v-col>
              </v-row>

              <div class="gpms-meta-row">
                <span class="gpms-meta-row__label">{{ $t('gpms.grading.schemeLabel') }}</span>
                <span class="gpms-meta-row__value">{{ sg.scheme_name || $t('gpms.common.unspecified') }}</span>
              </div>
              <div class="gpms-meta-row">
                <span class="gpms-meta-row__label">{{ $t('gpms.grading.resultLabel') }}</span>
                <span class="gpms-meta-row__value" :class="sg.is_passed ? 'text-success' : 'text-error'">
                  {{ sg.is_passed ? $t('gpms.grading.passedLabel') : $t('gpms.grading.failedLabel') }}
                </span>
              </div>
              <div v-if="sg.notes" class="gpms-inner-panel mt-3 text-body-2">
                {{ sg.notes }}
              </div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </template>

    <!-- STAFF TAB 1: TEAM & INDIVIDUAL GRADES -->
    <template v-else-if="activeTab === 'grades'">
      <v-card v-if="teamGrades.length === 0" class="gpms-card pa-10 text-center" elevation="0">
        <v-avatar color="surface-variant" size="72" class="mb-3">
          <v-icon size="36" color="primary">mdi-clipboard-check-outline</v-icon>
        </v-avatar>
        <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.grading.emptyGradesTitle') }}</h3>
        <p class="text-body-2 text-medium-emphasis mb-4">{{ $t('gpms.grading.emptyGradesSubtitle') }}</p>
        <v-btn
          v-if="canGrade"
          color="primary"
          variant="flat"
          prepend-icon="mdi-plus"
          rounded="lg"
          class="font-weight-bold"
          @click="openCreateTeamGradeDialog"
        >
          {{ $t('gpms.grading.createTeamGradeBtn') }}
        </v-btn>
      </v-card>

      <div v-else class="d-flex flex-column ga-4">
        <v-card v-for="record in teamGrades" :key="record.id" class="gpms-card overflow-hidden" elevation="0">
          <div class="pa-4 gpms-card-top">
            <div class="gpms-card-header">
              <div class="gpms-card-header__start">
                <v-chip size="small" variant="flat" label class="gpms-id-chip">
                  {{ $t('gpms.grading.teamChip', { id: record.fk_team }) }}
                </v-chip>
                <span class="text-subtitle-1 font-weight-bold text-on-surface">
                  {{ record.project_title || record.team_label }}
                </span>
              </div>
              <div class="d-flex align-center flex-wrap ga-2">
                <v-chip size="small" color="info" variant="tonal" label class="font-weight-bold">
                  {{ record.scheme_name }}
                </v-chip>
                <v-chip
                  size="small"
                  :color="getRatificationMeta(record.status).color"
                  variant="tonal"
                  label
                  class="font-weight-bold"
                >
                  <v-icon start size="15">{{ getRatificationMeta(record.status).icon }}</v-icon>
                  {{ getRatificationMeta(record.status).label }}
                </v-chip>
              </div>
            </div>
            <div class="text-caption text-medium-emphasis mt-2 d-flex flex-wrap ga-3">
              <span>
                {{ $t('gpms.grading.weightsSummary', {
                  sup: record.scheme_weights?.supervisor_weight ?? 30,
                  mid: record.scheme_weights?.midterm_weight ?? 20,
                  def: record.scheme_weights?.defense_weight ?? 50,
                  pass: record.scheme_weights?.passing_score ?? 60,
                }) }}
              </span>
              <span v-if="record.ratified_by_name" class="text-success font-weight-bold">
                <v-icon size="14" class="me-1">mdi-lock-check-outline</v-icon>
                {{ $t('gpms.grading.ratifiedByLabel', { name: record.ratified_by_name, date: formatStandardDate(record.ratified_at) }) }}
              </span>
            </div>
          </div>

          <v-card-text class="pa-4">
            <!-- Team-level Base Scores -->
            <v-row dense align="center" class="mb-4">
              <v-col cols="12" sm="6" md="3">
                <v-text-field
                  v-model="drafts[record.id].supervisor_score"
                  :label="$t('gpms.grading.teamSupervisorScore')"
                  type="number"
                  min="0"
                  max="100"
                  step="0.5"
                  variant="outlined"
                  density="compact"
                  hide-details
                  rounded="lg"
                  :readonly="isLocked(record) || !canGrade"
                  :disabled="isLocked(record)"
                />
              </v-col>
              <v-col cols="12" sm="6" md="3">
                <v-text-field
                  v-model="drafts[record.id].midterm_score"
                  :label="$t('gpms.grading.teamMidtermScore')"
                  type="number"
                  min="0"
                  max="100"
                  step="0.5"
                  variant="outlined"
                  density="compact"
                  hide-details
                  rounded="lg"
                  :readonly="isLocked(record) || !canGrade"
                  :disabled="isLocked(record)"
                />
              </v-col>
              <v-col cols="12" sm="6" md="3">
                <v-text-field
                  v-model="drafts[record.id].defense_score"
                  :label="$t('gpms.grading.teamDefenseScore')"
                  type="number"
                  min="0"
                  max="100"
                  step="0.5"
                  variant="outlined"
                  density="compact"
                  hide-details
                  rounded="lg"
                  :readonly="isLocked(record) || !canGrade"
                  :disabled="isLocked(record)"
                />
              </v-col>
              <v-col cols="12" sm="6" md="3">
                <div class="gpms-inner-panel d-flex align-center justify-space-between py-2 px-3">
                  <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.grading.weightedTotal') }}</span>
                  <span class="text-subtitle-1 font-weight-black text-primary gpms-ltr-token">
                    {{ computeTeamWeightedPreview(record) }}%
                  </span>
                </div>
              </v-col>
            </v-row>

            <!-- Per-student Editable Table -->
            <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-2">
              <span class="gpms-section-heading">
                <v-icon size="18">mdi-account-school-outline</v-icon>
                {{ $t('gpms.grading.studentGradesHeading') }}
              </span>
              <v-btn
                v-if="!isLocked(record) && canGrade"
                variant="tonal"
                color="info"
                size="x-small"
                rounded="lg"
                prepend-icon="mdi-account-sync-outline"
                class="font-weight-bold gpms-no-print"
                :loading="actionLoading"
                @click="initializeStudents(record)"
              >
                {{ $t('gpms.grading.initStudentsBtn') }}
              </v-btn>
            </div>

            <div
              v-if="!(drafts[record.id]?.student_grades || []).length"
              class="gpms-inner-panel text-center text-caption text-medium-emphasis py-4"
            >
              {{ $t('gpms.grading.noStudentsInitialized') }}
            </div>

            <div v-else class="gpms-table-scroll border rounded-lg">
              <v-table density="compact" class="gpms-grading-table">
                <thead>
                  <tr>
                    <th>{{ $t('gpms.grading.colStudent') }}</th>
                    <th class="text-center">{{ $t('gpms.grading.supervisorScore') }}</th>
                    <th class="text-center">{{ $t('gpms.grading.midtermScore') }}</th>
                    <th class="text-center">{{ $t('gpms.grading.defenseScore') }}</th>
                    <th class="text-center">{{ $t('gpms.grading.adjustmentScore') }}</th>
                    <th class="text-center">{{ $t('gpms.grading.finalScore') }}</th>
                    <th class="text-center">{{ $t('gpms.grading.letterGrade') }}</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="sg in drafts[record.id].student_grades" :key="sg.id || sg.fk_student_id">
                    <td>
                      <div class="font-weight-bold text-body-2">{{ sg.student_name }}</div>
                      <div class="text-caption text-medium-emphasis gpms-ltr-token">{{ sg.academic_no }}</div>
                    </td>
                    <td>
                      <v-text-field
                        v-model="sg.supervisor_score"
                        type="number"
                        min="0"
                        max="100"
                        step="0.5"
                        variant="outlined"
                        density="compact"
                        hide-details
                        class="score-input"
                        :placeholder="String(drafts[record.id].supervisor_score ?? '')"
                        :readonly="isLocked(record) || !canGrade"
                        :disabled="isLocked(record)"
                      />
                    </td>
                    <td>
                      <v-text-field
                        v-model="sg.midterm_score"
                        type="number"
                        min="0"
                        max="100"
                        step="0.5"
                        variant="outlined"
                        density="compact"
                        hide-details
                        class="score-input"
                        :placeholder="String(drafts[record.id].midterm_score ?? '')"
                        :readonly="isLocked(record) || !canGrade"
                        :disabled="isLocked(record)"
                      />
                    </td>
                    <td>
                      <v-text-field
                        v-model="sg.defense_score"
                        type="number"
                        min="0"
                        max="100"
                        step="0.5"
                        variant="outlined"
                        density="compact"
                        hide-details
                        class="score-input"
                        :placeholder="String(drafts[record.id].defense_score ?? '')"
                        :readonly="isLocked(record) || !canGrade"
                        :disabled="isLocked(record)"
                      />
                    </td>
                    <td>
                      <v-text-field
                        v-model="sg.individual_adjustment"
                        type="number"
                        min="-100"
                        max="100"
                        step="0.5"
                        variant="outlined"
                        density="compact"
                        hide-details
                        class="score-input"
                        :readonly="isLocked(record) || !canGrade"
                        :disabled="isLocked(record)"
                      />
                    </td>
                    <td class="text-center font-weight-black gpms-ltr-token">
                      {{ computeStudentPreview(record, sg).scoreLabel }}
                    </td>
                    <td class="text-center">
                      <v-chip
                        size="x-small"
                        :color="computeStudentPreview(record, sg).passed ? 'success' : 'error'"
                        variant="tonal"
                        label
                        class="font-weight-black"
                      >
                        {{ computeStudentPreview(record, sg).letter }}
                      </v-chip>
                    </td>
                  </tr>
                </tbody>
              </v-table>
            </div>

            <v-textarea
              v-model="drafts[record.id].notes"
              :label="$t('gpms.grading.notesLabel')"
              variant="outlined"
              density="compact"
              rows="2"
              hide-details
              rounded="lg"
              class="mt-3"
              :readonly="isLocked(record) || !canGrade"
              :disabled="isLocked(record)"
            />
          </v-card-text>

          <v-divider class="gpms-no-print" />
          <div class="pa-3 d-flex align-center justify-space-between flex-wrap ga-2 gpms-no-print">
            <span class="text-caption text-medium-emphasis">
              <v-icon size="14" class="me-1">{{ isLocked(record) ? 'mdi-lock' : 'mdi-lock-open-variant-outline' }}</v-icon>
              {{ isLocked(record) ? $t('gpms.grading.lockedNotice') : $t('gpms.grading.editableNotice') }}
            </span>

            <div class="d-flex align-center flex-wrap ga-2">
              <v-btn
                v-if="!isLocked(record) && canGrade"
                color="primary"
                variant="tonal"
                size="small"
                rounded="lg"
                prepend-icon="mdi-content-save-outline"
                class="font-weight-bold"
                :loading="actionLoading"
                @click="saveTeamScores(record)"
              >
                {{ $t('gpms.grading.saveScoresBtn') }}
              </v-btn>
              <v-btn
                v-if="Number(record.status) === 1 && canGrade"
                color="info"
                variant="flat"
                size="small"
                rounded="lg"
                prepend-icon="mdi-send-check-outline"
                class="font-weight-bold"
                :loading="actionLoading"
                @click="submitForRatification(record)"
              >
                {{ $t('gpms.grading.submitRatificationBtn') }}
              </v-btn>
              <v-btn
                v-if="!isLocked(record) && canRatify"
                color="success"
                variant="flat"
                size="small"
                rounded="lg"
                prepend-icon="mdi-lock-check-outline"
                class="font-weight-bold"
                :loading="actionLoading"
                @click="confirmRatifyAndLock(record)"
              >
                {{ $t('gpms.grading.ratifyLockBtn') }}
              </v-btn>
            </div>
          </div>
        </v-card>
      </div>
    </template>

    <!-- STAFF TAB 2: GRADING SCHEMES -->
    <template v-else>
      <v-card v-if="schemes.length === 0" class="gpms-card pa-10 text-center" elevation="0">
        <v-avatar color="surface-variant" size="72" class="mb-3">
          <v-icon size="36" color="primary">mdi-scale-balance</v-icon>
        </v-avatar>
        <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.grading.emptySchemesTitle') }}</h3>
        <p class="text-body-2 text-medium-emphasis mb-4">{{ $t('gpms.grading.emptySchemesSubtitle') }}</p>
        <v-btn
          v-if="canManageSchemes"
          color="primary"
          variant="flat"
          prepend-icon="mdi-plus"
          rounded="lg"
          class="font-weight-bold"
          @click="openSchemeDialog()"
        >
          {{ $t('gpms.grading.createSchemeBtn') }}
        </v-btn>
      </v-card>

      <v-row v-else>
        <v-col v-for="scheme in schemes" :key="scheme.id" cols="12" md="6">
          <v-card class="gpms-card h-100 d-flex flex-column overflow-hidden" elevation="0">
            <div class="pa-4 pb-3 gpms-card-top">
              <div class="gpms-card-header">
                <h3 class="text-subtitle-1 font-weight-bold text-on-surface mb-0">
                  {{ pickLocalized(scheme, 'name', $i18n.locale) }}
                </h3>
                <v-chip size="small" :color="scheme.is_active ? 'success' : 'secondary'" variant="tonal" label class="font-weight-bold">
                  {{ scheme.is_active ? $t('gpms.grading.activeBadge') : $t('gpms.grading.inactiveBadge') }}
                </v-chip>
              </div>
              <div class="text-caption text-medium-emphasis mt-1">
                {{ scheme.branch_name }} · {{ scheme.output_type_name }}
              </div>
            </div>
            <v-card-text class="pa-4 flex-grow-1">
              <div class="gpms-meta-row">
                <span class="gpms-meta-row__label">{{ $t('gpms.grading.supervisorWeight') }}</span>
                <span class="gpms-meta-row__value gpms-ltr-token">{{ scheme.supervisor_weight }}%</span>
              </div>
              <div class="gpms-meta-row">
                <span class="gpms-meta-row__label">{{ $t('gpms.grading.midtermWeight') }}</span>
                <span class="gpms-meta-row__value gpms-ltr-token">{{ scheme.midterm_weight }}%</span>
              </div>
              <div class="gpms-meta-row">
                <span class="gpms-meta-row__label">{{ $t('gpms.grading.defenseWeight') }}</span>
                <span class="gpms-meta-row__value gpms-ltr-token">{{ scheme.defense_weight }}%</span>
              </div>
              <div class="gpms-meta-row">
                <span class="gpms-meta-row__label">{{ $t('gpms.grading.passingScore') }}</span>
                <span class="gpms-meta-row__value text-success gpms-ltr-token">{{ scheme.passing_score }}%</span>
              </div>
            </v-card-text>
            <template v-if="canManageSchemes">
              <v-divider />
              <div class="pa-3 d-flex justify-end ga-2">
                <v-btn
                  size="small"
                  variant="tonal"
                  color="primary"
                  prepend-icon="mdi-pencil-outline"
                  rounded="lg"
                  @click="openSchemeDialog(scheme)"
                >
                  {{ $t('gpms.common.edit') }}
                </v-btn>
              </div>
            </template>
          </v-card>
        </v-col>
      </v-row>
    </template>

    <!-- DIALOG: CREATE TEAM GRADE RECORD -->
    <custom-dialog
      v-model="createGradeDialog"
      :title="$t('gpms.grading.createTeamGradeDialogTitle')"
      width="560"
      height="auto"
    >
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">
        {{ dialogError }}
      </v-alert>
      <v-select
        v-model="teamGradeForm.fk_team"
        :items="teamsWithoutGrade"
        item-title="displayLabel"
        item-value="id"
        :label="$t('gpms.grading.selectTeamLabel')"
        :no-data-text="$t('gpms.grading.noAvailableTeams')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-select
        v-model="teamGradeForm.fk_scheme"
        :items="activeSchemes"
        :item-title="(s) => pickLocalized(s, 'name', $i18n.locale)"
        item-value="id"
        :label="$t('gpms.grading.schemeLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-textarea
        v-model="teamGradeForm.notes"
        :label="$t('gpms.grading.notesLabel')"
        variant="outlined"
        density="compact"
        rows="2"
        rounded="lg"
      />
      <template #actions>
        <v-btn variant="text" @click="createGradeDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitCreateTeamGrade">
          {{ $t('gpms.common.save') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- DIALOG: CREATE / EDIT GRADING SCHEME WITH LIVE 100% WEIGHT INDICATOR -->
    <custom-dialog
      v-model="schemeDialog"
      :title="editingSchemeId ? $t('gpms.grading.editSchemeDialogTitle') : $t('gpms.grading.createSchemeDialogTitle')"
      width="600"
      height="auto"
    >
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">
        {{ dialogError }}
      </v-alert>

      <v-row dense>
        <v-col cols="12" sm="6">
          <v-text-field
            v-model="schemeForm.name_ar"
            :label="$t('gpms.grading.schemeNameAr')"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
        <v-col cols="12" sm="6">
          <v-text-field
            v-model="schemeForm.name_en"
            :label="$t('gpms.grading.schemeNameEn')"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
      </v-row>

      <v-row dense>
        <v-col cols="12" sm="4">
          <v-text-field
            v-model.number="schemeForm.supervisor_weight"
            :label="$t('gpms.grading.supervisorWeight')"
            type="number"
            min="0"
            max="100"
            suffix="%"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
        <v-col cols="12" sm="4">
          <v-text-field
            v-model.number="schemeForm.midterm_weight"
            :label="$t('gpms.grading.midtermWeight')"
            type="number"
            min="0"
            max="100"
            suffix="%"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
        <v-col cols="12" sm="4">
          <v-text-field
            v-model.number="schemeForm.defense_weight"
            :label="$t('gpms.grading.defenseWeight')"
            type="number"
            min="0"
            max="100"
            suffix="%"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
      </v-row>

      <!-- Live 100% Weight Indicator -->
      <div class="gpms-inner-panel mb-3">
        <div class="d-flex align-center justify-space-between mb-1">
          <span class="text-caption font-weight-bold">{{ $t('gpms.grading.totalWeightLabel') }}</span>
          <v-chip
            size="small"
            :color="isSchemeWeightValid ? 'success' : 'error'"
            variant="tonal"
            label
            class="font-weight-black gpms-ltr-token"
          >
            {{ schemeWeightTotal.toFixed(2) }}% / 100.00%
          </v-chip>
        </div>
        <div class="gpms-progress-wrap">
          <v-progress-linear
            :model-value="Math.min(schemeWeightTotal, 100)"
            :color="isSchemeWeightValid ? 'success' : 'error'"
            bg-color="surface-variant"
            height="8"
            rounded
          />
        </div>
        <div v-if="!isSchemeWeightValid" class="text-caption text-error mt-1">
          {{ $t('gpms.grading.weightMustEqual100') }}
        </div>
      </div>

      <v-row dense align="center">
        <v-col cols="12" sm="6">
          <v-text-field
            v-model.number="schemeForm.passing_score"
            :label="$t('gpms.grading.passingScore')"
            type="number"
            min="0"
            max="100"
            suffix="%"
            variant="outlined"
            density="compact"
            rounded="lg"
          />
        </v-col>
        <v-col cols="12" sm="6">
          <v-switch
            v-model="schemeForm.is_active"
            :label="$t('gpms.grading.isActiveLabel')"
            color="success"
            hide-details
            inset
          />
        </v-col>
      </v-row>

      <template #actions>
        <v-btn variant="text" @click="schemeDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn
          color="primary"
          variant="flat"
          rounded="lg"
          class="font-weight-bold px-6"
          :disabled="!isSchemeWeightValid"
          :loading="actionLoading"
          @click="submitScheme"
        >
          {{ $t('gpms.common.save') }}
        </v-btn>
      </template>
    </custom-dialog>

    <ConfirmDialog
      v-model="confirmDialog"
      :type="confirmConfig.type"
      :title="confirmConfig.title"
      :message="confirmConfig.message"
      :confirmBtn="executeConfirmedAction"
    />
  </div>
</template>

<script>
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import { formatStandardDate, notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  name: "GradingEvaluationView",
  components: { GPMSErrorState, GPMSPageHeader },
  data() {
    return {
      loading: false,
      loadError: false,
      actionLoading: false,
      activeTab: "grades",
      teamGrades: [],
      studentGrades: [],
      schemes: [],
      teams: [],
      drafts: {},
      roleCodes: [],
      roleResolved: false,
      isStudentUser: false,
      dialogError: "",
      createGradeDialog: false,
      teamGradeForm: { fk_team: null, fk_scheme: null, notes: "" },
      schemeDialog: false,
      editingSchemeId: null,
      schemeForm: {
        name_ar: "",
        name_en: "",
        supervisor_weight: 30,
        midterm_weight: 20,
        defense_weight: 50,
        passing_score: 60,
        is_active: true,
      },
      confirmDialog: false,
      confirmConfig: { type: "warning", title: "", message: "", action: null },
    };
  },
  computed: {
    canGrade() {
      if (this.isStudentUser) return false;
      const allowed = ["R01", "R02", "R04", "R05", "R06"];
      if (this.roleCodes.some((r) => allowed.includes(r))) return true;
      const authStore = shared.useAuthStore?.();
      return !!(authStore?.isSuperUser || authStore?.checkPermission?.("edit", "gpms-grading"));
    },
    canRatify() {
      if (this.isStudentUser) return false;
      const allowed = ["R01", "R02", "R04", "R05"];
      if (this.roleCodes.some((r) => allowed.includes(r))) return true;
      return !!shared.useAuthStore?.()?.isSuperUser;
    },
    canManageSchemes() {
      if (this.isStudentUser) return false;
      const allowed = ["R01", "R02", "R04"];
      if (this.roleCodes.some((r) => allowed.includes(r))) return true;
      return !!shared.useAuthStore?.()?.isSuperUser;
    },
    canViewSchemes() {
      return !this.isStudentUser;
    },
    activeSchemes() {
      return (this.schemes || []).filter((s) => s.is_active);
    },
    teamsWithoutGrade() {
      const gradedIds = new Set((this.teamGrades || []).map((g) => Number(g.fk_team)));
      return (this.teams || [])
        .filter((t) => [4, 5, 6].includes(Number(t.status)) && !gradedIds.has(Number(t.id)))
        .map((t) => ({ ...t, displayLabel: `#${t.id} — ${t.project_title || ""}` }));
    },
    schemeWeightTotal() {
      const s = Number(this.schemeForm.supervisor_weight) || 0;
      const m = Number(this.schemeForm.midterm_weight) || 0;
      const d = Number(this.schemeForm.defense_weight) || 0;
      return Math.round((s + m + d) * 100) / 100;
    },
    isSchemeWeightValid() {
      return Math.abs(this.schemeWeightTotal - 100) < 0.001;
    },
  },
  mounted() {
    this.fetchAllData();
  },
  methods: {
    pickLocalized,
    formatStandardDate,
    isLocked(record) {
      return Number(record?.status) === 3;
    },
    formatScore(val) {
      if (val === null || val === undefined || val === "") return "—";
      const n = Number(val);
      return Number.isFinite(n) ? n.toFixed(2) : "—";
    },
    formatSigned(val) {
      const n = Number(val) || 0;
      return n > 0 ? `+${n.toFixed(2)}` : n.toFixed(2);
    },
    computeLetter(score) {
      if (score === null || score === undefined || !Number.isFinite(score)) return "—";
      if (score >= 95) return "A+";
      if (score >= 90) return "A";
      if (score >= 85) return "B+";
      if (score >= 80) return "B";
      if (score >= 75) return "C+";
      if (score >= 70) return "C";
      if (score >= 65) return "D+";
      if (score >= 60) return "D";
      return "F";
    },
    computeTeamWeightedPreview(record) {
      const d = this.drafts[record.id];
      if (!d) return this.formatScore(record.weighted_total);
      const w = record.scheme_weights || { supervisor_weight: 30, midterm_weight: 20, defense_weight: 50 };
      const sup = Number(d.supervisor_score) || 0;
      const mid = Number(d.midterm_score) || 0;
      const def = Number(d.defense_score) || 0;
      const total = (sup * w.supervisor_weight + mid * w.midterm_weight + def * w.defense_weight) / 100;
      return Math.max(0, Math.min(100, total)).toFixed(2);
    },
    computeStudentPreview(record, sg) {
      const d = this.drafts[record.id] || {};
      const w = record.scheme_weights || {
        supervisor_weight: 30,
        midterm_weight: 20,
        defense_weight: 50,
        passing_score: 60,
      };
      const supRaw = sg.supervisor_score !== "" && sg.supervisor_score !== null ? sg.supervisor_score : d.supervisor_score;
      const midRaw = sg.midterm_score !== "" && sg.midterm_score !== null ? sg.midterm_score : d.midterm_score;
      const defRaw = sg.defense_score !== "" && sg.defense_score !== null ? sg.defense_score : d.defense_score;
      if ((supRaw === "" || supRaw === null) && (midRaw === "" || midRaw === null) && (defRaw === "" || defRaw === null)) {
        return { scoreLabel: "—", letter: "—", passed: true };
      }
      const sup = Number(supRaw) || 0;
      const mid = Number(midRaw) || 0;
      const def = Number(defRaw) || 0;
      const adj = Number(sg.individual_adjustment) || 0;
      const weighted = (sup * w.supervisor_weight + mid * w.midterm_weight + def * w.defense_weight) / 100 + adj;
      const clamped = Math.max(0, Math.min(100, weighted));
      return {
        scoreLabel: clamped.toFixed(2),
        letter: this.computeLetter(clamped),
        passed: clamped >= (w.passing_score ?? 60),
      };
    },
    getRatificationMeta(status) {
      const map = {
        1: { color: "secondary", icon: "mdi-file-edit-outline", label: this.$t("gpms.grading.statuses.1") },
        2: { color: "warning", icon: "mdi-clock-outline", label: this.$t("gpms.grading.statuses.2") },
        3: { color: "success", icon: "mdi-lock-check-outline", label: this.$t("gpms.grading.statuses.3") },
      };
      return map[Number(status)] || { color: "secondary", icon: "mdi-help-circle-outline", label: this.$t("gpms.common.unspecified") };
    },
    extractApiError(err, fallback) {
      const data = err?.response?.data;
      if (!data) return fallback;
      if (typeof data === "string") return data;
      if (typeof data.message === "string" && data.message.trim()) return data.message;
      if (typeof data.detail === "string" && data.detail.trim()) return data.detail;
      const errObj = data.errors && typeof data.errors === "object" ? data.errors : data;
      if (errObj && typeof errObj === "object") {
        for (const val of Object.values(errObj)) {
          if (Array.isArray(val) && typeof val[0] === "string") return val[0];
          if (typeof val === "string" && val.trim()) return val;
        }
      }
      return fallback;
    },
    rebuildDrafts() {
      const next = {};
      for (const rec of this.teamGrades) {
        next[rec.id] = {
          supervisor_score: rec.supervisor_score ?? "",
          midterm_score: rec.midterm_score ?? "",
          defense_score: rec.defense_score ?? "",
          notes: rec.notes || "",
          student_grades: (rec.student_grades || []).map((sg) => ({
            id: sg.id,
            fk_team_member: sg.fk_team_member,
            fk_student_id: sg.fk_student_id,
            student_name: sg.student_name,
            academic_no: sg.academic_no,
            supervisor_score: sg.supervisor_score ?? "",
            midterm_score: sg.midterm_score ?? "",
            defense_score: sg.defense_score ?? "",
            individual_adjustment: sg.individual_adjustment ?? 0,
            notes: sg.notes || "",
          })),
        };
      }
      this.drafts = next;
    },
    async fetchAllData() {
      this.loading = true;
      this.loadError = false;
      try {
        const lookRes = await shared.api.get("gpms/ums-lookups/").catch(() => null);
        const lookData = lookRes?.data?.data;
        if (lookData) {
          this.roleCodes = lookData.current_user?.role_codes || [];
          this.isStudentUser = !!lookData.current_user?.student_profile && !lookData.current_user?.is_central;
        }
        this.roleResolved = true;

        if (this.isStudentUser) {
          const sgRes = await shared.api.get("gpms/student-grade/");
          const sgItems = sgRes?.data?.data || sgRes?.data?.results || sgRes?.data || [];
          this.studentGrades = Array.isArray(sgItems) ? sgItems : [];
        } else {
          const [tgRes, scRes, tRes] = await Promise.all([
            shared.api.get("gpms/team-grade/"),
            shared.api.get("gpms/grade-scheme/").catch(() => null),
            shared.api.get("gpms/team/").catch(() => null),
          ]);
          const tgItems = tgRes?.data?.data || tgRes?.data?.results || tgRes?.data || [];
          const scItems = scRes?.data?.data || scRes?.data?.results || scRes?.data || [];
          const tItems = tRes?.data?.data || tRes?.data?.results || tRes?.data || [];
          this.teamGrades = Array.isArray(tgItems) ? tgItems : [];
          this.schemes = Array.isArray(scItems) ? scItems : [];
          this.teams = Array.isArray(tItems) ? tItems : [];
          this.rebuildDrafts();
        }
      } catch (err) {
        console.error("Error fetching grading data", err);
        this.loadError = true;
      } finally {
        this.loading = false;
      }
    },
    openCreateTeamGradeDialog() {
      this.dialogError = "";
      this.teamGradeForm = {
        fk_team: this.teamsWithoutGrade[0]?.id || null,
        fk_scheme: this.activeSchemes[0]?.id || null,
        notes: "",
      };
      this.createGradeDialog = true;
    },
    async submitCreateTeamGrade() {
      if (!this.teamGradeForm.fk_team || !this.teamGradeForm.fk_scheme) {
        this.dialogError = this.$t("gpms.grading.teamSchemeRequired");
        return;
      }
      this.actionLoading = true;
      this.dialogError = "";
      try {
        await shared.api.post("gpms/team-grade/", {
          fk_team: this.teamGradeForm.fk_team,
          fk_scheme: this.teamGradeForm.fk_scheme,
          notes: this.teamGradeForm.notes,
        });
        notifyToast(this.$t("gpms.grading.teamGradeCreatedSuccess"), "success");
        this.createGradeDialog = false;
        await this.fetchAllData();
      } catch (err) {
        this.dialogError = this.extractApiError(err, this.$t("gpms.common.saveError"));
      } finally {
        this.actionLoading = false;
      }
    },
    async initializeStudents(record) {
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/team-grade/${record.id}/initialize-students/`, {});
        notifyToast(this.$t("gpms.grading.studentsInitSuccess"), "success");
        await this.fetchAllData();
      } catch (err) {
        notifyToast(this.extractApiError(err, this.$t("gpms.common.saveError")), "error");
      } finally {
        this.actionLoading = false;
      }
    },
    toNullableNum(val) {
      if (val === "" || val === null || val === undefined) return null;
      const n = Number(val);
      return Number.isFinite(n) ? n : null;
    },
    async saveTeamScores(record) {
      const d = this.drafts[record.id];
      if (!d) return;
      this.actionLoading = true;
      try {
        const payload = {
          supervisor_score: this.toNullableNum(d.supervisor_score),
          midterm_score: this.toNullableNum(d.midterm_score),
          defense_score: this.toNullableNum(d.defense_score),
          notes: d.notes || "",
          student_grades: (d.student_grades || []).map((sg) => ({
            id: sg.id,
            fk_team_member: sg.fk_team_member,
            fk_student_id: sg.fk_student_id,
            supervisor_score: this.toNullableNum(sg.supervisor_score),
            midterm_score: this.toNullableNum(sg.midterm_score),
            defense_score: this.toNullableNum(sg.defense_score),
            individual_adjustment: this.toNullableNum(sg.individual_adjustment) ?? 0,
            notes: sg.notes || "",
          })),
        };
        await shared.api.post(`gpms/team-grade/${record.id}/save-scores/`, payload);
        notifyToast(this.$t("gpms.grading.scoresSavedSuccess"), "success");
        await this.fetchAllData();
      } catch (err) {
        notifyToast(this.extractApiError(err, this.$t("gpms.common.saveError")), "error");
      } finally {
        this.actionLoading = false;
      }
    },
    async submitForRatification(record) {
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/team-grade/${record.id}/submit-for-ratification/`, {});
        notifyToast(this.$t("gpms.grading.submittedRatificationSuccess"), "success");
        await this.fetchAllData();
      } catch (err) {
        notifyToast(this.extractApiError(err, this.$t("gpms.common.saveError")), "error");
      } finally {
        this.actionLoading = false;
      }
    },
    confirmRatifyAndLock(record) {
      this.openConfirm({
        type: "warning",
        title: this.$t("gpms.grading.confirmRatifyTitle"),
        message: this.$t("gpms.grading.confirmRatifyMsg", { title: record.project_title || `#${record.fk_team}` }),
        action: async () => {
          this.actionLoading = true;
          try {
            await shared.api.post(`gpms/team-grade/${record.id}/ratify-and-lock/`, {});
            notifyToast(this.$t("gpms.grading.ratifiedSuccess"), "success");
            await this.fetchAllData();
          } catch (err) {
            notifyToast(this.extractApiError(err, this.$t("gpms.common.saveError")), "error");
          } finally {
            this.actionLoading = false;
          }
        },
      });
    },
    openSchemeDialog(scheme = null) {
      this.dialogError = "";
      if (scheme) {
        this.editingSchemeId = scheme.id;
        this.schemeForm = {
          name_ar: scheme.name_ar || "",
          name_en: scheme.name_en || "",
          supervisor_weight: Number(scheme.supervisor_weight) || 0,
          midterm_weight: Number(scheme.midterm_weight) || 0,
          defense_weight: Number(scheme.defense_weight) || 0,
          passing_score: Number(scheme.passing_score) || 60,
          is_active: !!scheme.is_active,
        };
      } else {
        this.editingSchemeId = null;
        this.schemeForm = {
          name_ar: "",
          name_en: "",
          supervisor_weight: 30,
          midterm_weight: 20,
          defense_weight: 50,
          passing_score: 60,
          is_active: true,
        };
      }
      this.schemeDialog = true;
    },
    async submitScheme() {
      if (!this.schemeForm.name_ar.trim()) {
        this.dialogError = this.$t("gpms.grading.schemeNameRequired");
        return;
      }
      if (!this.isSchemeWeightValid) {
        this.dialogError = this.$t("gpms.grading.weightMustEqual100");
        return;
      }
      this.actionLoading = true;
      this.dialogError = "";
      try {
        const payload = {
          name_ar: this.schemeForm.name_ar.trim(),
          name_en: this.schemeForm.name_en.trim(),
          supervisor_weight: Number(this.schemeForm.supervisor_weight),
          midterm_weight: Number(this.schemeForm.midterm_weight),
          defense_weight: Number(this.schemeForm.defense_weight),
          passing_score: Number(this.schemeForm.passing_score),
          is_active: !!this.schemeForm.is_active,
        };
        if (this.editingSchemeId) {
          await shared.api.patch(`gpms/grade-scheme/${this.editingSchemeId}/`, payload);
        } else {
          await shared.api.post("gpms/grade-scheme/", payload);
        }
        notifyToast(this.$t("gpms.grading.schemeSavedSuccess"), "success");
        this.schemeDialog = false;
        await this.fetchAllData();
      } catch (err) {
        this.dialogError = this.extractApiError(err, this.$t("gpms.common.saveError"));
      } finally {
        this.actionLoading = false;
      }
    },
    printGradeSheet() {
      window.print();
    },
    openConfirm({ type = "warning", title, message, action }) {
      this.confirmConfig = { type, title, message, action };
      this.confirmDialog = true;
    },
    async executeConfirmedAction() {
      if (typeof this.confirmConfig.action === "function") {
        await this.confirmConfig.action();
      }
    },
  },
};
</script>

<style scoped>
.grading-evaluation-view {
  max-width: 100%;
  min-width: 0;
  overflow-x: clip;
}

.grading-evaluation-view :deep(.v-card),
.grading-evaluation-view :deep(.v-card-text),
.grading-evaluation-view :deep(.v-card-actions) {
  max-width: 100%;
  min-width: 0;
}

.grading-evaluation-view :deep(.v-card-actions) {
  flex-wrap: wrap;
  gap: 8px;
}

.gpms-table-scroll {
  width: 100%;
  max-width: 100%;
  min-width: 0;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

.score-input {
  min-width: 82px;
  max-width: 108px;
  margin-inline: auto;
}

@media print {
  .gpms-no-print {
    display: none;
  }
}
</style>
