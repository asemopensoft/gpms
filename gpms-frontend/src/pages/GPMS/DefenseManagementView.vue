<template>
  <div class="defense-management-view gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.defense.title')"
      :description="isStudentUser ? $t('gpms.defense.studentDescription') : $t('gpms.defense.description')"
      icon="mdi-account-tie-voice"
      show-refresh
      :loading="loading"
      @refresh="fetchAllData"
    >
      <template #actions>
        <v-btn
          v-if="canManageDefense && activeTab === 'committees'"
          color="primary"
          variant="flat"
          prepend-icon="mdi-account-group-outline"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          @click="openCreateCommitteeDialog"
        >
          {{ $t('gpms.defense.createCommitteeBtn') }}
        </v-btn>
        <v-btn
          v-if="canManageDefense && activeTab === 'sessions'"
          color="primary"
          variant="flat"
          prepend-icon="mdi-calendar-plus"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          @click="openScheduleSessionDialog"
        >
          {{ $t('gpms.defense.scheduleSessionBtn') }}
        </v-btn>
      </template>

      <v-tabs v-model="activeTab" color="primary" align-tabs="start" show-arrows density="comfortable" class="mb-3">
        <v-tab value="sessions" class="font-weight-bold">
          <v-icon start size="18">mdi-calendar-clock-outline</v-icon>
          {{ $t('gpms.defense.sessionsTab') }}
          <v-chip size="x-small" color="primary" variant="tonal" label class="ms-2 font-weight-bold">
            {{ sessions.length }}
          </v-chip>
        </v-tab>
        <v-tab value="committees" class="font-weight-bold">
          <v-icon start size="18">mdi-account-multiple-check-outline</v-icon>
          {{ $t('gpms.defense.committeesTab') }}
          <v-chip size="x-small" color="primary" variant="tonal" label class="ms-2 font-weight-bold">
            {{ committees.length }}
          </v-chip>
        </v-tab>
      </v-tabs>

      <v-row dense>
        <v-col cols="12" sm="8">
          <v-text-field
            v-model="searchQuery"
            prepend-inner-icon="mdi-magnify"
            :label="$t('gpms.defense.searchLabel')"
            variant="outlined"
            density="compact"
            hide-details
            clearable
            rounded="lg"
          />
        </v-col>
        <v-col v-if="activeTab === 'sessions'" cols="12" sm="4">
          <v-select
            v-model="statusFilter"
            :items="sessionStatusFilterItems"
            item-title="title"
            item-value="value"
            :label="$t('gpms.common.status')"
            variant="outlined"
            density="compact"
            hide-details
            rounded="lg"
          />
        </v-col>
      </v-row>
    </GPMSPageHeader>

    <GPMSErrorState
      v-if="loadError"
      :title="$t('gpms.defense.fetchError')"
      :loading="loading"
      @retry="fetchAllData"
    />

    <v-row v-else-if="loading && committees.length === 0 && sessions.length === 0">
      <v-col v-for="i in 3" :key="i" cols="12" md="6">
        <v-skeleton-loader type="article, actions" class="rounded-lg border" />
      </v-col>
    </v-row>

    <!-- TAB 1: DEFENSE SESSIONS -->
    <template v-else-if="activeTab === 'sessions'">
      <v-card v-if="filteredSessions.length === 0" class="gpms-card pa-10 text-center" elevation="0">
        <v-avatar color="surface-variant" size="72" class="mb-3">
          <v-icon size="36" color="primary">mdi-calendar-clock-outline</v-icon>
        </v-avatar>
        <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.defense.emptySessionsTitle') }}</h3>
        <p class="text-body-2 text-medium-emphasis mb-4">
          {{ isStudentUser ? $t('gpms.defense.emptySessionsStudentSubtitle') : $t('gpms.defense.emptySessionsSubtitle') }}
        </p>
        <v-btn
          v-if="canManageDefense"
          color="primary"
          variant="flat"
          prepend-icon="mdi-calendar-plus"
          rounded="lg"
          class="font-weight-bold"
          @click="openScheduleSessionDialog"
        >
          {{ $t('gpms.defense.scheduleSessionBtn') }}
        </v-btn>
      </v-card>

      <v-row v-else>
        <v-col v-for="session in filteredSessions" :key="session.id" cols="12" lg="6">
          <v-card class="gpms-card h-100 d-flex flex-column overflow-hidden" elevation="0">
            <div class="pa-4 pb-3 gpms-card-top">
              <div class="gpms-card-header">
                <div class="gpms-card-header__start">
                  <v-chip size="small" variant="flat" label class="gpms-id-chip">
                    {{ $t('gpms.defense.teamChip', { id: session.fk_team }) }}
                  </v-chip>
                  <v-chip
                    v-if="session.revisions_verified"
                    size="x-small"
                    color="success"
                    variant="tonal"
                    label
                    prepend-icon="mdi-check-decagram"
                    class="font-weight-bold"
                  >
                    {{ $t('gpms.defense.revisionsVerifiedBadge') }}
                  </v-chip>
                </div>
                <v-chip
                  size="small"
                  :color="getSessionStatusMeta(session.status).color"
                  variant="tonal"
                  label
                  class="font-weight-bold"
                >
                  <v-icon start size="15">{{ getSessionStatusMeta(session.status).icon }}</v-icon>
                  {{ getSessionStatusMeta(session.status).label }}
                </v-chip>
              </div>
              <h3 class="text-subtitle-1 font-weight-bold text-on-surface mt-2 mb-0">
                {{ session.project_title || session.team_label }}
              </h3>
              <div class="text-caption text-medium-emphasis mt-1">
                {{ session.committee_name || $t('gpms.defense.unnamedCommittee') }}
                <span v-if="session.branch_name"> · {{ session.branch_name }}</span>
              </div>
            </div>

            <v-card-text class="pa-4 flex-grow-1 d-flex flex-column ga-3">
              <div>
                <div class="gpms-meta-row">
                  <span class="gpms-meta-row__label">
                    <v-icon size="15" color="primary">mdi-calendar</v-icon>
                    {{ $t('gpms.defense.dateLabel') }}
                  </span>
                  <span class="gpms-meta-row__value gpms-date">
                    {{ formatStandardDate(session.scheduled_date) }}
                  </span>
                </div>
                <div class="gpms-meta-row">
                  <span class="gpms-meta-row__label">
                    <v-icon size="15" color="primary">mdi-clock-outline</v-icon>
                    {{ $t('gpms.defense.timeLabel') }}
                  </span>
                  <span class="gpms-meta-row__value gpms-ltr-token">
                    {{ formatStandardTime(session.start_time) || '—' }} — {{ formatStandardTime(session.end_time) || '—' }}
                  </span>
                </div>
                <div class="gpms-meta-row">
                  <span class="gpms-meta-row__label">
                    <v-icon size="15" color="primary">mdi-map-marker-outline</v-icon>
                    {{ $t('gpms.defense.locationLabel') }}
                  </span>
                  <span class="gpms-meta-row__value">
                    {{ session.location || $t('gpms.common.unspecified') }}
                  </span>
                </div>
                <div v-if="session.online_link" class="gpms-meta-row">
                  <span class="gpms-meta-row__label">
                    <v-icon size="15" color="info">mdi-video-outline</v-icon>
                    {{ $t('gpms.defense.onlineLinkDisplay') }}
                  </span>
                  <span class="gpms-meta-row__value">
                    <a
                      v-if="isSafeUrl(session.online_link)"
                      :href="session.online_link"
                      target="_blank"
                      rel="noopener noreferrer"
                      class="text-primary font-weight-bold text-decoration-none"
                    >
                      {{ $t('gpms.defense.joinOnlineLink') }}
                      <v-icon size="13" class="ms-1">mdi-open-in-new</v-icon>
                    </a>
                    <span v-else>{{ session.online_link }}</span>
                  </span>
                </div>
              </div>

              <!-- Examiners List -->
              <div v-if="(session.committee_members || []).length" class="gpms-inner-panel">
                <div class="text-caption font-weight-bold text-primary mb-2">
                  <v-icon size="15" class="me-1">mdi-account-tie-outline</v-icon>
                  {{ $t('gpms.defense.examinersLabel') }}
                </div>
                <div class="d-flex flex-wrap ga-2">
                  <v-chip
                    v-for="m in session.committee_members"
                    :key="m.id"
                    size="small"
                    :color="getRoleMeta(m.role).color"
                    variant="tonal"
                    label
                    class="font-weight-medium"
                  >
                    <strong>{{ getRoleMeta(m.role).label }}:</strong>
                    <span class="ms-1">{{ m.display_name }}</span>
                  </v-chip>
                </div>
              </div>

              <!-- Minutes & Revisions -->
              <div v-if="session.minutes" class="gpms-review-record gpms-review-record--info">
                <v-icon size="18" color="info" class="flex-shrink-0 mt-1">mdi-file-document-outline</v-icon>
                <div class="min-w-0">
                  <div class="text-caption font-weight-bold text-info mb-1">{{ $t('gpms.defense.minutesLabel') }}</div>
                  <div class="text-body-2">{{ session.minutes }}</div>
                </div>
              </div>

              <div
                v-if="session.required_revisions"
                class="gpms-review-record"
                :class="session.revisions_verified ? 'gpms-review-record--success' : 'gpms-review-record--warning'"
              >
                <v-icon
                  size="18"
                  :color="session.revisions_verified ? 'success' : 'warning'"
                  class="flex-shrink-0 mt-1"
                >
                  {{ session.revisions_verified ? 'mdi-check-circle-outline' : 'mdi-clipboard-alert-outline' }}
                </v-icon>
                <div class="min-w-0">
                  <div class="d-flex align-center flex-wrap ga-2 mb-1">
                    <span
                      class="text-caption font-weight-bold"
                      :class="session.revisions_verified ? 'text-success' : 'text-warning'"
                    >
                      {{ $t('gpms.defense.requiredRevisionsLabel') }}
                    </span>
                    <span v-if="session.revisions_deadline" class="text-caption text-medium-emphasis gpms-date">
                      ({{ $t('gpms.defense.deadlinePrefix') }}: {{ formatStandardDate(session.revisions_deadline) }})
                    </span>
                  </div>
                  <div class="text-body-2">{{ session.required_revisions }}</div>
                </div>
              </div>
            </v-card-text>

            <template v-if="canActOnSessions">
              <v-divider />
              <div class="pa-3 d-flex align-center justify-end flex-wrap ga-2">
                <v-btn
                  v-if="canManageDefense && [1, 3].includes(Number(session.status))"
                  color="warning"
                  variant="tonal"
                  size="small"
                  rounded="lg"
                  prepend-icon="mdi-calendar-sync"
                  class="font-weight-bold"
                  @click="openPostponeDialog(session)"
                >
                  {{ $t('gpms.defense.postponeBtn') }}
                </v-btn>
                <v-btn
                  v-if="[1, 2, 3, 4].includes(Number(session.status))"
                  color="primary"
                  variant="flat"
                  size="small"
                  rounded="lg"
                  prepend-icon="mdi-notebook-edit-outline"
                  class="font-weight-bold"
                  @click="openMinutesDialog(session)"
                >
                  {{ $t('gpms.defense.recordMinutesBtn') }}
                </v-btn>
                <v-btn
                  v-if="Number(session.status) === 4 && !session.revisions_verified"
                  color="success"
                  variant="flat"
                  size="small"
                  rounded="lg"
                  prepend-icon="mdi-check-decagram"
                  class="font-weight-bold"
                  :loading="actionLoading"
                  @click="confirmVerifyRevisions(session)"
                >
                  {{ $t('gpms.defense.verifyRevisionsBtn') }}
                </v-btn>
              </div>
            </template>
          </v-card>
        </v-col>
      </v-row>
    </template>

    <!-- TAB 2: DEFENSE COMMITTEES -->
    <template v-else>
      <v-card v-if="filteredCommittees.length === 0" class="gpms-card pa-10 text-center" elevation="0">
        <v-avatar color="surface-variant" size="72" class="mb-3">
          <v-icon size="36" color="primary">mdi-account-multiple-check-outline</v-icon>
        </v-avatar>
        <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.defense.emptyCommitteesTitle') }}</h3>
        <p class="text-body-2 text-medium-emphasis mb-4">
          {{ isStudentUser ? $t('gpms.defense.emptyCommitteesStudentSubtitle') : $t('gpms.defense.emptyCommitteesSubtitle') }}
        </p>
        <v-btn
          v-if="canManageDefense"
          color="primary"
          variant="flat"
          prepend-icon="mdi-plus"
          rounded="lg"
          class="font-weight-bold"
          @click="openCreateCommitteeDialog"
        >
          {{ $t('gpms.defense.createCommitteeBtn') }}
        </v-btn>
      </v-card>

      <v-row v-else>
        <v-col v-for="comm in filteredCommittees" :key="comm.id" cols="12" lg="6">
          <v-card class="gpms-card h-100 d-flex flex-column overflow-hidden" elevation="0">
            <div class="pa-4 pb-3 gpms-card-top">
              <div class="gpms-card-header">
                <v-chip size="small" variant="flat" label class="gpms-id-chip">
                  {{ $t('gpms.defense.teamChip', { id: comm.fk_team }) }}
                </v-chip>
                <v-chip
                  size="small"
                  :color="comm.is_confirmed ? 'success' : 'warning'"
                  variant="tonal"
                  label
                  class="font-weight-bold"
                >
                  <v-icon start size="15">
                    {{ comm.is_confirmed ? 'mdi-shield-check-outline' : 'mdi-clock-outline' }}
                  </v-icon>
                  {{ comm.is_confirmed ? $t('gpms.defense.confirmedBadge') : $t('gpms.defense.draftCommitteeBadge') }}
                </v-chip>
              </div>
              <h3 class="text-subtitle-1 font-weight-bold text-on-surface mt-2 mb-0">
                {{ comm.name || $t('gpms.defense.unnamedCommittee') }}
              </h3>
              <div class="text-caption text-medium-emphasis mt-1">
                {{ comm.project_title || comm.team_label }}
                <span v-if="comm.branch_name"> · {{ comm.branch_name }}</span>
              </div>
            </div>

            <v-card-text class="pa-4 flex-grow-1 d-flex flex-column ga-3">
              <p v-if="comm.notes" class="text-body-2 text-medium-emphasis mb-0">
                {{ comm.notes }}
              </p>

              <div class="gpms-inner-panel">
                <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-2">
                  <span class="text-caption font-weight-bold text-primary">
                    <v-icon size="15" class="me-1">mdi-account-group-outline</v-icon>
                    {{ $t('gpms.defense.membersCountLabel', { count: (comm.members || []).length }) }}
                  </span>
                </div>

                <div v-if="!(comm.members || []).length" class="text-caption text-medium-emphasis py-2">
                  {{ $t('gpms.defense.noMembersYet') }}
                </div>

                <v-list v-else density="compact" class="pa-0 bg-transparent">
                  <v-list-item
                    v-for="m in comm.members"
                    :key="m.id"
                    class="px-0 py-1 border-b"
                  >
                    <template #prepend>
                      <v-avatar :color="getRoleMeta(m.role).color" variant="tonal" size="32" class="me-2">
                        <v-icon size="16">{{ getRoleMeta(m.role).icon }}</v-icon>
                      </v-avatar>
                    </template>
                    <v-list-item-title class="text-body-2 font-weight-bold">
                      {{ m.display_name }}
                    </v-list-item-title>
                    <v-list-item-subtitle class="text-caption">
                      {{ getRoleMeta(m.role).label }}
                      <span v-if="m.external_affiliation"> · {{ m.external_affiliation }}</span>
                    </v-list-item-subtitle>
                    <template #append>
                      <v-btn
                        v-if="canManageDefense && !comm.is_confirmed"
                        icon="mdi-account-remove-outline"
                        size="x-small"
                        variant="text"
                        color="error"
                        :aria-label="$t('gpms.defense.removeMemberAria')"
                        @click="confirmRemoveMember(comm, m)"
                      />
                    </template>
                  </v-list-item>
                </v-list>
              </div>
            </v-card-text>

            <template v-if="canManageDefense">
              <v-divider />
              <div class="pa-3 d-flex align-center justify-end flex-wrap ga-2">
                <v-btn
                  v-if="!comm.is_confirmed"
                  color="primary"
                  variant="tonal"
                  size="small"
                  rounded="lg"
                  prepend-icon="mdi-account-plus-outline"
                  class="font-weight-bold"
                  @click="openAddMemberDialog(comm)"
                >
                  {{ $t('gpms.defense.addMemberBtn') }}
                </v-btn>
                <v-btn
                  v-if="!comm.is_confirmed"
                  color="success"
                  variant="flat"
                  size="small"
                  rounded="lg"
                  prepend-icon="mdi-check-decagram"
                  class="font-weight-bold"
                  :disabled="(comm.members || []).length === 0"
                  @click="confirmCommitteeApproval(comm)"
                >
                  {{ $t('gpms.defense.confirmCommitteeBtn') }}
                </v-btn>
                <v-btn
                  v-if="comm.is_confirmed"
                  color="primary"
                  variant="tonal"
                  size="small"
                  rounded="lg"
                  prepend-icon="mdi-calendar-plus"
                  class="font-weight-bold"
                  @click="openScheduleForCommittee(comm)"
                >
                  {{ $t('gpms.defense.scheduleFromCommitteeBtn') }}
                </v-btn>
              </div>
            </template>
          </v-card>
        </v-col>
      </v-row>
    </template>

    <!-- DIALOG 1: CREATE COMMITTEE -->
    <custom-dialog
      v-model="committeeDialog"
      :title="$t('gpms.defense.createCommitteeDialogTitle')"
      width="560"
      height="auto"
    >
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-caption">
        {{ dialogError }}
      </v-alert>
      <v-select
        v-model="committeeForm.fk_team"
        :items="eligibleTeams"
        item-title="displayLabel"
        item-value="id"
        :label="$t('gpms.defense.selectTeamLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-text-field
        v-model="committeeForm.name"
        :label="$t('gpms.defense.committeeNameLabel')"
        :placeholder="$t('gpms.defense.committeeNamePlaceholder')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-textarea
        v-model="committeeForm.notes"
        :label="$t('gpms.defense.notesLabel')"
        variant="outlined"
        density="compact"
        rows="3"
        rounded="lg"
      />
      <template #actions>
        <v-btn variant="text" @click="committeeDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitCreateCommittee">
          {{ $t('gpms.common.save') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- DIALOG 2: ADD COMMITTEE MEMBER (INTERNAL OR EXTERNAL + COI HANDLING) -->
    <custom-dialog
      v-model="memberDialog"
      :title="$t('gpms.defense.addMemberDialogTitle')"
      width="580"
      height="auto"
    >
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">
        {{ dialogError }}
      </v-alert>
      <v-alert type="info" variant="tonal" density="compact" rounded="lg" class="mb-3 text-caption">
        {{ $t('gpms.defense.coiNotice') }}
      </v-alert>

      <v-select
        v-model="memberForm.role"
        :items="roleOptions"
        item-title="title"
        item-value="value"
        :label="$t('gpms.defense.memberRoleLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />

      <v-btn-toggle
        v-model="memberForm.memberSource"
        mandatory
        color="primary"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-4"
      >
        <v-btn value="internal" size="small" prepend-icon="mdi-school-outline">
          {{ $t('gpms.defense.internalExaminerSource') }}
        </v-btn>
        <v-btn value="external" size="small" prepend-icon="mdi-account-tie-outline">
          {{ $t('gpms.defense.externalExaminerSource') }}
        </v-btn>
      </v-btn-toggle>

      <v-autocomplete
        v-if="memberForm.memberSource === 'internal'"
        v-model="memberForm.fk_employee_id"
        :items="employeesList"
        item-title="displayLabel"
        item-value="employee_id"
        :label="$t('gpms.defense.selectFacultyLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />

      <template v-else>
        <v-text-field
          v-model="memberForm.external_name"
          :label="$t('gpms.defense.externalNameLabel')"
          variant="outlined"
          density="compact"
          rounded="lg"
          class="mb-3"
        />
        <v-text-field
          v-model="memberForm.external_affiliation"
          :label="$t('gpms.defense.externalAffiliationLabel')"
          variant="outlined"
          density="compact"
          rounded="lg"
          class="mb-3"
        />
      </template>

      <v-textarea
        v-model="memberForm.notes"
        :label="$t('gpms.defense.notesLabel')"
        variant="outlined"
        density="compact"
        rows="2"
        rounded="lg"
      />

      <template #actions>
        <v-btn variant="text" @click="memberDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitAddMember">
          {{ $t('gpms.defense.addMemberBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- DIALOG 3: SCHEDULE SESSION (CONFLICT DETECTION ERROR DISPLAY) -->
    <custom-dialog
      v-model="sessionDialog"
      :title="$t('gpms.defense.scheduleSessionDialogTitle')"
      width="620"
      height="auto"
    >
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">
        {{ dialogError }}
      </v-alert>
      <v-select
        v-model="sessionForm.fk_committee"
        :items="confirmedCommittees"
        item-title="displayLabel"
        item-value="id"
        :label="$t('gpms.defense.selectCommitteeLabel')"
        :no-data-text="$t('gpms.defense.noConfirmedCommittees')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-row dense>
        <v-col cols="12" sm="4">
          <v-text-field
            v-model="sessionForm.scheduled_date"
            :label="$t('gpms.defense.dateLabel')"
            type="date"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
        <v-col cols="6" sm="4">
          <v-text-field
            v-model="sessionForm.start_time"
            :label="$t('gpms.defense.startTimeLabel')"
            type="time"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
        <v-col cols="6" sm="4">
          <v-text-field
            v-model="sessionForm.end_time"
            :label="$t('gpms.defense.endTimeLabel')"
            type="time"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
      </v-row>
      <v-text-field
        v-model="sessionForm.location"
        :label="$t('gpms.defense.locationLabel')"
        :placeholder="$t('gpms.defense.locationPlaceholder')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-text-field
        v-model="sessionForm.online_link"
        :label="$t('gpms.defense.onlineLinkLabel')"
        placeholder="https://meet.example.edu/defense"
        variant="outlined"
        density="compact"
        rounded="lg"
      />
      <template #actions>
        <v-btn variant="text" @click="sessionDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitScheduleSession">
          {{ $t('gpms.defense.confirmScheduleBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- DIALOG 4: POSTPONE SESSION -->
    <custom-dialog
      v-model="postponeDialog"
      :title="$t('gpms.defense.postponeDialogTitle')"
      width="600"
      height="auto"
    >
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">
        {{ dialogError }}
      </v-alert>
      <v-row dense>
        <v-col cols="12" sm="4">
          <v-text-field
            v-model="postponeForm.scheduled_date"
            :label="$t('gpms.defense.newDateLabel')"
            type="date"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
        <v-col cols="6" sm="4">
          <v-text-field
            v-model="postponeForm.start_time"
            :label="$t('gpms.defense.startTimeLabel')"
            type="time"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
        <v-col cols="6" sm="4">
          <v-text-field
            v-model="postponeForm.end_time"
            :label="$t('gpms.defense.endTimeLabel')"
            type="time"
            variant="outlined"
            density="compact"
            rounded="lg"
            class="mb-3"
          />
        </v-col>
      </v-row>
      <v-text-field
        v-model="postponeForm.location"
        :label="$t('gpms.defense.locationLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-text-field
        v-model="postponeForm.online_link"
        :label="$t('gpms.defense.onlineLinkLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-textarea
        v-model="postponeForm.reason"
        :label="$t('gpms.defense.postponeReasonLabel')"
        variant="outlined"
        density="compact"
        rows="2"
        rounded="lg"
      />
      <template #actions>
        <v-btn variant="text" @click="postponeDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="warning" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitPostponeSession">
          {{ $t('gpms.defense.postponeBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- DIALOG 5: RECORD MINUTES & REVISIONS -->
    <custom-dialog
      v-model="minutesDialog"
      :title="$t('gpms.defense.minutesDialogTitle')"
      width="620"
      height="auto"
    >
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">
        {{ dialogError }}
      </v-alert>
      <v-select
        v-model="minutesForm.status"
        :items="minutesStatusOptions"
        item-title="title"
        item-value="value"
        :label="$t('gpms.defense.sessionOutcomeLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-textarea
        v-model="minutesForm.minutes"
        :label="$t('gpms.defense.minutesLabel')"
        variant="outlined"
        density="compact"
        rows="4"
        rounded="lg"
        class="mb-3"
      />
      <v-textarea
        v-if="Number(minutesForm.status) === 4"
        v-model="minutesForm.required_revisions"
        :label="$t('gpms.defense.requiredRevisionsLabel')"
        variant="outlined"
        density="compact"
        rows="3"
        rounded="lg"
        class="mb-3"
      />
      <v-text-field
        v-if="Number(minutesForm.status) === 4"
        v-model="minutesForm.revisions_deadline"
        :label="$t('gpms.defense.revisionsDeadlineLabel')"
        type="date"
        variant="outlined"
        density="compact"
        rounded="lg"
      />
      <template #actions>
        <v-btn variant="text" @click="minutesDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitRecordMinutes">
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
import { formatStandardDate, formatStandardTime, notifyToast } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  name: "DefenseManagementView",
  components: { GPMSErrorState, GPMSPageHeader },
  data() {
    return {
      loading: false,
      loadError: false,
      actionLoading: false,
      activeTab: "sessions",
      searchQuery: "",
      statusFilter: "all",
      committees: [],
      sessions: [],
      teams: [],
      supervisorsList: [],
      roleCodes: [],
      isStudentUser: false,
      dialogError: "",
      committeeDialog: false,
      committeeForm: { fk_team: null, name: "", notes: "" },
      memberDialog: false,
      selectedCommittee: null,
      memberForm: {
        role: 2,
        memberSource: "internal",
        fk_employee_id: null,
        external_name: "",
        external_affiliation: "",
        notes: "",
      },
      sessionDialog: false,
      sessionForm: {
        fk_committee: null,
        scheduled_date: "",
        start_time: "09:00",
        end_time: "10:30",
        location: "",
        online_link: "",
      },
      postponeDialog: false,
      selectedSession: null,
      postponeForm: {
        scheduled_date: "",
        start_time: "09:00",
        end_time: "10:30",
        location: "",
        online_link: "",
        reason: "",
      },
      minutesDialog: false,
      minutesForm: {
        status: 2,
        minutes: "",
        required_revisions: "",
        revisions_deadline: "",
      },
      confirmDialog: false,
      confirmConfig: { type: "warning", title: "", message: "", action: null },
    };
  },
  computed: {
    canManageDefense() {
      if (this.isStudentUser) return false;
      const managerRoles = ["R01", "R02", "R04", "R05"];
      if (this.roleCodes.some((r) => managerRoles.includes(r))) return true;
      const authStore = shared.useAuthStore?.();
      return !!(authStore?.isSuperUser || authStore?.checkPermission?.("add", "gpms-defense"));
    },
    canActOnSessions() {
      if (this.isStudentUser) return false;
      const allowed = ["R01", "R02", "R04", "R05", "R06"];
      if (this.roleCodes.some((r) => allowed.includes(r))) return true;
      return this.canManageDefense;
    },
    eligibleTeams() {
      return (this.teams || [])
        .filter((t) => [4, 5, 6].includes(Number(t.status)))
        .map((t) => ({
          ...t,
          displayLabel: `#${t.id} — ${t.project_title || ""}`,
        }));
    },
    employeesList() {
      return (this.supervisorsList || []).map((e) => ({
        ...e,
        displayLabel: e.section_name ? `${e.full_name_ar} — ${e.section_name}` : e.full_name_ar,
      }));
    },
    confirmedCommittees() {
      return (this.committees || [])
        .filter((c) => c.is_confirmed)
        .map((c) => ({
          ...c,
          displayLabel: `${c.name || this.$t("gpms.defense.unnamedCommittee")} (${c.team_label || `#${c.fk_team}`})`,
        }));
    },
    roleOptions() {
      return [
        { value: 1, title: this.$t("gpms.defense.roles.1") },
        { value: 2, title: this.$t("gpms.defense.roles.2") },
        { value: 3, title: this.$t("gpms.defense.roles.3") },
      ];
    },
    sessionStatusFilterItems() {
      return [
        { value: "all", title: this.$t("gpms.common.all") },
        { value: 1, title: this.$t("gpms.defense.statuses.1") },
        { value: 2, title: this.$t("gpms.defense.statuses.2") },
        { value: 3, title: this.$t("gpms.defense.statuses.3") },
        { value: 4, title: this.$t("gpms.defense.statuses.4") },
        { value: 5, title: this.$t("gpms.defense.statuses.5") },
      ];
    },
    minutesStatusOptions() {
      return [
        { value: 2, title: this.$t("gpms.defense.statuses.2") },
        { value: 4, title: this.$t("gpms.defense.statuses.4") },
        { value: 5, title: this.$t("gpms.defense.statuses.5") },
      ];
    },
    filteredCommittees() {
      const q = (this.searchQuery || "").trim().toLowerCase();
      return (this.committees || []).filter((c) => {
        if (!q) return true;
        return (
          String(c.fk_team).includes(q) ||
          (c.name || "").toLowerCase().includes(q) ||
          (c.project_title || "").toLowerCase().includes(q) ||
          (c.members || []).some((m) => (m.display_name || "").toLowerCase().includes(q))
        );
      });
    },
    filteredSessions() {
      const q = (this.searchQuery || "").trim().toLowerCase();
      return (this.sessions || []).filter((s) => {
        if (this.statusFilter !== "all" && Number(s.status) !== Number(this.statusFilter)) {
          return false;
        }
        if (!q) return true;
        return (
          String(s.fk_team).includes(q) ||
          (s.project_title || "").toLowerCase().includes(q) ||
          (s.committee_name || "").toLowerCase().includes(q) ||
          (s.location || "").toLowerCase().includes(q)
        );
      });
    },
  },
  mounted() {
    this.fetchAllData();
  },
  methods: {
    formatStandardDate,
    formatStandardTime,
    isSafeUrl(url) {
      return typeof url === "string" && /^https?:\/\//i.test(url.trim());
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
    getRoleMeta(role) {
      const map = {
        1: { color: "primary", icon: "mdi-gavel", label: this.$t("gpms.defense.roles.1") },
        2: { color: "info", icon: "mdi-school-outline", label: this.$t("gpms.defense.roles.2") },
        3: { color: "secondary", icon: "mdi-account-tie-outline", label: this.$t("gpms.defense.roles.3") },
      };
      return map[Number(role)] || { color: "secondary", icon: "mdi-account", label: this.$t("gpms.common.unspecified") };
    },
    getSessionStatusMeta(status) {
      const map = {
        1: { color: "primary", icon: "mdi-calendar-clock", label: this.$t("gpms.defense.statuses.1") },
        2: { color: "success", icon: "mdi-check-circle-outline", label: this.$t("gpms.defense.statuses.2") },
        3: { color: "warning", icon: "mdi-calendar-sync", label: this.$t("gpms.defense.statuses.3") },
        4: { color: "warning", icon: "mdi-clipboard-alert-outline", label: this.$t("gpms.defense.statuses.4") },
        5: { color: "error", icon: "mdi-close-circle-outline", label: this.$t("gpms.defense.statuses.5") },
      };
      return map[Number(status)] || { color: "secondary", icon: "mdi-help-circle-outline", label: this.$t("gpms.common.unspecified") };
    },
    async fetchAllData() {
      this.loading = true;
      this.loadError = false;
      try {
        const [sessRes, commRes, lookRes, teamsRes] = await Promise.all([
          shared.api.get("gpms/defense-session/"),
          shared.api.get("gpms/defense-committee/"),
          shared.api.get("gpms/ums-lookups/").catch(() => null),
          shared.api.get("gpms/team/").catch(() => null),
        ]);
        const sItems = sessRes?.data?.data || sessRes?.data?.results || sessRes?.data || [];
        const cItems = commRes?.data?.data || commRes?.data?.results || commRes?.data || [];
        const tItems = teamsRes?.data?.data || teamsRes?.data?.results || teamsRes?.data || [];
        this.sessions = Array.isArray(sItems) ? sItems : [];
        this.committees = Array.isArray(cItems) ? cItems : [];
        this.teams = Array.isArray(tItems) ? tItems : [];

        const lookData = lookRes?.data?.data;
        if (lookData) {
          this.supervisorsList = lookData.supervisors || [];
          this.roleCodes = lookData.current_user?.role_codes || [];
          this.isStudentUser = !!lookData.current_user?.student_profile && !lookData.current_user?.is_central;
        }
      } catch (err) {
        console.error("Failed to fetch defense data", err);
        this.loadError = true;
      } finally {
        this.loading = false;
      }
    },
    openCreateCommitteeDialog() {
      this.dialogError = "";
      this.committeeForm = { fk_team: this.eligibleTeams[0]?.id || null, name: "", notes: "" };
      this.committeeDialog = true;
    },
    async submitCreateCommittee() {
      if (!this.committeeForm.fk_team) {
        this.dialogError = this.$t("gpms.defense.teamRequiredWarning");
        return;
      }
      this.actionLoading = true;
      this.dialogError = "";
      try {
        await shared.api.post("gpms/defense-committee/", {
          fk_team: this.committeeForm.fk_team,
          name: this.committeeForm.name,
          notes: this.committeeForm.notes,
        });
        notifyToast(this.$t("gpms.defense.committeeCreatedSuccess"), "success");
        this.committeeDialog = false;
        await this.fetchAllData();
      } catch (err) {
        this.dialogError = this.extractApiError(err, this.$t("gpms.common.saveError"));
      } finally {
        this.actionLoading = false;
      }
    },
    openAddMemberDialog(comm) {
      this.selectedCommittee = comm;
      this.dialogError = "";
      this.memberForm = {
        role: 2,
        memberSource: "internal",
        fk_employee_id: null,
        external_name: "",
        external_affiliation: "",
        notes: "",
      };
      this.memberDialog = true;
    },
    async submitAddMember() {
      if (!this.selectedCommittee) return;
      if (this.memberForm.memberSource === "internal" && !this.memberForm.fk_employee_id) {
        this.dialogError = this.$t("gpms.defense.facultyRequiredWarning");
        return;
      }
      if (this.memberForm.memberSource === "external" && !this.memberForm.external_name.trim()) {
        this.dialogError = this.$t("gpms.defense.externalNameRequiredWarning");
        return;
      }
      this.actionLoading = true;
      this.dialogError = "";
      try {
        const payload = {
          role: this.memberForm.role,
          notes: this.memberForm.notes,
        };
        if (this.memberForm.memberSource === "internal") {
          payload.fk_employee_id = this.memberForm.fk_employee_id;
        } else {
          payload.external_name = this.memberForm.external_name.trim();
          payload.external_affiliation = this.memberForm.external_affiliation.trim();
        }
        await shared.api.post(`gpms/defense-committee/${this.selectedCommittee.id}/add-member/`, payload);
        notifyToast(this.$t("gpms.defense.memberAddedSuccess"), "success");
        this.memberDialog = false;
        await this.fetchAllData();
      } catch (err) {
        this.dialogError = this.extractApiError(err, this.$t("gpms.common.saveError"));
      } finally {
        this.actionLoading = false;
      }
    },
    confirmRemoveMember(comm, member) {
      this.openConfirm({
        type: "error",
        title: this.$t("gpms.defense.removeMemberConfirmTitle"),
        message: this.$t("gpms.defense.removeMemberConfirmMsg", { name: member.display_name }),
        action: async () => {
          this.actionLoading = true;
          try {
            await shared.api.post(`gpms/defense-committee/${comm.id}/remove-member/`, {
              member_id: member.id,
            });
            notifyToast(this.$t("gpms.defense.memberRemovedSuccess"), "info");
            await this.fetchAllData();
          } catch (err) {
            notifyToast(this.extractApiError(err, this.$t("gpms.common.saveError")), "error");
          } finally {
            this.actionLoading = false;
          }
        },
      });
    },
    confirmCommitteeApproval(comm) {
      this.openConfirm({
        type: "info",
        title: this.$t("gpms.defense.confirmCommitteeTitle"),
        message: this.$t("gpms.defense.confirmCommitteeMsg", { name: comm.name || `#${comm.id}` }),
        action: async () => {
          this.actionLoading = true;
          try {
            await shared.api.post(`gpms/defense-committee/${comm.id}/confirm/`, {});
            notifyToast(this.$t("gpms.defense.committeeConfirmedSuccess"), "success");
            await this.fetchAllData();
          } catch (err) {
            notifyToast(this.extractApiError(err, this.$t("gpms.common.saveError")), "error");
          } finally {
            this.actionLoading = false;
          }
        },
      });
    },
    openScheduleSessionDialog() {
      this.dialogError = "";
      this.sessionForm = {
        fk_committee: this.confirmedCommittees[0]?.id || null,
        scheduled_date: new Date().toISOString().slice(0, 10),
        start_time: "09:00",
        end_time: "10:30",
        location: "",
        online_link: "",
      };
      this.sessionDialog = true;
    },
    openScheduleForCommittee(comm) {
      this.dialogError = "";
      this.sessionForm = {
        fk_committee: comm.id,
        scheduled_date: new Date().toISOString().slice(0, 10),
        start_time: "09:00",
        end_time: "10:30",
        location: "",
        online_link: "",
      };
      this.activeTab = "sessions";
      this.sessionDialog = true;
    },
    async submitScheduleSession() {
      if (!this.sessionForm.fk_committee || !this.sessionForm.scheduled_date || !this.sessionForm.start_time || !this.sessionForm.end_time) {
        this.dialogError = this.$t("gpms.defense.scheduleFieldsRequired");
        return;
      }
      this.actionLoading = true;
      this.dialogError = "";
      try {
        const comm = this.committees.find((c) => c.id === this.sessionForm.fk_committee);
        await shared.api.post("gpms/defense-session/", {
          fk_committee: this.sessionForm.fk_committee,
          fk_team: comm?.fk_team,
          scheduled_date: this.sessionForm.scheduled_date,
          start_time: this.sessionForm.start_time,
          end_time: this.sessionForm.end_time,
          location: this.sessionForm.location.trim(),
          online_link: this.sessionForm.online_link.trim() || null,
        });
        notifyToast(this.$t("gpms.defense.sessionScheduledSuccess"), "success");
        this.sessionDialog = false;
        await this.fetchAllData();
      } catch (err) {
        this.dialogError = this.extractApiError(err, this.$t("gpms.common.saveError"));
      } finally {
        this.actionLoading = false;
      }
    },
    openPostponeDialog(session) {
      this.selectedSession = session;
      this.dialogError = "";
      this.postponeForm = {
        scheduled_date: formatStandardDate(session.scheduled_date) !== "—" ? formatStandardDate(session.scheduled_date) : "",
        start_time: formatStandardTime(session.start_time) || "09:00",
        end_time: formatStandardTime(session.end_time) || "10:30",
        location: session.location || "",
        online_link: session.online_link || "",
        reason: "",
      };
      this.postponeDialog = true;
    },
    async submitPostponeSession() {
      if (!this.selectedSession) return;
      this.actionLoading = true;
      this.dialogError = "";
      try {
        await shared.api.post(`gpms/defense-session/${this.selectedSession.id}/postpone/`, {
          scheduled_date: this.postponeForm.scheduled_date,
          start_time: this.postponeForm.start_time,
          end_time: this.postponeForm.end_time,
          location: this.postponeForm.location.trim(),
          online_link: this.postponeForm.online_link.trim() || "",
          reason: this.postponeForm.reason.trim(),
        });
        notifyToast(this.$t("gpms.defense.sessionPostponedSuccess"), "success");
        this.postponeDialog = false;
        await this.fetchAllData();
      } catch (err) {
        this.dialogError = this.extractApiError(err, this.$t("gpms.common.saveError"));
      } finally {
        this.actionLoading = false;
      }
    },
    openMinutesDialog(session) {
      this.selectedSession = session;
      this.dialogError = "";
      this.minutesForm = {
        status: [2, 4, 5].includes(Number(session.status)) ? Number(session.status) : 2,
        minutes: session.minutes || "",
        required_revisions: session.required_revisions || "",
        revisions_deadline: session.revisions_deadline ? formatStandardDate(session.revisions_deadline) : "",
      };
      this.minutesDialog = true;
    },
    async submitRecordMinutes() {
      if (!this.selectedSession) return;
      if (!this.minutesForm.minutes.trim()) {
        this.dialogError = this.$t("gpms.defense.minutesRequiredWarning");
        return;
      }
      this.actionLoading = true;
      this.dialogError = "";
      try {
        await shared.api.post(`gpms/defense-session/${this.selectedSession.id}/record-minutes/`, {
          status: this.minutesForm.status,
          minutes: this.minutesForm.minutes.trim(),
          required_revisions: Number(this.minutesForm.status) === 4 ? this.minutesForm.required_revisions.trim() : "",
          revisions_deadline: Number(this.minutesForm.status) === 4 && this.minutesForm.revisions_deadline
            ? this.minutesForm.revisions_deadline
            : null,
        });
        notifyToast(this.$t("gpms.defense.minutesSavedSuccess"), "success");
        this.minutesDialog = false;
        await this.fetchAllData();
      } catch (err) {
        this.dialogError = this.extractApiError(err, this.$t("gpms.common.saveError"));
      } finally {
        this.actionLoading = false;
      }
    },
    confirmVerifyRevisions(session) {
      this.openConfirm({
        type: "info",
        title: this.$t("gpms.defense.verifyRevisionsConfirmTitle"),
        message: this.$t("gpms.defense.verifyRevisionsConfirmMsg", { title: session.project_title || `#${session.fk_team}` }),
        action: async () => {
          this.actionLoading = true;
          try {
            await shared.api.post(`gpms/defense-session/${session.id}/mark-revisions-verified/`, {});
            notifyToast(this.$t("gpms.defense.revisionsVerifiedSuccess"), "success");
            await this.fetchAllData();
          } catch (err) {
            notifyToast(this.extractApiError(err, this.$t("gpms.common.saveError")), "error");
          } finally {
            this.actionLoading = false;
          }
        },
      });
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
.min-w-0 {
  min-width: 0;
}
</style>
