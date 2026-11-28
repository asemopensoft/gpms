<template>
  <div class="teams-management-view gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="isStudentUser ? $t('gpms.teams.studentTitle') : $t('gpms.teams.title')"
      :description="isStudentUser ? $t('gpms.teams.studentDescription') : $t('gpms.teams.description')"
      icon="mdi-account-group-outline"
      show-refresh
      :loading="loading"
      @refresh="fetchAllData"
    >
      <template #actions>
        <v-btn
          v-if="canAddTeam && !(isStudentUser && hasActiveTeam)"
          color="primary"
          variant="flat"
          prepend-icon="mdi-folder-star-outline"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          @click="$router.push({ name: 'gpms-suggested-projects' })"
        >
          {{ $t('gpms.teams.pickProjectBtn') }}
        </v-btn>
        <v-btn
          v-else-if="isStudentUser && hasActiveTeam && activeStatusTab !== 'my-team'"
          color="primary"
          variant="tonal"
          prepend-icon="mdi-account-star-outline"
          rounded="lg"
          size="small"
          class="font-weight-bold"
          @click="activeStatusTab = 'my-team'"
        >
          {{ $t('gpms.teams.goToMyTeamBtn') }}
        </v-btn>
      </template>

      <!-- Lifecycle & role-smart status tabs + Search integrated cleanly beneath hero -->
      <v-tabs
        :key="`teams-tabs-${isStudentUser}-${isSupervisorUser}`"
        v-model="activeStatusTab"
        color="primary"
        align-tabs="start"
        show-arrows
        density="comfortable"
        class="mb-3"
      >
        <v-tab value="all" class="font-weight-bold">
          {{ $t('gpms.common.all') }}
          <v-chip size="x-small" color="primary" variant="tonal" label class="ms-2 font-weight-bold">{{ teams.length }}</v-chip>
        </v-tab>
        <v-tab v-if="isStudentUser" value="my-team" class="font-weight-bold">
          <v-icon start size="16">mdi-account-star-outline</v-icon>
          {{ $t('gpms.teams.myTeamTab') }}
          <v-chip size="x-small" :color="myStudentTeamsCount > 0 ? 'primary' : 'secondary'" variant="tonal" label class="ms-2 font-weight-bold">
            {{ myStudentTeamsCount }}
          </v-chip>
        </v-tab>
        <v-tab v-if="isSupervisorUser" value="my-assigned" class="font-weight-bold">
          <v-icon start size="16">mdi-account-tie-outline</v-icon>
          {{ $t('gpms.teams.myAssignedTeamsTab') }}
          <v-chip size="x-small" :color="myAssignedTeamsCount > 0 ? 'primary' : 'secondary'" variant="tonal" label class="ms-2 font-weight-bold">
            {{ myAssignedTeamsCount }}
          </v-chip>
        </v-tab>
        <v-tab value="invitations" class="font-weight-bold">
          <v-icon start size="16">mdi-email-fast-outline</v-icon>
          {{ $t('gpms.teams.invitationsTab') }}
          <v-chip size="x-small" :color="pendingInvitationsCount > 0 ? 'warning' : 'secondary'" variant="tonal" label class="ms-2 font-weight-bold">
            {{ invitations.length }}
          </v-chip>
        </v-tab>
        <v-tab v-for="st in [1, 2, 3, 4, 5, 6, 7, 8]" :key="st" :value="String(st)" class="font-weight-bold">
          {{ getStatusLabel(st) }}
          <v-chip size="x-small" :color="getStatusCount(st) > 0 ? getStatusColor(st) : 'secondary'" variant="tonal" label class="ms-2 font-weight-bold">{{ getStatusCount(st) }}</v-chip>
        </v-tab>
      </v-tabs>

      <v-text-field
        v-model="searchQuery"
        prepend-inner-icon="mdi-magnify"
        :label="$t('gpms.teams.searchLabel')"
        variant="outlined"
        density="compact"
        hide-details
        clearable
        rounded="lg"
      ></v-text-field>
    </GPMSPageHeader>

    <!-- Error State -->
    <GPMSErrorState v-if="loadError" :title="$t('gpms.teams.fetchError')" :loading="loading" @retry="fetchAllData" />

    <!-- Loading Skeletons -->
    <v-row v-else-if="loading && teams.length === 0">
      <v-col cols="12" sm="6" lg="4" v-for="i in 3" :key="i">
        <v-skeleton-loader type="article, actions" class="rounded-lg border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <!-- TEAM INVITATIONS PANEL (P2) -->
    <template v-else-if="activeStatusTab === 'invitations'">
      <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-4">
        <span class="gpms-section-heading">
          <v-icon size="18">mdi-email-fast-outline</v-icon>
          {{ $t('gpms.teams.invitationsHeading') }} ({{ invitations.length }})
        </span>
        <v-btn
          v-if="formingInvitableTeams.length > 0"
          color="primary"
          variant="flat"
          size="small"
          rounded="lg"
          prepend-icon="mdi-account-plus-outline"
          class="font-weight-bold"
          @click="openInviteDialog(formingInvitableTeams[0])"
        >
          {{ $t('gpms.teams.inviteStudentBtn') }}
        </v-btn>
      </div>

      <v-card v-if="invitations.length === 0" class="gpms-card pa-10 text-center" elevation="0">
        <v-avatar color="surface-variant" size="72" class="mb-3">
          <v-icon size="36" color="primary">mdi-email-outline</v-icon>
        </v-avatar>
        <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.teams.noInvitationsTitle') }}</h3>
        <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.teams.noInvitationsSubtitle') }}</p>
      </v-card>

      <v-row v-else>
        <v-col v-for="inv in invitations" :key="inv.id" cols="12" md="6">
          <v-card class="gpms-card h-100 d-flex flex-column overflow-hidden" elevation="0">
            <div class="pa-4 pb-3 gpms-card-top">
              <div class="gpms-card-header">
                <v-chip size="small" variant="flat" label class="gpms-id-chip">
                  {{ $t('gpms.teams.teamBadge', { id: inv.fk_team }) }}
                </v-chip>
                <v-chip
                  size="small"
                  :color="getInvitationStatusMeta(inv.status).color"
                  variant="tonal"
                  label
                  class="font-weight-bold"
                >
                  <v-icon start size="14">{{ getInvitationStatusMeta(inv.status).icon }}</v-icon>
                  {{ getInvitationStatusMeta(inv.status).label }}
                </v-chip>
              </div>
              <div class="font-weight-bold text-body-1 mt-2">{{ inv.project_title || inv.team_label }}</div>
            </div>

            <v-card-text class="pa-4 flex-grow-1">
              <div class="gpms-meta-row">
                <span class="gpms-meta-row__label">{{ $t('gpms.teams.invitedStudentLabel') }}</span>
                <span class="gpms-meta-row__value">
                  {{ inv.invited_student_name }}
                  <span v-if="inv.invited_student_academic_no" class="text-caption text-medium-emphasis gpms-ltr-token ms-1">
                    ({{ inv.invited_student_academic_no }})
                  </span>
                </span>
              </div>
              <div class="gpms-meta-row">
                <span class="gpms-meta-row__label">{{ $t('gpms.teams.invitedByLabel') }}</span>
                <span class="gpms-meta-row__value">{{ inv.invited_by_name || $t('gpms.common.unspecified') }}</span>
              </div>
              <div v-if="inv.message" class="gpms-inner-panel text-body-2 mt-3">
                {{ inv.message }}
              </div>
            </v-card-text>

            <template v-if="Number(inv.status) === 1">
              <v-divider />
              <div class="pa-3 d-flex align-center justify-end flex-wrap ga-2">
                <v-btn
                  v-if="isInvitedStudent(inv)"
                  color="success"
                  variant="flat"
                  size="small"
                  rounded="lg"
                  prepend-icon="mdi-check"
                  class="font-weight-bold"
                  :loading="actionLoading"
                  @click="respondToInvitation(inv, 'accept')"
                >
                  {{ $t('gpms.teams.acceptInviteBtn') }}
                </v-btn>
                <v-btn
                  v-if="isInvitedStudent(inv)"
                  color="error"
                  variant="tonal"
                  size="small"
                  rounded="lg"
                  prepend-icon="mdi-close"
                  class="font-weight-bold"
                  :loading="actionLoading"
                  @click="respondToInvitation(inv, 'decline')"
                >
                  {{ $t('gpms.teams.declineInviteBtn') }}
                </v-btn>
                <v-btn
                  v-if="canCancelInvitation(inv)"
                  color="warning"
                  variant="tonal"
                  size="small"
                  rounded="lg"
                  prepend-icon="mdi-cancel"
                  class="font-weight-bold"
                  :loading="actionLoading"
                  @click="respondToInvitation(inv, 'cancel')"
                >
                  {{ $t('gpms.teams.cancelInviteBtn') }}
                </v-btn>
              </div>
            </template>
          </v-card>
        </v-col>
      </v-row>
    </template>

    <!-- Empty State -->
    <v-card v-else-if="filteredTeams.length === 0" class="gpms-card pa-10 text-center" elevation="0">
      <v-avatar color="surface-variant" size="72" class="mb-3">
        <v-icon size="36" color="primary">mdi-account-group-outline</v-icon>
      </v-avatar>
      <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ $t('gpms.teams.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis mb-0">{{ $t('gpms.teams.emptySubtitle') }}</p>
    </v-card>

    <!-- TEAMS GRID (VQA-005 & Simplification #5: 2-badge header, readable text supervisor row) -->
    <v-row v-else>
      <v-col cols="12" sm="6" lg="4" v-for="team in filteredTeams" :key="team.id">
        <v-card class="team-card gpms-card h-100 d-flex flex-column overflow-hidden" elevation="0">
          <!-- Card Header: Luminous tinted band + Sky Team ID + Semantic Status -->
          <div class="pa-4 pb-3 gpms-card-top">
            <div class="gpms-card-header">
              <v-chip size="small" variant="flat" label class="gpms-id-chip">
                {{ $t('gpms.teams.teamBadge', { id: team.id }) }}
              </v-chip>
              <GPMSStatusBadge domain="team" :value="team.status" :label="team.status_label" />
            </div>
            <div v-if="team.section_name || team.branch_name" class="text-caption text-medium-emphasis font-weight-medium mt-2">
              <v-icon size="14" color="primary" class="me-1">mdi-domain</v-icon>
              {{ team.section_name || team.branch_name }}
            </div>
          </div>

          <!-- Card Body -->
          <v-card-text class="pa-4 flex-grow-1 d-flex flex-column">
            <!-- Project Reference -->
            <div class="mb-3">
              <div class="text-caption text-medium-emphasis mb-1">
                {{ $t('gpms.teams.linkedProject', { number: team.project_number }) }}
              </div>
              <div class="font-weight-bold text-body-2 text-on-surface d-flex align-start ga-2">
                <v-icon size="16" color="primary" class="mt-1 flex-shrink-0">mdi-lightbulb-outline</v-icon>
                <span class="team-project-title">{{ team.project_title || $t('gpms.teams.projectFallback', { id: team.fk_project }) }}</span>
              </div>
            </div>

            <!-- Capacity Progress (clean inline bar, no nested card box) -->
            <div class="mb-3">
              <div class="d-flex justify-space-between align-center text-caption font-weight-bold mb-1">
                <span class="text-medium-emphasis">{{ $t('gpms.teams.memberQuota', { min: team.min_size_at_creation }) }}</span>
                <span :class="team.active_members_count >= team.capacity_snapshot ? 'text-success' : 'text-primary'">
                  {{ $t('gpms.teams.memberCountOf', { active: team.active_members_count || 0, max: team.capacity_snapshot || 5 }) }}
                </span>
              </div>
              <div class="gpms-progress-wrap">
                <v-progress-linear
                  :model-value="((team.active_members_count || 0) / (team.capacity_snapshot || 5)) * 100"
                  :color="team.active_members_count >= team.min_size_at_creation ? 'success' : 'warning'"
                  bg-color="surface-variant"
                  height="7"
                  rounded
                />
              </div>
            </div>

            <!-- Representative & Supervisor Info (clean readable metadata rows — never clipped chips!) -->
            <div class="mt-auto">
              <div class="gpms-meta-row">
                <span class="gpms-meta-row__label">
                  <v-icon size="14" color="warning">mdi-crown-outline</v-icon>
                  {{ $t('gpms.teams.representative') }}
                </span>
                <span class="gpms-meta-row__value">
                  {{ team.representative_name || $t('gpms.common.unspecified') }}
                </span>
              </div>

              <div class="gpms-meta-row">
                <span class="gpms-meta-row__label">
                  <v-icon size="14" :color="team.fk_supervisor_employee_id ? 'primary' : 'warning'">
                    {{ team.fk_supervisor_employee_id ? 'mdi-account-tie-outline' : 'mdi-alert-circle-outline' }}
                  </v-icon>
                  {{ $t('gpms.teams.supervisor') }}
                </span>
                <span
                  class="gpms-meta-row__value"
                  :class="team.fk_supervisor_employee_id && team.supervisor_name ? 'text-on-surface' : 'text-warning'"
                >
                  {{ team.fk_supervisor_employee_id && team.supervisor_name ? team.supervisor_name : $t('gpms.teams.pendingAssignment') }}
                </span>
              </div>
            </div>

            <div v-if="team.decision_reason" class="text-caption text-medium-emphasis gpms-inner-panel mt-3">
              {{ team.decision_reason }}
            </div>
          </v-card-text>

          <v-divider />

          <!-- Action Footer -->
          <div class="pa-3 d-flex align-center justify-space-between flex-wrap ga-2">
            <v-btn
              variant="tonal"
              color="primary"
              size="small"
              prepend-icon="mdi-account-multiple"
              class="font-weight-bold rounded-lg"
              @click="openTeamDetails(team)"
            >
              {{ $t('gpms.teams.membersAndOps', { count: team.active_members_count || 0 }) }}
            </v-btn>

            <div class="d-flex align-center flex-wrap ga-1">
              <v-btn
                v-if="canStudentActOnTeams && !hasActiveTeam && team.status === 1 && !team.is_full"
                color="primary"
                variant="tonal"
                size="small"
                class="font-weight-bold rounded-lg"
                prepend-icon="mdi-account-plus"
                @click="requestDirectJoinTeam(team)"
              >
                {{ $t('gpms.teams.directJoin') }}
              </v-btn>

              <v-btn
                v-if="canStudentActOnTeams && isStudentRepresentative(team) && team.status === 1 && team.active_members_count >= team.min_size_at_creation"
                color="primary"
                variant="flat"
                size="small"
                class="font-weight-bold rounded-lg"
                prepend-icon="mdi-send-check"
                @click="submitTeamForApproval(team)"
              >
                {{ $t('gpms.teams.submitForApproval') }}
              </v-btn>

              <v-chip
                v-else-if="canStudentActOnTeams && isStudentRepresentative(team) && team.status === 1 && team.active_members_count < team.min_size_at_creation"
                color="warning"
                variant="tonal"
                size="small"
                label
                prepend-icon="mdi-account-alert-outline"
                class="font-weight-bold"
              >
                {{ $t('gpms.teams.memberQuota', { min: team.min_size_at_creation }) }}
              </v-chip>

              <v-btn
                v-if="canManageTeams && team.status === 2"
                color="warning"
                variant="flat"
                size="small"
                class="font-weight-bold rounded-lg"
                prepend-icon="mdi-domain"
                @click="openAssignSectionDialog(team)"
              >
                {{ $t('gpms.teams.assignSection') }}
              </v-btn>

              <v-btn
                v-if="canManageTeams && team.status === 3"
                color="success"
                variant="flat"
                size="small"
                class="font-weight-bold rounded-lg"
                prepend-icon="mdi-check-decagram"
                @click="openApproveDialog(team)"
              >
                {{ $t('gpms.teams.approveAssignSupervisor') }}
              </v-btn>

              <v-btn
                v-if="canManageTeams && [4, 5].includes(team.status)"
                color="primary"
                variant="tonal"
                size="small"
                class="font-weight-bold rounded-lg"
                prepend-icon="mdi-account-switch-outline"
                @click="openReassignSupervisorDialog(team)"
              >
                {{ $t('gpms.teams.reassignSupervisorBtn') }}
              </v-btn>

              <v-btn
                v-if="canManageTeams && (team.status === 3 || team.status === 2)"
                color="error"
                variant="tonal"
                size="small"
                class="font-weight-bold rounded-lg"
                @click="openRejectDialog(team)"
              >
                {{ $t('gpms.teams.reject') }}
              </v-btn>
            </div>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- 1. TEAM DETAILS & WORKFLOW ACTIONS MODAL (Core CustomDialog — VQA-016) -->
    <custom-dialog
      v-model="detailsDialog"
      :title="selectedTeam ? $t('gpms.teams.teamProfileTitle', { id: selectedTeam.id, title: selectedTeam.project_title }) : ''"
      width="760"
      height="auto"
    >
      <template v-if="selectedTeam">
        <div class="gpms-card-header mb-4">
          <div class="min-w-0">
            <h3 class="text-subtitle-1 font-weight-bold mb-1">{{ selectedTeam.project_title }}</h3>
            <span class="text-caption text-medium-emphasis">
              {{ selectedTeam.branch_name }} · {{ selectedTeam.section_name }} · {{ $t('gpms.teams.academicYearLabel', { year: selectedTeam.academic_year_name }) }}
            </span>
          </div>
          <GPMSStatusBadge domain="team" :value="selectedTeam.status" :label="selectedTeam.status_label" size="default" />
        </div>

        <GPMSWorkflowTimeline domain="team" :current="selectedTeam.status" :aria-label="$t('gpms.teams.workflowAria')" class="mb-4" />

        <h4 class="text-subtitle-2 font-weight-bold text-primary mb-2">
          <v-icon start size="18">mdi-account-multiple-outline</v-icon>
          {{ $t('gpms.teams.registeredMembers', { count: selectedTeamMembers.length }) }}
        </h4>

        <div v-if="detailsLoading" class="py-4 text-center text-caption text-medium-emphasis border rounded-lg mb-4">
          <v-progress-circular indeterminate size="20" width="2" color="primary" class="me-2" />
          {{ $t('gpms.teams.loadingMembers') }}
        </div>

        <div v-else-if="selectedTeamMembers.length === 0" class="py-4 px-3 text-center text-caption text-medium-emphasis border rounded-lg mb-4">
          {{ $t('gpms.teams.noMembersYet') }}
        </div>

        <v-list v-else class="pa-0 border rounded-lg overflow-hidden mb-4">
          <v-list-item v-for="m in selectedTeamMembers" :key="m.id" class="border-b py-3">
            <template v-slot:prepend>
              <v-avatar :color="m.is_representative ? 'warning' : 'primary'" variant="tonal" size="38" class="me-3">
                <v-icon :color="m.is_representative ? 'warning' : 'primary'">
                  {{ m.is_representative ? 'mdi-crown' : 'mdi-account' }}
                </v-icon>
              </v-avatar>
            </template>

            <v-list-item-title class="font-weight-bold text-body-2">
              {{ m.student_name }}
              <span class="text-caption text-medium-emphasis font-mono ms-1 gpms-ltr-token">({{ m.academic_no }})</span>
              <v-chip v-if="m.is_representative" size="x-small" color="warning" variant="tonal" label class="ms-2 font-weight-bold">
                {{ $t('gpms.teams.representative').replace(':', '') }}
              </v-chip>
            </v-list-item-title>
            <v-list-item-subtitle class="text-caption text-medium-emphasis">
              {{ m.specialization_name || m.section_name || '' }} —
              {{ $t('gpms.teams.joinedLabel', { date: formatDateOrFallback(m.joined_at) }) }}
            </v-list-item-subtitle>

            <template v-slot:append>
              <div class="d-flex align-center ga-2 flex-wrap justify-end">
                <v-btn
                  v-if="(isStudentRepresentative(selectedTeam) || canManageTeams) && m.status === 1 && !m.is_representative && ![6, 7, 8].includes(selectedTeam.status)"
                  size="x-small"
                  color="warning"
                  variant="tonal"
                  prepend-icon="mdi-crown-outline"
                  class="font-weight-bold"
                  :loading="actionLoading"
                  @click="requestTransferRepresentative(selectedTeam, m)"
                >
                  {{ $t('gpms.teams.transferRepBtn') }}
                </v-btn>
                <v-chip size="x-small" :color="m.status === 1 ? 'success' : 'secondary'" variant="tonal" label>
                  {{ m.status_label || (m.status === 1 ? $t('gpms.teams.activeMember') : $t('gpms.teams.withdrawnMember')) }}
                </v-chip>
              </div>
            </template>
          </v-list-item>
        </v-list>

        <!-- Team Decision History -->
        <div v-if="selectedTeamDecisions.length" class="mb-4">
          <h4 class="text-subtitle-2 font-weight-bold text-primary mb-2">
            <v-icon start size="18">mdi-history</v-icon>
            {{ $t('gpms.teams.decisionHistoryTitle') }}
          </h4>
          <v-alert
            v-for="dec in selectedTeamDecisions"
            :key="dec.id"
            :type="dec.decision === 1 ? 'success' : (dec.decision === 3 ? 'warning' : 'error')"
            variant="tonal"
            density="compact"
            rounded="lg"
            class="mb-2 text-caption"
          >
            <div class="d-flex justify-space-between align-center flex-wrap ga-1">
              <strong>{{ dec.actor_name || $t('gpms.common.system') }} — {{ dec.decision_label }}</strong>
              <span class="text-medium-emphasis gpms-date">{{ formatDateOrFallback(dec.created_at) }}</span>
            </div>
            <div v-if="dec.reason" class="mt-1">{{ dec.reason }}</div>
          </v-alert>
        </div>

        <!-- Student & Lifecycle Operations -->
        <div v-if="canStudentActOnTeams || canManageTeams" class="gpms-inner-panel">
          <div class="text-subtitle-2 font-weight-bold text-primary mb-3">{{ $t('gpms.teams.availableOps') }}</div>
          <div class="d-flex flex-wrap ga-2">
            <v-btn
              v-if="(isStudentRepresentative(selectedTeam) || canManageTeams) && selectedTeam.status === 1 && !selectedTeam.is_full"
              color="primary"
              variant="tonal"
              size="small"
              rounded="lg"
              prepend-icon="mdi-email-fast-outline"
              class="font-weight-bold"
              @click="openInviteDialog(selectedTeam)"
            >
              {{ $t('gpms.teams.inviteStudentBtn') }}
            </v-btn>

            <v-btn
              v-if="canStudentActOnTeams && isStudentRepresentative(selectedTeam) && selectedTeam.status === 1 && selectedTeam.active_members_count >= selectedTeam.min_size_at_creation"
              color="primary"
              variant="flat"
              size="small"
              rounded="lg"
              prepend-icon="mdi-send-check"
              class="font-weight-bold"
              @click="submitTeamForApproval(selectedTeam)"
            >
              {{ $t('gpms.teams.submitForApproval') }}
            </v-btn>

            <v-btn
              v-if="canStudentActOnTeams && isStudentInTeam(selectedTeam) && [1, 2, 3].includes(selectedTeam.status)"
              color="error"
              variant="outlined"
              size="small"
              rounded="lg"
              prepend-icon="mdi-exit-run"
              class="font-weight-bold"
              @click="requestWithdrawDirectly(selectedTeam)"
            >
              {{ $t('gpms.teams.directWithdrawBtn') }}
            </v-btn>

            <v-btn
              v-if="canStudentActOnTeams && !hasActiveTeam && [2, 3, 4, 5].includes(selectedTeam.status) && !selectedTeam.is_full"
              color="primary"
              variant="flat"
              size="small"
              rounded="lg"
              prepend-icon="mdi-account-plus-outline"
              class="font-weight-bold"
              @click="openJoinRequestDialog(selectedTeam)"
            >
              {{ $t('gpms.teams.submitJoinReqBtn') }}
            </v-btn>

            <v-btn
              v-if="canStudentActOnTeams && isStudentInTeam(selectedTeam) && [4, 5].includes(selectedTeam.status)"
              color="warning"
              variant="flat"
              size="small"
              rounded="lg"
              prepend-icon="mdi-account-minus-outline"
              class="font-weight-bold"
              @click="openWithdrawalRequestDialog(selectedTeam)"
            >
              {{ $t('gpms.teams.submitWithdrawReqBtn') }}
            </v-btn>

            <v-btn
              v-if="canManageTeams && [4, 5].includes(selectedTeam.status)"
              color="primary"
              variant="tonal"
              size="small"
              rounded="lg"
              prepend-icon="mdi-account-switch-outline"
              class="font-weight-bold"
              @click="openReassignSupervisorDialog(selectedTeam)"
            >
              {{ $t('gpms.teams.reassignSupervisorBtn') }}
            </v-btn>

            <v-btn
              v-if="canManageTeams && [4, 5].includes(selectedTeam.status)"
              color="success"
              variant="flat"
              size="small"
              rounded="lg"
              prepend-icon="mdi-archive-check-outline"
              class="font-weight-bold"
              @click="openCompleteProjectDialog(selectedTeam)"
            >
              {{ $t('gpms.teams.completeArchiveBtn') }}
            </v-btn>
          </div>
        </div>
      </template>

      <template #actions>
        <v-btn variant="text" @click="detailsDialog = false">{{ $t('gpms.common.close') }}</v-btn>
      </template>
    </custom-dialog>

    <!-- 2. ASSIGN RESPONSIBLE SECTION DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="assignSectionDialog"
      :title="selectedTeam ? $t('gpms.teams.assignSectionTitle', { id: selectedTeam.id }) : ''"
      width="520"
      height="auto"
    >
      <template v-if="selectedTeam">
        <p class="text-body-2 text-medium-emphasis mb-4">{{ $t('gpms.teams.assignSectionHelp') }}</p>
        <v-alert
          v-if="availableSectionsForTeam.length === 0"
          type="warning"
          variant="tonal"
          density="compact"
          rounded="lg"
          class="mb-3 text-caption"
        >
          {{ $t('gpms.teams.noSectionsAvailable') }}
        </v-alert>
        <v-select
          v-model="selectedSectionId"
          :items="availableSectionsForTeam"
          :item-title="(s) => pickLocalized(s, 'name', $i18n.locale)"
          item-value="id"
          :label="$t('gpms.teams.responsibleSectionLabel')"
          :no-data-text="$t('gpms.teams.noSectionsAvailable')"
          variant="outlined"
          density="compact"
          rounded="lg"
          class="mb-3"
        ></v-select>
        <v-textarea
          v-model="assignSectionReason"
          :label="$t('gpms.teams.routingNotesLabel')"
          variant="outlined"
          density="compact"
          rows="2"
          rounded="lg"
        ></v-textarea>
      </template>

      <template #actions>
        <v-btn variant="text" @click="assignSectionDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn
          color="warning"
          variant="flat"
          rounded="lg"
          class="font-weight-bold px-6"
          :disabled="!selectedSectionId"
          :loading="actionLoading"
          @click="submitAssignSection"
        >
          {{ $t('gpms.teams.confirmSectionBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- 3. APPROVE TEAM & ASSIGN SUPERVISOR DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="approveDialog"
      :title="selectedTeam ? $t('gpms.teams.approveTeamTitle', { id: selectedTeam.id }) : ''"
      width="560"
      height="auto"
    >
      <template v-if="selectedTeam">
        <p class="text-body-2 text-medium-emphasis mb-4">{{ $t('gpms.teams.approveTeamHelp') }}</p>
        <v-select
          v-model="supervisorId"
          :items="enrichedSupervisors"
          item-title="displayLabel"
          item-value="employee_id"
          :label="$t('gpms.teams.chooseSupervisorLabel')"
          variant="outlined"
          density="compact"
          class="mb-3"
          rounded="lg"
        >
          <template #item="{ props: itemProps, item }">
            <v-list-item v-bind="itemProps" :title="undefined">
              <v-list-item-title class="font-weight-bold text-body-2 d-flex align-center justify-space-between ga-2">
                <span>{{ item.raw.full_name_ar }}</span>
                <v-chip
                  size="x-small"
                  :color="item.raw.isFull ? 'error' : item.raw.activeCount > 0 ? 'warning' : 'success'"
                  variant="tonal"
                  label
                  class="font-weight-bold flex-shrink-0"
                >
                  {{
                    item.raw.isFull
                      ? $t('gpms.teams.supervisorFullBadge', { active: item.raw.activeCount, max: item.raw.maxLimit })
                      : $t('gpms.teams.supervisorWorkload', { active: item.raw.activeCount, max: item.raw.maxLimit })
                  }}
                </v-chip>
              </v-list-item-title>
              <v-list-item-subtitle v-if="item.raw.departmentText" class="text-caption text-medium-emphasis">
                {{ item.raw.departmentText }}
              </v-list-item-subtitle>
            </v-list-item>
          </template>
          <template #selection="{ item }">
            <div class="d-flex align-center ga-2 flex-wrap">
              <span class="font-weight-medium">{{ item.raw.full_name_ar }}</span>
              <span v-if="item.raw.departmentText" class="text-caption text-medium-emphasis">
                ({{ item.raw.departmentText }})
              </span>
              <v-chip
                size="x-small"
                :color="item.raw.isFull ? 'error' : item.raw.activeCount > 0 ? 'warning' : 'success'"
                variant="tonal"
                label
                class="font-weight-bold"
              >
                {{
                  item.raw.isFull
                    ? $t('gpms.teams.supervisorFullBadge', { active: item.raw.activeCount, max: item.raw.maxLimit })
                    : $t('gpms.teams.supervisorWorkload', { active: item.raw.activeCount, max: item.raw.maxLimit })
                }}
              </v-chip>
            </div>
          </template>
        </v-select>
        <v-textarea
          v-model="approveReason"
          :label="$t('gpms.teams.approvalNotesLabel')"
          variant="outlined"
          density="compact"
          rows="2"
          rounded="lg"
        ></v-textarea>
      </template>

      <template #actions>
        <v-btn variant="text" @click="approveDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="success" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitApproveTeam">
          {{ $t('gpms.teams.confirmApproveBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- 3B. REASSIGN SUPERVISOR DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="reassignDialog"
      :title="selectedTeam ? $t('gpms.teams.reassignSupervisorTitle', { id: selectedTeam.id }) : ''"
      width="560"
      height="auto"
    >
      <template v-if="selectedTeam">
        <p class="text-body-2 text-medium-emphasis mb-3">{{ $t('gpms.teams.reassignSupervisorHelp') }}</p>
        <div class="gpms-inner-panel mb-3 text-caption d-flex align-center justify-space-between flex-wrap ga-2">
          <span class="text-medium-emphasis font-weight-bold">{{ $t('gpms.teams.currentSupervisorLabel') }}</span>
          <span class="font-weight-bold text-on-surface">
            {{ selectedTeam.supervisor_name || $t('gpms.common.unspecified') }}
          </span>
        </div>
        <v-select
          v-model="reassignSupervisorId"
          :items="enrichedSupervisors"
          item-title="displayLabel"
          item-value="employee_id"
          :label="$t('gpms.teams.newSupervisorLabel')"
          variant="outlined"
          density="compact"
          class="mb-3"
          rounded="lg"
        >
          <template #item="{ props: itemProps, item }">
            <v-list-item
              v-bind="itemProps"
              :title="undefined"
              :disabled="item.raw.employee_id === selectedTeam.fk_supervisor_employee_id"
            >
              <v-list-item-title class="font-weight-bold text-body-2 d-flex align-center justify-space-between ga-2">
                <span>{{ item.raw.full_name_ar }}</span>
                <v-chip
                  size="x-small"
                  :color="item.raw.isFull ? 'error' : item.raw.activeCount > 0 ? 'warning' : 'success'"
                  variant="tonal"
                  label
                  class="font-weight-bold flex-shrink-0"
                >
                  {{
                    item.raw.isFull
                      ? $t('gpms.teams.supervisorFullBadge', { active: item.raw.activeCount, max: item.raw.maxLimit })
                      : $t('gpms.teams.supervisorWorkload', { active: item.raw.activeCount, max: item.raw.maxLimit })
                  }}
                </v-chip>
              </v-list-item-title>
              <v-list-item-subtitle v-if="item.raw.departmentText" class="text-caption text-medium-emphasis">
                {{ item.raw.departmentText }}
              </v-list-item-subtitle>
            </v-list-item>
          </template>
          <template #selection="{ item }">
            <div class="d-flex align-center ga-2 flex-wrap">
              <span class="font-weight-medium">{{ item.raw.full_name_ar }}</span>
              <span v-if="item.raw.departmentText" class="text-caption text-medium-emphasis">
                ({{ item.raw.departmentText }})
              </span>
              <v-chip
                size="x-small"
                :color="item.raw.isFull ? 'error' : item.raw.activeCount > 0 ? 'warning' : 'success'"
                variant="tonal"
                label
                class="font-weight-bold"
              >
                {{
                  item.raw.isFull
                    ? $t('gpms.teams.supervisorFullBadge', { active: item.raw.activeCount, max: item.raw.maxLimit })
                    : $t('gpms.teams.supervisorWorkload', { active: item.raw.activeCount, max: item.raw.maxLimit })
                }}
              </v-chip>
            </div>
          </template>
        </v-select>
        <v-textarea
          v-model="reassignReason"
          :label="$t('gpms.teams.reassignReasonLabel')"
          variant="outlined"
          density="compact"
          rows="3"
          rounded="lg"
        ></v-textarea>
      </template>

      <template #actions>
        <v-btn variant="text" @click="reassignDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitReassignSupervisor">
          {{ $t('gpms.teams.confirmReassignBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- 4. REJECT TEAM DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="rejectDialog"
      :title="selectedTeam ? $t('gpms.teams.rejectTeamTitle', { id: selectedTeam.id }) : ''"
      width="500"
      height="auto"
    >
      <v-textarea
        v-if="selectedTeam"
        v-model="rejectReason"
        :label="$t('gpms.teams.rejectReasonLabel')"
        variant="outlined"
        density="compact"
        rows="3"
        rounded="lg"
      ></v-textarea>

      <template #actions>
        <v-btn variant="text" @click="rejectDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="error" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="requestRejectTeamConfirmation">
          {{ $t('gpms.teams.confirmRejectBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- 5. SUBMIT JOIN / WITHDRAWAL REQUEST DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="memberRequestDialog"
      :title="selectedTeam ? (memberRequestType === 'join' ? $t('gpms.teams.joinReqTitle', { id: selectedTeam.id }) : $t('gpms.teams.withdrawReqTitle', { id: selectedTeam.id })) : ''"
      width="520"
      height="auto"
    >
      <v-textarea
        v-if="selectedTeam"
        v-model="memberRequestReason"
        :label="memberRequestType === 'join' ? $t('gpms.teams.joinReasonLabel') : $t('gpms.teams.withdrawReasonLabel')"
        variant="outlined"
        density="compact"
        rows="3"
        rounded="lg"
      ></v-textarea>

      <template #actions>
        <v-btn variant="text" @click="memberRequestDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitMemberRequest">
          {{ $t('gpms.teams.sendRequestBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- 6. COMPLETE & ARCHIVE PROJECT DIALOG (Core CustomDialog) -->
    <custom-dialog
      v-model="completeDialog"
      :title="selectedTeam ? $t('gpms.teams.completeDialogTitle', { id: selectedTeam.id }) : ''"
      width="620"
      height="auto"
    >
      <template v-if="selectedTeam">
        <v-text-field
          v-model.number="completeData.final_score"
          :label="$t('gpms.teams.finalScoreLabel')"
          type="number"
          min="0"
          max="100"
          variant="outlined"
          density="compact"
          rounded="lg"
          class="mb-3"
        ></v-text-field>
        <v-textarea
          v-model="completeData.outcome_summary"
          :label="$t('gpms.teams.outcomeSummaryLabel')"
          variant="outlined"
          density="compact"
          rows="3"
          rounded="lg"
          class="mb-3"
        ></v-textarea>
        <v-textarea
          v-model="completeData.recommendations"
          :label="$t('gpms.teams.committeeRecsLabel')"
          variant="outlined"
          density="compact"
          rows="2"
          rounded="lg"
          class="mb-3"
        ></v-textarea>
        <v-combobox
          v-model="completeData.methodologies"
          :label="$t('gpms.teams.methodologiesLabel')"
          :placeholder="$t('gpms.teams.methodologiesPlaceholder')"
          :hint="$t('gpms.teams.methodologiesHint')"
          persistent-hint
          multiple
          chips
          closable-chips
          variant="outlined"
          density="compact"
          rounded="lg"
          class="mb-3"
        ></v-combobox>
        <v-file-input
          v-model="completeSummaryFile"
          :label="$t('gpms.teams.summaryFileLabel')"
          :hint="$t('gpms.teams.summaryFileHint')"
          persistent-hint
          accept=".pdf,.doc,.docx,.zip"
          prepend-icon=""
          prepend-inner-icon="mdi-paperclip"
          variant="outlined"
          density="compact"
          rounded="lg"
          show-size
          clearable
        ></v-file-input>
      </template>

      <template #actions>
        <v-btn variant="text" @click="completeDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="success" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitCompleteProject">
          {{ $t('gpms.teams.archiveCompleteBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- 7. SEND TEAM INVITATION DIALOG (P2) -->
    <custom-dialog
      v-model="inviteDialog"
      :title="$t('gpms.teams.inviteDialogTitle')"
      width="540"
      height="auto"
    >
      <v-select
        v-if="formingInvitableTeams.length > 1"
        v-model="inviteForm.fk_team"
        :items="formingInvitableTeams"
        :item-title="(t) => `#${t.id} — ${t.project_title || ''}`"
        item-value="id"
        :label="$t('gpms.teams.selectTeamLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-autocomplete
        v-if="studentsList.length > 1"
        v-model="inviteForm.fk_invited_student_id"
        :items="studentsList"
        :item-title="(s) => `${s.full_name_ar} (${s.academic_no || s.student_id})`"
        item-value="student_id"
        :label="$t('gpms.teams.selectInvitedStudentLabel')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-text-field
        v-else
        v-model.number="inviteForm.fk_invited_student_id"
        :label="$t('gpms.teams.invitedStudentIdLabel')"
        :hint="$t('gpms.teams.invitedStudentIdHint')"
        persistent-hint
        type="number"
        min="1"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-textarea
        v-model="inviteForm.message"
        :label="$t('gpms.teams.inviteMessageLabel')"
        variant="outlined"
        density="compact"
        rows="3"
        rounded="lg"
      />
      <template #actions>
        <v-btn variant="text" @click="inviteDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitSendInvitation">
          {{ $t('gpms.teams.sendInviteBtn') }}
        </v-btn>
      </template>
    </custom-dialog>

    <!-- Core Global ConfirmDialog -->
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
import GPMSStatusBadge from "@/components/gpms/GPMSStatusBadge.vue";
import GPMSWorkflowTimeline from "@/components/gpms/GPMSWorkflowTimeline.vue";
import { getStatusMeta } from "@/utils/gpmsStatus";
import { formatStandardDate, notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  components: { GPMSErrorState, GPMSPageHeader, GPMSStatusBadge, GPMSWorkflowTimeline },
  name: "TeamsManagementView",
  data() {
    return {
      loading: false,
      loadError: false,
      detailsLoading: false,
      actionLoading: false,
      teams: [],
      invitations: [],
      studentsList: [],
      supervisorsList: [],
      sectionsList: [],
      inviteDialog: false,
      inviteForm: {
        fk_team: null,
        fk_invited_student_id: null,
        message: "",
      },
      maxTeamsPerSupervisor: 5,
      currentStudentId: null,
      currentEmployeeId: null,
      isStudentUser: false,
      isSupervisorUser: false,
      activeStatusTab: "all",
      searchQuery: "",
      detailsDialog: false,
      selectedTeam: null,
      selectedTeamDecisions: [],
      approveDialog: false,
      reassignDialog: false,
      rejectDialog: false,
      assignSectionDialog: false,
      selectedSectionId: null,
      assignSectionReason: "",
      supervisorId: null,
      approveReason: "",
      reassignSupervisorId: null,
      reassignReason: "",
      rejectReason: "",
      memberRequestDialog: false,
      memberRequestType: "join",
      memberRequestReason: "",
      completeDialog: false,
      completeSummaryFile: null,
      completeData: {
        final_score: 95,
        outcome_summary: "",
        recommendations: "",
        methodologies: [],
      },
      confirmDialog: false,
      confirmConfig: {
        type: "warning",
        title: "",
        message: "",
        action: null,
      },
    };
  },
  computed: {
    canAddTeam() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("add", "gpms-teams") : false;
    },
    canStudentActOnTeams() {
      return this.canAddTeam && this.isStudentUser;
    },
    hasActiveTeam() {
      if (this.teams.some((t) => t.is_current_user_member === true)) {
        return true;
      }
      if (!this.currentStudentId) return false;
      return this.teams.some((t) =>
        (t.members || []).some((m) => m.fk_student_id === this.currentStudentId && m.status === 1)
      );
    },
    canManageTeams() {
      const authStore = shared.useAuthStore?.();
      return authStore ? authStore.checkPermission("edit", "gpms-teams") : false;
    },
    availableSectionsForTeam() {
      if (this.selectedTeam?.candidate_sections?.length) {
        return this.selectedTeam.candidate_sections;
      }
      return this.sectionsList;
    },
    selectedTeamMembers() {
      return Array.isArray(this.selectedTeam?.members) ? this.selectedTeam.members : [];
    },
    myStudentTeamsCount() {
      return this.teams.filter((t) => this.isStudentInTeam(t)).length;
    },
    myAssignedTeamsCount() {
      if (!this.currentEmployeeId) return 0;
      return this.teams.filter((t) => Number(t.fk_supervisor_employee_id) === Number(this.currentEmployeeId)).length;
    },
    pendingInvitationsCount() {
      return (this.invitations || []).filter((i) => Number(i.status) === 1).length;
    },
    formingInvitableTeams() {
      return (this.teams || []).filter(
        (t) => Number(t.status) === 1 && !t.is_full && (this.isStudentRepresentative(t) || this.canManageTeams)
      );
    },
    supervisorActiveCountsMap() {
      const map = {};
      for (const team of this.teams) {
        if (team.fk_supervisor_employee_id && [4, 5].includes(Number(team.status))) {
          const supId = Number(team.fk_supervisor_employee_id);
          map[supId] = (map[supId] || 0) + 1;
        }
      }
      return map;
    },
    enrichedSupervisors() {
      return (this.supervisorsList || []).map((sup) => {
        const activeCount =
          typeof sup.active_teams_count === "number"
            ? sup.active_teams_count
            : this.supervisorActiveCountsMap[Number(sup.employee_id)] || 0;
        const maxLimit =
          typeof sup.max_teams_limit === "number" && sup.max_teams_limit > 0
            ? sup.max_teams_limit
            : this.maxTeamsPerSupervisor;
        const departmentText = [sup.section_name, sup.specialization_name].filter(Boolean).join(" · ");
        return {
          ...sup,
          activeCount,
          maxLimit,
          isFull: activeCount >= maxLimit,
          departmentText,
          displayLabel: departmentText ? `${sup.full_name_ar} — ${departmentText}` : sup.full_name_ar,
        };
      });
    },
    filteredTeams() {
      return this.teams.filter((t) => {
        if (this.activeStatusTab === "my-team") {
          if (!this.isStudentInTeam(t)) return false;
        } else if (this.activeStatusTab === "my-assigned") {
          if (!this.currentEmployeeId || Number(t.fk_supervisor_employee_id) !== Number(this.currentEmployeeId)) {
            return false;
          }
        } else if (this.activeStatusTab !== "all" && t.status !== parseInt(this.activeStatusTab, 10)) {
          return false;
        }
        if (this.searchQuery) {
          const q = this.searchQuery.toLowerCase();
          const matchId = String(t.id).includes(q);
          const matchProj = t.project_title && t.project_title.toLowerCase().includes(q);
          const matchSup = t.supervisor_name && t.supervisor_name.toLowerCase().includes(q);
          const matchSec = t.section_name && t.section_name.toLowerCase().includes(q);
          if (!matchId && !matchProj && !matchSup && !matchSec) return false;
        }
        return true;
      });
    },
  },
  mounted() {
    this.assignSectionReason = this.$t("gpms.teams.defaultAssignReason");
    this.approveReason = this.$t("gpms.teams.defaultApproveReason");
    this.fetchAllData();
  },
  methods: {
    pickLocalized,
    formatDateOrFallback(value) {
      const formatted = formatStandardDate(value);
      return formatted === "—" ? this.$t("gpms.common.unspecified") : formatted;
    },
    extractSettingNumeric(setting, fallback) {
      if (!setting) return fallback;
      const raw = typeof setting.value === "object" && setting.value !== null && "value" in setting.value
        ? setting.value.value
        : setting.value;
      const parsed = Number(raw);
      return Number.isFinite(parsed) && parsed > 0 ? parsed : fallback;
    },
    async fetchAllData() {
      this.loading = true;
      this.loadError = false;
      try {
        const authStore = shared.useAuthStore?.();
        const canReadSettings = authStore ? authStore.checkPermission("view", "gpms-system-settings") : false;
        const [teamsRes, lookRes, settingsRes, invRes] = await Promise.all([
          shared.api.get("gpms/team/"),
          shared.api.get("gpms/ums-lookups/").catch(() => null),
          canReadSettings ? shared.api.get("gpms/system-setting/").catch(() => null) : Promise.resolve(null),
          shared.api.get("gpms/team-invitation/").catch(() => null),
        ]);
        const items = teamsRes?.data?.data || teamsRes?.data?.results || teamsRes?.data || [];
        this.teams = Array.isArray(items) ? items : [];
        const invItems = invRes?.data?.data || invRes?.data?.results || invRes?.data || [];
        this.invitations = Array.isArray(invItems) ? invItems : [];

        const lookData = lookRes?.data?.data;
        if (lookData) {
          this.supervisorsList = lookData.supervisors || [];
          this.sectionsList = lookData.sections || [];
          this.studentsList = lookData.students || [];
          const stu = lookData.current_user?.student_profile;
          const emp = lookData.current_user?.employee_profile;
          this.currentStudentId = stu?.student_id || null;
          this.isStudentUser = !!stu;
          this.currentEmployeeId = emp?.employee_id || null;
          this.isSupervisorUser = !!(emp && emp.is_supervisor_eligible);
          if (typeof lookData.policies?.max_teams_per_supervisor === "number") {
            this.maxTeamsPerSupervisor = lookData.policies.max_teams_per_supervisor;
          }
        }

        const settingsItems = settingsRes?.data?.data || settingsRes?.data?.results || settingsRes?.data || [];
        if (Array.isArray(settingsItems)) {
          const maxSetting = settingsItems.find((s) => s.key === "MAX_TEAMS_PER_SUPERVISOR");
          if (maxSetting) {
            this.maxTeamsPerSupervisor = this.extractSettingNumeric(maxSetting, this.maxTeamsPerSupervisor);
          }
        }
      } catch (err) {
        console.error("Error fetching teams", err);
        this.loadError = true;
        this.showToast(this.$t("gpms.teams.fetchError"), "error");
      } finally {
        this.loading = false;
      }
    },
    isStudentInTeam(team) {
      if (!team) return false;
      if (typeof team.is_current_user_member === "boolean") {
        return team.is_current_user_member;
      }
      if (!this.currentStudentId) return false;
      return (team.members || []).some((m) => m.fk_student_id === this.currentStudentId && m.status === 1);
    },
    isStudentRepresentative(team) {
      if (!team) return false;
      if (typeof team.is_current_user_representative === "boolean") {
        return team.is_current_user_representative;
      }
      if (!this.currentStudentId) return false;
      return (team.members || []).some(
        (m) => m.fk_student_id === this.currentStudentId && m.status === 1 && m.is_representative
      );
    },
    getStatusCount(statusNum) {
      return this.teams.filter((t) => t.status === statusNum).length;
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
    async openTeamDetails(team) {
      this.selectedTeam = { ...team, members: Array.isArray(team.members) ? team.members : [] };
      this.selectedTeamDecisions = [];
      this.detailsDialog = true;
      this.detailsLoading = true;
      try {
        const [res, decRes] = await Promise.all([
          shared.api.get(`gpms/team/${team.id}/`).catch(() => null),
          shared.api.get(`gpms/team/${team.id}/decision-logs/`).catch(() => null),
        ]);
        const detailPayload = res?.data?.data || (res?.data && res.data.id ? res.data : null);
        let members = res?.data?.data?.members || res?.data?.members || detailPayload?.members || [];
        if (!Array.isArray(members)) {
          members = [];
        }

        const mergedTeam = detailPayload ? { ...team, ...detailPayload, members } : { ...this.selectedTeam, members };
        const expectedCount = Number(mergedTeam.active_members_count ?? team.active_members_count ?? 0);

        if (members.length === 0 && expectedCount > 0) {
          const fallbackRes = await shared.api.get(`gpms/team-member/?fk_team=${team.id}`).catch(() => null);
          const fallbackItems =
            fallbackRes?.data?.data || fallbackRes?.data?.results || fallbackRes?.data || [];
          if (Array.isArray(fallbackItems) && fallbackItems.length > 0) {
            mergedTeam.members = fallbackItems.filter((m) => Number(m.fk_team) === Number(team.id));
            if (mergedTeam.members.length === 0) {
              mergedTeam.members = fallbackItems;
            }
          } else {
            const actionRes = await shared.api.get(`gpms/team/${team.id}/members/`).catch(() => null);
            const actionItems = actionRes?.data?.data || actionRes?.data?.results || actionRes?.data || [];
            if (Array.isArray(actionItems) && actionItems.length > 0) {
              mergedTeam.members = actionItems;
            }
          }
        }

        this.selectedTeam = mergedTeam;
        const decItems = decRes?.data?.data || decRes?.data?.results || [];
        this.selectedTeamDecisions = Array.isArray(decItems) ? decItems : [];
      } catch (e) {
        console.error("Error loading team details", e);
      } finally {
        this.detailsLoading = false;
      }
    },
    requestTransferRepresentative(team, member) {
      this.openConfirm({
        type: "warning",
        title: this.$t("gpms.teams.confirmTransferRepTitle"),
        message: this.$t("gpms.teams.confirmTransferRepMsg", {
          name: member.student_name || `#${member.fk_student_id}`,
        }),
        action: () => this.transferRepresentative(team, member),
      });
    },
    async transferRepresentative(team, member) {
      this.actionLoading = true;
      try {
        const res = await shared.api.post(`gpms/team/${team.id}/transfer-representative/`, {
          member_id: member.id,
        });
        if (res?.data?.data) {
          this.selectedTeam = res.data.data;
        }
        this.showToast(this.$t("gpms.teams.transferRepSuccess"), "success");
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.teams.fetchError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    openAssignSectionDialog(team) {
      this.selectedTeam = team;
      this.selectedSectionId = team.candidate_sections?.[0]?.id || this.sectionsList[0]?.id || null;
      this.assignSectionReason = this.$t("gpms.teams.defaultAssignReason");
      this.assignSectionDialog = true;
    },
    async submitAssignSection() {
      if (!this.selectedSectionId) {
        this.showToast(this.$t("gpms.teams.sectionRequiredWarning"), "warning");
        return;
      }
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/team/${this.selectedTeam.id}/assign-section/`, {
          fk_section_id: this.selectedSectionId,
          reason: this.assignSectionReason,
        });
        this.showToast(this.$t("gpms.teams.sectionAssignedSuccess"), "success");
        this.assignSectionDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.teams.sectionAssignError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    openApproveDialog(team) {
      this.selectedTeam = team;
      const firstAvailable = this.enrichedSupervisors.find((s) => !s.isFull);
      this.supervisorId =
        team.fk_supervisor_employee_id || firstAvailable?.employee_id || this.enrichedSupervisors[0]?.employee_id || null;
      this.approveReason = this.$t("gpms.teams.defaultApproveReason");
      this.approveDialog = true;
    },
    openReassignSupervisorDialog(team) {
      this.selectedTeam = team;
      const candidate = this.enrichedSupervisors.find(
        (s) => s.employee_id !== team.fk_supervisor_employee_id && !s.isFull
      );
      this.reassignSupervisorId = candidate?.employee_id || null;
      this.reassignReason = "";
      this.reassignDialog = true;
    },
    async submitReassignSupervisor() {
      if (!this.reassignSupervisorId) {
        this.showToast(this.$t("gpms.teams.chooseSupervisorWarning"), "warning");
        return;
      }
      if (Number(this.reassignSupervisorId) === Number(this.selectedTeam?.fk_supervisor_employee_id)) {
        this.showToast(this.$t("gpms.teams.reassignSameSupervisorWarning"), "warning");
        return;
      }
      if (!this.reassignReason || !this.reassignReason.trim()) {
        this.showToast(this.$t("gpms.teams.reassignReasonRequired"), "warning");
        return;
      }
      this.actionLoading = true;
      try {
        const res = await shared.api.post(`gpms/team/${this.selectedTeam.id}/reassign-supervisor/`, {
          new_supervisor_id: this.reassignSupervisorId,
          reason: this.reassignReason.trim(),
        });
        if (res?.data?.data && this.detailsDialog) {
          this.selectedTeam = res.data.data;
        }
        this.showToast(this.$t("gpms.teams.reassignSuccess"), "success");
        this.reassignDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.teams.reassignError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    openRejectDialog(team) {
      this.selectedTeam = team;
      this.rejectReason = "";
      this.rejectDialog = true;
    },
    requestRejectTeamConfirmation() {
      if (!this.rejectReason || !this.rejectReason.trim()) {
        this.showToast(this.$t("gpms.teams.rejectReasonRequired"), "warning");
        return;
      }
      this.openConfirm({
        type: "error",
        title: this.$t("gpms.teams.confirmRejectTitle"),
        message: this.$t("gpms.teams.confirmRejectMsg", { id: this.selectedTeam?.id }),
        action: () => this.submitRejectTeam(),
      });
    },
    async submitApproveTeam() {
      if (!this.supervisorId) {
        this.showToast(this.$t("gpms.teams.chooseSupervisorWarning"), "warning");
        return;
      }
      this.actionLoading = true;
      try {
        await shared.api.patch(`gpms/team/${this.selectedTeam.id}/approve/`, {
          supervisor_employee_id: this.supervisorId,
          reason: this.approveReason,
        });
        this.showToast(this.$t("gpms.teams.approvedSuccess"), "success");
        this.approveDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.teams.approveError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    async submitRejectTeam() {
      if (!this.rejectReason || !this.rejectReason.trim()) {
        this.showToast(this.$t("gpms.teams.rejectReasonRequired"), "warning");
        return;
      }
      this.actionLoading = true;
      try {
        await shared.api.patch(`gpms/team/${this.selectedTeam.id}/reject/`, {
          reason: this.rejectReason.trim(),
        });
        this.showToast(this.$t("gpms.teams.rejectedSuccess"), "info");
        this.rejectDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.teams.rejectError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    requestDirectJoinTeam(team) {
      this.openConfirm({
        type: "info",
        title: this.$t("gpms.teams.confirmDirectJoinTitle"),
        message: this.$t("gpms.teams.confirmDirectJoinMsg", {
          id: team.id,
          title: team.project_title || this.$t("gpms.teams.projectFallback", { id: team.fk_project }),
        }),
        action: () => this.directJoinTeam(team),
      });
    },
    async directJoinTeam(team) {
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/team/${team.id}/direct-join/`, {});
        this.showToast(this.$t("gpms.teams.directJoinSuccess"), "success");
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.teams.directJoinError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    async submitTeamForApproval(team) {
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/team/${team.id}/submit-for-approval/`, {});
        this.showToast(this.$t("gpms.teams.submittedApprovalSuccess"), "success");
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.teams.submittedApprovalError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    requestWithdrawDirectly(team) {
      this.openConfirm({
        type: "warning",
        title: this.$t("gpms.teams.confirmDirectWithdrawTitle"),
        message: this.$t("gpms.teams.confirmDirectWithdrawMsg", { id: team.id }),
        action: () => this.withdrawDirectly(team),
      });
    },
    async withdrawDirectly(team) {
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/team/${team.id}/withdraw-direct/`, {
          reason: this.$t("gpms.teams.directWithdrawBtn"),
        });
        this.showToast(this.$t("gpms.teams.directWithdrawSuccess"), "info");
        this.detailsDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.teams.directWithdrawError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    openJoinRequestDialog(team) {
      this.selectedTeam = team;
      this.memberRequestType = "join";
      this.memberRequestReason = "";
      this.memberRequestDialog = true;
    },
    openWithdrawalRequestDialog(team) {
      this.selectedTeam = team;
      this.memberRequestType = "withdrawal";
      this.memberRequestReason = "";
      this.memberRequestDialog = true;
    },
    async submitMemberRequest() {
      if (!this.memberRequestReason) {
        this.showToast(this.$t("gpms.teams.enterReasonsWarning"), "warning");
        return;
      }
      this.actionLoading = true;
      try {
        if (this.memberRequestType === "join") {
          await shared.api.post("gpms/join-request/", {
            fk_team: this.selectedTeam.id,
            reason: this.memberRequestReason,
          });
          this.showToast(this.$t("gpms.teams.joinReqSent"), "success");
        } else {
          await shared.api.post("gpms/withdrawal-request/", {
            fk_team: this.selectedTeam.id,
            reason: this.memberRequestReason,
          });
          this.showToast(this.$t("gpms.teams.withdrawReqSent"), "success");
        }
        this.memberRequestDialog = false;
        this.detailsDialog = false;
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.teams.sendReqError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    openCompleteProjectDialog(team) {
      this.selectedTeam = team;
      this.completeSummaryFile = null;
      this.completeData = {
        final_score: 95,
        outcome_summary: this.$t("gpms.teams.defaultCompleteSummary"),
        recommendations: this.$t("gpms.teams.defaultCompleteRecs"),
        methodologies: [],
      };
      this.completeDialog = true;
    },
    async submitCompleteProject() {
      this.actionLoading = true;
      try {
        const fileObj = Array.isArray(this.completeSummaryFile)
          ? this.completeSummaryFile[0]
          : this.completeSummaryFile;
        const cleanMethodologies = Array.isArray(this.completeData.methodologies)
          ? this.completeData.methodologies.map((m) => String(m || "").trim()).filter(Boolean)
          : [];

        if (fileObj) {
          const formData = new FormData();
          if (this.completeData.final_score !== null && this.completeData.final_score !== "") {
            formData.append("final_score", String(this.completeData.final_score));
          }
          formData.append("outcome_summary", this.completeData.outcome_summary || "");
          formData.append("recommendations", this.completeData.recommendations || "");
          formData.append("methodologies", JSON.stringify(cleanMethodologies));
          formData.append("summary_file", fileObj);
          await shared.api.post(`gpms/team/${this.selectedTeam.id}/complete-project/`, formData, {
            headers: { "Content-Type": "multipart/form-data" },
          });
        } else {
          await shared.api.post(`gpms/team/${this.selectedTeam.id}/complete-project/`, {
            final_score: this.completeData.final_score,
            outcome_summary: this.completeData.outcome_summary,
            recommendations: this.completeData.recommendations,
            methodologies: cleanMethodologies,
          });
        }
        this.showToast(this.$t("gpms.teams.archivedSuccess"), "success");
        this.completeDialog = false;
        this.detailsDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || this.$t("gpms.teams.archiveError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    getStatusLabel(val) {
      return getStatusMeta("team", Number(val), this.$t).label;
    },
    getStatusColor(val) {
      return getStatusMeta("team", Number(val)).color;
    },
    getInvitationStatusMeta(status) {
      const map = {
        1: { color: "warning", icon: "mdi-clock-outline", label: this.$t("gpms.teams.invitationStatuses.1") },
        2: { color: "success", icon: "mdi-check-circle-outline", label: this.$t("gpms.teams.invitationStatuses.2") },
        3: { color: "error", icon: "mdi-close-circle-outline", label: this.$t("gpms.teams.invitationStatuses.3") },
        4: { color: "secondary", icon: "mdi-cancel", label: this.$t("gpms.teams.invitationStatuses.4") },
        5: { color: "secondary", icon: "mdi-timer-off-outline", label: this.$t("gpms.teams.invitationStatuses.5") },
      };
      return map[Number(status)] || { color: "secondary", icon: "mdi-help-circle-outline", label: this.$t("gpms.common.unspecified") };
    },
    isInvitedStudent(inv) {
      return !!(this.currentStudentId && Number(inv.fk_invited_student_id) === Number(this.currentStudentId));
    },
    canCancelInvitation(inv) {
      if (this.canManageTeams) return true;
      const team = this.teams.find((t) => Number(t.id) === Number(inv.fk_team));
      return !!(team && this.isStudentRepresentative(team));
    },
    openInviteDialog(team) {
      this.inviteForm = {
        fk_team: team?.id || this.formingInvitableTeams[0]?.id || null,
        fk_invited_student_id: null,
        message: "",
      };
      this.inviteDialog = true;
    },
    async submitSendInvitation() {
      if (!this.inviteForm.fk_team || !this.inviteForm.fk_invited_student_id) {
        this.showToast(this.$t("gpms.teams.inviteStudentRequired"), "warning");
        return;
      }
      this.actionLoading = true;
      try {
        await shared.api.post("gpms/team-invitation/", {
          fk_team: this.inviteForm.fk_team,
          fk_invited_student_id: Number(this.inviteForm.fk_invited_student_id),
          message: (this.inviteForm.message || "").trim(),
        });
        this.showToast(this.$t("gpms.teams.inviteSentSuccess"), "success");
        this.inviteDialog = false;
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || err?.response?.data?.detail || this.$t("gpms.common.saveError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
      }
    },
    async respondToInvitation(inv, action) {
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/team-invitation/${inv.id}/${action}/`, {});
        const successKey =
          action === "accept"
            ? "gpms.teams.inviteAcceptedSuccess"
            : action === "decline"
              ? "gpms.teams.inviteDeclinedSuccess"
              : "gpms.teams.inviteCancelledSuccess";
        this.showToast(this.$t(successKey), action === "accept" ? "success" : "info");
        await this.fetchAllData();
      } catch (err) {
        const msg = err?.response?.data?.message || err?.response?.data?.detail || this.$t("gpms.common.saveError");
        this.showToast(msg, "error");
      } finally {
        this.actionLoading = false;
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

.team-project-title {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  line-height: 1.45;
}
</style>
