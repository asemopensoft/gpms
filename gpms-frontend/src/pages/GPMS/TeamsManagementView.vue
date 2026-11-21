<template>
  <div class="teams-management-view pa-4 pa-md-6" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.teams.title')"
      :description="$t('gpms.teams.description')"
      icon="mdi-account-group-outline"
      show-refresh
      :loading="loading"
      @refresh="fetchAllData"
    >
      <template #actions>
        <v-btn
          v-if="canAddTeam"
          color="primary"
          variant="tonal"
          prepend-icon="mdi-folder-star-outline"
          rounded="lg"
          class="font-weight-bold"
          @click="$router.push({ name: 'gpms-suggested-projects' })"
        >
          {{ $t('gpms.teams.pickProjectBtn') }}
        </v-btn>
      </template>
    </GPMSPageHeader>

    <v-card class="mb-4 pa-4 border bg-surface" elevation="0" rounded="lg">
      <!-- Lifecycle status tabs -->
      <v-tabs v-model="activeStatusTab" color="primary" align-tabs="start" class="border-b" show-arrows>
        <v-tab value="all" class="font-weight-bold">
          {{ $t('gpms.common.all') }}
          <v-chip size="x-small" variant="tonal" class="ms-2">{{ teams.length }}</v-chip>
        </v-tab>
        <v-tab v-for="st in [1, 2, 3, 4, 5, 6]" :key="st" :value="String(st)" class="font-weight-bold">
          {{ getStatusLabel(st) }}
          <v-chip size="x-small" variant="tonal" :color="getStatusColor(st)" class="ms-2">{{ getStatusCount(st) }}</v-chip>
        </v-tab>
      </v-tabs>

      <!-- Search -->
      <div class="mt-4">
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
      </div>
    </v-card>

    <!-- Loading Skeletons -->
    <v-row v-if="loading && teams.length === 0">
      <v-col cols="12" sm="6" lg="4" v-for="i in 3" :key="i">
        <v-skeleton-loader type="article, actions" class="rounded-xl border"></v-skeleton-loader>
      </v-col>
    </v-row>

    <!-- Empty State -->
    <v-card v-else-if="filteredTeams.length === 0" class="pa-12 text-center rounded-xl border bg-surface">
      <v-avatar color="surface-variant" size="80" class="mb-4">
        <v-icon size="40" color="primary">mdi-account-group-outline</v-icon>
      </v-avatar>
      <h3 class="text-h6 font-weight-bold mb-2">{{ $t('gpms.teams.emptyTitle') }}</h3>
      <p class="text-body-2 text-medium-emphasis">{{ $t('gpms.teams.emptySubtitle') }}</p>
    </v-card>

    <!-- TEAMS GRID -->
    <v-row v-else>
      <v-col cols="12" sm="6" lg="4" v-for="team in filteredTeams" :key="team.id">
        <v-card class="team-card rounded-xl h-100 d-flex flex-column border elevation-1" hover>
          <!-- Card Header -->
          <div class="pa-4 pb-2 d-flex align-center justify-space-between border-b bg-surface-variant">
            <div class="d-flex align-center ga-2">
              <v-chip size="small" color="primary" variant="flat" class="font-weight-bold font-mono">
                {{ $t('gpms.teams.teamBadge', { id: team.id }) }}
              </v-chip>
              <span class="text-caption font-weight-bold text-medium-emphasis">
                {{ team.section_name || team.branch_name || '' }}
              </span>
            </div>

            <!-- Status Badge -->
            <GPMSStatusBadge domain="team" :value="team.status" :label="team.status_label" />
          </div>

          <!-- Card Body -->
          <v-card-text class="pa-4 flex-grow-1">
            <!-- Project Reference -->
            <div class="mb-3">
              <div class="text-caption text-medium-emphasis font-weight-bold mb-1">{{ $t('gpms.teams.linkedProject', { number: team.project_number }) }}</div>
              <div class="font-weight-bold text-body-2 text-on-surface-variant d-flex align-center ga-2">
                <v-icon size="16" color="primary">mdi-lightbulb-outline</v-icon>
                <span class="text-truncate">{{ team.project_title || $t('gpms.teams.projectFallback', { id: team.fk_project }) }}</span>
              </div>
            </div>

            <!-- Capacity Progress -->
            <div class="mb-4 pa-3 rounded-lg bg-surface border">
              <div class="d-flex justify-space-between align-center text-caption font-weight-bold mb-1">
                <span class="text-medium-emphasis">{{ $t('gpms.teams.memberQuota', { min: team.min_size_at_creation }) }}</span>
                <span :class="team.active_members_count >= team.capacity_snapshot ? 'text-success' : 'text-primary'">
                  {{ $t('gpms.teams.memberCountOf', { active: team.active_members_count || 0, max: team.capacity_snapshot || 5 }) }}
                </span>
              </div>
              <v-progress-linear
                :model-value="((team.active_members_count || 0) / (team.capacity_snapshot || 5)) * 100"
                :color="team.active_members_count >= team.min_size_at_creation ? 'success' : 'warning'"
                height="8"
                rounded
              ></v-progress-linear>
            </div>

            <!-- Representative & Supervisor Info -->
            <div class="mb-2 d-flex align-center justify-space-between">
              <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.teams.representative') }}</span>
              <span class="text-caption font-weight-black text-on-surface">{{ team.representative_name || $t('gpms.common.unspecified') }}</span>
            </div>

            <div class="mb-3 d-flex align-center justify-space-between">
              <span class="text-caption font-weight-bold text-medium-emphasis">{{ $t('gpms.teams.supervisor') }}</span>
              <v-chip
                size="small"
                :color="team.fk_supervisor_employee_id ? 'primary' : 'warning'"
                variant="tonal"
                class="font-weight-bold"
              >
                <v-icon start size="14">{{ team.fk_supervisor_employee_id ? 'mdi-account-tie' : 'mdi-alert-circle' }}</v-icon>
                {{ team.fk_supervisor_employee_id && team.supervisor_name ? team.supervisor_name : $t('gpms.teams.pendingAssignment') }}
              </v-chip>
            </div>

            <div v-if="team.decision_reason" class="text-caption text-medium-emphasis bg-surface-variant pa-2 rounded">
              {{ team.decision_reason }}
            </div>
          </v-card-text>

          <v-divider></v-divider>

          <!-- Action Footer -->
          <div class="pa-3 bg-surface d-flex align-center justify-space-between flex-wrap ga-1">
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
                @click="directJoinTeam(team)"
              >
                {{ $t('gpms.teams.directJoin') }}
              </v-btn>

              <v-btn
                v-if="canStudentActOnTeams && isStudentInTeam(team) && team.status === 1 && team.active_members_count >= team.min_size_at_creation"
                color="primary"
                variant="flat"
                size="small"
                class="font-weight-bold rounded-lg"
                prepend-icon="mdi-send-check"
                @click="submitTeamForApproval(team)"
              >
                {{ $t('gpms.teams.submitForApproval') }}
              </v-btn>

              <v-btn
                v-if="canManageTeams && team.status === 2"
                color="deep-orange"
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
                v-if="canManageTeams && (team.status === 3 || team.status === 2)"
                color="error"
                variant="outlined"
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

    <!-- TEAM DETAILS & WORKFLOW ACTIONS MODAL -->
    <v-dialog v-model="detailsDialog" max-width="760" scrollable>
      <v-card v-if="selectedTeam" class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-icon class="me-2">mdi-account-group</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ $t('gpms.teams.teamProfileTitle', { id: selectedTeam.id, title: selectedTeam.project_title }) }}
          </v-toolbar-title>
          <v-spacer></v-spacer>
          <v-btn icon="mdi-close" :aria-label="$t('gpms.common.close')" variant="text" @click="detailsDialog = false"></v-btn>
        </v-toolbar>

        <v-card-text class="pa-6">
          <div class="d-flex align-center justify-space-between mb-4">
            <div>
              <h3 class="text-h6 font-weight-black mb-1">{{ selectedTeam.project_title }}</h3>
              <span class="text-caption text-medium-emphasis">
                {{ selectedTeam.branch_name }} | {{ selectedTeam.section_name }} | {{ $t('gpms.teams.academicYearLabel', { year: selectedTeam.academic_year_name }) }}
              </span>
            </div>
            <GPMSStatusBadge domain="team" :value="selectedTeam.status" :label="selectedTeam.status_label" size="default" />
          </div>

          <GPMSWorkflowTimeline domain="team" :current="selectedTeam.status" :aria-label="$t('gpms.teams.workflowAria')" class="mb-4" />

          <v-divider class="mb-4"></v-divider>

          <h4 class="text-subtitle-2 font-weight-black text-primary mb-3">
            <v-icon start size="18">mdi-account-multiple-outline</v-icon>
            {{ $t('gpms.teams.registeredMembers', { count: (selectedTeam.members || []).length }) }}
          </h4>

          <v-list class="pa-0 border rounded-lg overflow-hidden mb-4">
            <v-list-item
              v-for="m in (selectedTeam.members || [])"
              :key="m.id"
              class="border-b py-3"
            >
              <template v-slot:prepend>
                <v-avatar :color="m.is_representative ? 'warning' : 'primary'" size="40" class="me-3">
                  <v-icon color="white">
                    {{ m.is_representative ? 'mdi-crown' : 'mdi-account' }}
                  </v-icon>
                </v-avatar>
              </template>

              <v-list-item-title class="font-weight-bold text-body-2">
                {{ m.student_name }}
                <span class="text-caption text-medium-emphasis font-mono ms-1">({{ m.academic_no }})</span>
                <v-chip v-if="m.is_representative" size="x-small" color="warning" class="ms-2 font-weight-bold">
                  {{ $t('gpms.teams.representative').replace(':', '') }}
                </v-chip>
              </v-list-item-title>
              <v-list-item-subtitle class="text-caption text-medium-emphasis">
                {{ m.specialization_name || m.section_name || '' }} — {{ $t('gpms.teams.joinedLabel', { date: m.joined_at ? m.joined_at.split('T')[0].split(' ')[0] : $t('gpms.common.unspecified') }) }}
              </v-list-item-subtitle>

              <template v-slot:append>
                <v-chip size="x-small" :color="m.status === 1 ? 'success' : 'grey'" variant="flat">
                  {{ m.status_label || (m.status === 1 ? $t('gpms.teams.activeMember') : $t('gpms.teams.withdrawnMember')) }}
                </v-chip>
              </template>
            </v-list-item>
          </v-list>

          <!-- Student & Lifecycle Operations Box -->
          <v-card v-if="canStudentActOnTeams || canManageTeams" variant="tonal" color="primary" class="pa-4 rounded-xl">
            <div class="text-subtitle-2 font-weight-black mb-3">{{ $t('gpms.teams.availableOps') }}</div>
            <div class="d-flex flex-wrap ga-2">
              <v-btn
                v-if="canStudentActOnTeams && isStudentInTeam(selectedTeam) && [1, 2, 3].includes(selectedTeam.status)"
                color="error"
                variant="outlined"
                size="small"
                prepend-icon="mdi-exit-run"
                class="font-weight-bold"
                @click="withdrawDirectly(selectedTeam)"
              >
                {{ $t('gpms.teams.directWithdrawBtn') }}
              </v-btn>

              <v-btn
                v-if="canStudentActOnTeams && !hasActiveTeam && [2, 3, 4, 5].includes(selectedTeam.status) && !selectedTeam.is_full"
                color="primary"
                variant="flat"
                size="small"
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
                prepend-icon="mdi-account-minus-outline"
                class="font-weight-bold"
                @click="openWithdrawalRequestDialog(selectedTeam)"
              >
                {{ $t('gpms.teams.submitWithdrawReqBtn') }}
              </v-btn>

              <v-btn
                v-if="canManageTeams && [4, 5].includes(selectedTeam.status)"
                color="success"
                variant="flat"
                size="small"
                prepend-icon="mdi-archive-check-outline"
                class="font-weight-bold"
                @click="openCompleteProjectDialog(selectedTeam)"
              >
                {{ $t('gpms.teams.completeArchiveBtn') }}
              </v-btn>
            </div>
          </v-card>
        </v-card-text>

        <v-divider></v-divider>
        <v-card-actions class="pa-4 bg-surface d-flex justify-end">
          <v-btn variant="plain" @click="detailsDialog = false">{{ $t('gpms.common.close') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- ASSIGN RESPONSIBLE SECTION DIALOG -->
    <v-dialog v-model="assignSectionDialog" max-width="520">
      <v-card v-if="selectedTeam" class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="deep-orange" class="text-white px-4">
          <v-icon class="me-2">mdi-domain</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ $t('gpms.teams.assignSectionTitle', { id: selectedTeam.id }) }}
          </v-toolbar-title>
        </v-toolbar>
        <v-card-text class="pa-6">
          <p class="text-body-2 text-medium-emphasis mb-4">
            {{ $t('gpms.teams.assignSectionHelp') }}
          </p>
          <v-select
            v-model="selectedSectionId"
            :items="availableSectionsForTeam"
            :item-title="(s) => pickLocalized(s, 'name', $i18n.locale)"
            item-value="id"
            :label="$t('gpms.teams.responsibleSectionLabel')"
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
        </v-card-text>
        <v-divider></v-divider>
        <v-card-actions class="pa-4 d-flex justify-end ga-2">
          <v-btn variant="plain" @click="assignSectionDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn color="deep-orange" variant="flat" class="font-weight-bold px-6" :loading="actionLoading" @click="submitAssignSection">
            {{ $t('gpms.teams.confirmSectionBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- APPROVE TEAM & ASSIGN SUPERVISOR DIALOG -->
    <v-dialog v-model="approveDialog" max-width="520">
      <v-card v-if="selectedTeam" class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="primary" class="text-white px-4">
          <v-icon class="me-2">mdi-check-decagram</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ $t('gpms.teams.approveTeamTitle', { id: selectedTeam.id }) }}
          </v-toolbar-title>
        </v-toolbar>

        <v-card-text class="pa-6">
          <p class="text-body-2 text-medium-emphasis mb-4">
            {{ $t('gpms.teams.approveTeamHelp') }}
          </p>

          <v-select
            v-model="supervisorId"
            :items="supervisorsList"
            item-title="full_name_ar"
            item-value="employee_id"
            :label="$t('gpms.teams.chooseSupervisorLabel')"
            variant="outlined"
            density="compact"
            class="mb-3"
            rounded="lg"
          ></v-select>

          <v-textarea
            v-model="approveReason"
            :label="$t('gpms.teams.approvalNotesLabel')"
            variant="outlined"
            density="compact"
            rows="2"
            rounded="lg"
          ></v-textarea>
        </v-card-text>

        <v-divider></v-divider>
        <v-card-actions class="pa-4 bg-surface d-flex justify-end ga-2">
          <v-btn variant="plain" @click="approveDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn
            color="success"
            variant="flat"
            class="font-weight-bold px-6"
            :loading="actionLoading"
            @click="submitApproveTeam"
          >
            {{ $t('gpms.teams.confirmApproveBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- REJECT TEAM DIALOG -->
    <v-dialog v-model="rejectDialog" max-width="500">
      <v-card v-if="selectedTeam" class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="error" class="text-white px-4">
          <v-icon class="me-2">mdi-close-circle</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ $t('gpms.teams.rejectTeamTitle', { id: selectedTeam.id }) }}
          </v-toolbar-title>
        </v-toolbar>

        <v-card-text class="pa-6">
          <v-textarea
            v-model="rejectReason"
            :label="$t('gpms.teams.rejectReasonLabel')"
            variant="outlined"
            density="compact"
            rows="3"
            rounded="lg"
          ></v-textarea>
        </v-card-text>

        <v-divider></v-divider>
        <v-card-actions class="pa-4 bg-surface d-flex justify-end ga-2">
          <v-btn variant="plain" @click="rejectDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn
            color="error"
            variant="flat"
            class="font-weight-bold px-6"
            :loading="actionLoading"
            @click="submitRejectTeam"
          >
            {{ $t('gpms.teams.confirmRejectBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- SUBMIT JOIN / WITHDRAWAL REQUEST DIALOG -->
    <v-dialog v-model="memberRequestDialog" max-width="520">
      <v-card v-if="selectedTeam" class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar :color="memberRequestType === 'join' ? 'primary' : 'warning'" class="text-white px-4">
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ memberRequestType === 'join' ? $t('gpms.teams.joinReqTitle', { id: selectedTeam.id }) : $t('gpms.teams.withdrawReqTitle', { id: selectedTeam.id }) }}
          </v-toolbar-title>
        </v-toolbar>
        <v-card-text class="pa-6">
          <v-textarea
            v-model="memberRequestReason"
            :label="memberRequestType === 'join' ? $t('gpms.teams.joinReasonLabel') : $t('gpms.teams.withdrawReasonLabel')"
            variant="outlined"
            density="compact"
            rows="3"
            rounded="lg"
          ></v-textarea>
        </v-card-text>
        <v-divider></v-divider>
        <v-card-actions class="pa-4 d-flex justify-end ga-2">
          <v-btn variant="plain" @click="memberRequestDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn color="primary" variant="flat" class="font-weight-bold px-6" :loading="actionLoading" @click="submitMemberRequest">
            {{ $t('gpms.teams.sendRequestBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- COMPLETE & ARCHIVE PROJECT DIALOG -->
    <v-dialog v-model="completeDialog" max-width="600">
      <v-card v-if="selectedTeam" class="rounded-xl" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-toolbar color="success" class="text-white px-4">
          <v-icon class="me-2">mdi-archive-check</v-icon>
          <v-toolbar-title class="font-weight-bold text-subtitle-1">
            {{ $t('gpms.teams.completeDialogTitle', { id: selectedTeam.id }) }}
          </v-toolbar-title>
        </v-toolbar>
        <v-card-text class="pa-6">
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
          ></v-textarea>
        </v-card-text>
        <v-divider></v-divider>
        <v-card-actions class="pa-4 d-flex justify-end ga-2">
          <v-btn variant="plain" @click="completeDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn color="success" variant="flat" class="font-weight-bold px-6" :loading="actionLoading" @click="submitCompleteProject">
            {{ $t('gpms.teams.archiveCompleteBtn') }}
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
  name: "TeamsManagementView",
  data() {
    return {
      loading: false,
      actionLoading: false,
      teams: [],
      supervisorsList: [],
      sectionsList: [],
      currentStudentId: null,
      isStudentUser: false,
      activeStatusTab: "all",
      searchQuery: "",
      detailsDialog: false,
      selectedTeam: null,
      approveDialog: false,
      rejectDialog: false,
      assignSectionDialog: false,
      selectedSectionId: null,
      assignSectionReason: "",
      supervisorId: null,
      approveReason: "",
      rejectReason: "",
      memberRequestDialog: false,
      memberRequestType: "join",
      memberRequestReason: "",
      completeDialog: false,
      completeData: {
        final_score: 95,
        outcome_summary: "",
        recommendations: "",
      },
      snackbar: { show: false, text: "", color: "success" },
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
    filteredTeams() {
      return this.teams.filter((t) => {
        if (this.activeStatusTab !== "all" && t.status !== parseInt(this.activeStatusTab)) {
          return false;
        }
        if (this.searchQuery) {
          const q = this.searchQuery.toLowerCase();
          const matchId = ("" + t.id).includes(q);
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
    async fetchAllData() {
      this.loading = true;
      try {
        const [teamsRes, lookRes] = await Promise.all([
          shared.api.get("gpms/team/"),
          shared.api.get("gpms/ums-lookups/").catch(() => null),
        ]);
        const items = teamsRes?.data?.data || teamsRes?.data?.results || teamsRes?.data || [];
        this.teams = Array.isArray(items) ? items : [];

        const lookData = lookRes?.data?.data;
        if (lookData) {
          this.supervisorsList = lookData.supervisors || [];
          this.sectionsList = lookData.sections || [];
          const stu = lookData.current_user?.student_profile;
          this.currentStudentId = stu?.student_id || null;
          this.isStudentUser = !!stu;
        }
      } catch (err) {
        console.error("Error fetching teams", err);
        this.showToast(this.$t("gpms.teams.fetchError"), "error");
      } finally {
        this.loading = false;
      }
    },
    isStudentInTeam(team) {
      if (!this.currentStudentId || !team) return false;
      return (team.members || []).some((m) => m.fk_student_id === this.currentStudentId && m.status === 1);
    },
    getStatusCount(statusNum) {
      return this.teams.filter((t) => t.status === statusNum).length;
    },
    async openTeamDetails(team) {
      this.selectedTeam = team;
      this.detailsDialog = true;
      try {
        const res = await shared.api.get(`gpms/team/${team.id}/`);
        if (res?.data?.data) {
          this.selectedTeam = res.data.data;
        }
      } catch (e) {
        // fallback to list item
      }
    },
    openAssignSectionDialog(team) {
      this.selectedTeam = team;
      this.selectedSectionId = team.candidate_sections?.[0]?.id || this.sectionsList[0]?.id || 101;
      this.assignSectionReason = this.$t("gpms.teams.defaultAssignReason");
      this.assignSectionDialog = true;
    },
    async submitAssignSection() {
      if (!this.selectedSectionId) return;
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
      this.supervisorId = team.fk_supervisor_employee_id || this.supervisorsList[0]?.employee_id || null;
      this.approveReason = this.$t("gpms.teams.defaultApproveReason");
      this.approveDialog = true;
    },
    openRejectDialog(team) {
      this.selectedTeam = team;
      this.rejectReason = "";
      this.rejectDialog = true;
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
      if (!this.rejectReason) {
        this.showToast(this.$t("gpms.teams.rejectReasonRequired"), "warning");
        return;
      }
      this.actionLoading = true;
      try {
        await shared.api.patch(`gpms/team/${this.selectedTeam.id}/reject/`, {
          reason: this.rejectReason,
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
      this.completeData = {
        final_score: 95,
        outcome_summary: this.$t("gpms.teams.defaultCompleteSummary"),
        recommendations: this.$t("gpms.teams.defaultCompleteRecs"),
      };
      this.completeDialog = true;
    },
    async submitCompleteProject() {
      this.actionLoading = true;
      try {
        await shared.api.post(`gpms/team/${this.selectedTeam.id}/complete-project/`, this.completeData);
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
    showToast(text, color = "success") {
      this.snackbar.text = text;
      this.snackbar.color = color;
      this.snackbar.show = true;
    },
  },
};
</script>

<style scoped>
.team-card {
  transition: all 0.2s ease-in-out;
  }

.team-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 24px -8px rgba(0, 0, 0, 0.12) !important;
}

.font-mono {
  font-family: monospace;
}
</style>
