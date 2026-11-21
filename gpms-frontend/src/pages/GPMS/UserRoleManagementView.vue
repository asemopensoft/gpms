<template>
  <v-container fluid class="pa-4" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <!-- ===== رأس الصفحة ===== -->
    <v-row align="center" class="mb-4">
      <v-col cols="12" sm="auto">
        <div class="d-flex align-center ga-3">
          <v-avatar color="primary" size="48" rounded="lg">
            <v-icon icon="mdi-shield-account-outline" size="26" color="on-primary" />
          </v-avatar>
          <div>
            <h1 class="text-h6 font-weight-bold">{{ $t('gpms.roles.title') }}</h1>
            <p class="text-body-2 text-medium-emphasis mb-0">
              {{ $t('gpms.roles.description') }}
            </p>
          </div>
        </div>
      </v-col>
      <v-spacer />
      <v-col cols="12" sm="auto">
        <v-btn
          color="primary"
          prepend-icon="mdi-plus"
          @click="openCreateDialog"
          :loading="saving"
        >
          {{ $t('gpms.roles.assignNewBtn') }}
        </v-btn>
      </v-col>
    </v-row>

    <!-- ===== شريط الفلترة ===== -->
    <v-card class="mb-4" color="surface" rounded="lg" border>
      <v-card-text>
        <v-row dense align="center">
          <v-col cols="12" sm="4">
            <v-select
              v-model="filters.role"
              :items="roleChoices"
              item-title="title"
              item-value="value"
              :label="$t('gpms.roles.filterRole')"
              clearable
              density="compact"
              variant="outlined"
              hide-details
              prepend-inner-icon="mdi-shield-half-full"
            />
          </v-col>
          <v-col cols="12" sm="4">
            <v-select
              v-model="filters.branch"
              :items="branches"
              :item-title="(b) => pickLocalized(b, 'name', locale)"
              item-value="id"
              :label="$t('gpms.roles.filterBranch')"
              clearable
              density="compact"
              variant="outlined"
              hide-details
              prepend-inner-icon="mdi-domain"
            />
          </v-col>
          <v-col cols="12" sm="4">
            <v-select
              v-model="filters.is_active"
              :items="activeChoices"
              item-title="title"
              item-value="value"
              :label="$t('gpms.roles.filterStatus')"
              clearable
              density="compact"
              variant="outlined"
              hide-details
              prepend-inner-icon="mdi-toggle-switch"
            />
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>

    <!-- ===== جدول البيانات ===== -->
    <v-card color="surface" rounded="lg" border>
      <v-data-table
        :headers="tableHeaders"
        :items="filteredAssignments"
        :loading="loading"
        :loading-text="$t('gpms.common.loadingData')"
        :no-data-text="$t('gpms.roles.noData')"
        :items-per-page="15"
        class="elevation-0"
      >
        <!-- عمود حالة التفعيل -->
        <template #item.is_active="{ item }">
          <v-chip
            :color="item.is_active ? 'success' : 'error'"
            size="small"
            variant="flat"
          >
            {{ item.is_active ? $t('gpms.roles.active') : $t('gpms.roles.revoked') }}
          </v-chip>
        </template>

        <!-- عمود الدور -->
        <template #item.role="{ item }">
          <v-chip color="primary" size="small" variant="tonal">
            {{ getRoleTitle(item.role) }}
          </v-chip>
        </template>

        <!-- عمود الكلية -->
        <template #item.fk_branch="{ item }">
          <span v-if="item.fk_branch">{{ getBranchName(item.fk_branch) }}</span>
          <span v-else class="text-medium-emphasis text-caption">{{ $t('gpms.roles.globalColleges') }}</span>
        </template>

        <!-- عمود تاريخ الصلاحية -->
        <template #item.valid_from="{ item }">
          <span class="text-caption">{{ item.valid_from || '—' }}</span>
        </template>
        <template #item.valid_until="{ item }">
          <span class="text-caption">{{ item.valid_until || '—' }}</span>
        </template>

        <!-- عمود الإجراءات -->
        <template #item.actions="{ item }">
          <div class="d-flex ga-1">
            <v-tooltip :text="$t('gpms.roles.revokeTooltip')" location="top">
              <template #activator="{ props }">
                <v-btn
                  v-bind="props"
                  icon="mdi-cancel"
                  size="small"
                  variant="tonal"
                  color="warning"
                  :disabled="!item.is_active"
                  :loading="revoking === item.id"
                  @click="revokeAssignment(item)"
                />
              </template>
            </v-tooltip>
            <v-tooltip :text="$t('gpms.roles.deleteTooltip')" location="top">
              <template #activator="{ props }">
                <v-btn
                  v-bind="props"
                  icon="mdi-delete-outline"
                  size="small"
                  variant="tonal"
                  color="error"
                  :loading="deleting === item.id"
                  @click="confirmDelete(item)"
                />
              </template>
            </v-tooltip>
          </div>
        </template>
      </v-data-table>
    </v-card>

    <!-- ===== Dialog: تعيين دور جديد ===== -->
    <v-dialog v-model="createDialog" max-width="560" persistent>
      <v-card color="surface" rounded="lg" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-card-title class="d-flex align-center ga-2 pt-5 px-6">
          <v-icon icon="mdi-shield-plus-outline" color="primary" />
          <span>{{ $t('gpms.roles.assignNewBtn') }}</span>
          <v-spacer />
          <v-btn icon="mdi-close" variant="text" size="small" @click="createDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text class="px-6 pt-4">
          <v-form ref="createForm" @submit.prevent="saveAssignment">
            <v-row dense>
              <v-col cols="12">
                <v-text-field
                  v-model.number="form.ums_user_id"
                  :label="$t('gpms.roles.userIdLabel')"
                  type="number"
                  :rules="[v => !!v || $t('gpms.roles.requiredField'), v => v > 0 || $t('gpms.roles.positiveNumber')]"
                  variant="outlined"
                  density="compact"
                  prepend-inner-icon="mdi-identifier"
                  required
                  :hint="$t('gpms.roles.userIdHint')"
                  persistent-hint
                />
              </v-col>

              <v-col cols="12">
                <v-select
                  v-model="form.role"
                  :items="roleChoices"
                  item-title="title"
                  item-value="value"
                  :label="$t('gpms.roles.roleLabel')"
                  :rules="[v => !!v || $t('gpms.roles.roleRequired')]"
                  variant="outlined"
                  density="compact"
                  prepend-inner-icon="mdi-shield-half-full"
                  required
                />
              </v-col>

              <v-col cols="12">
                <v-select
                  v-model="form.fk_branch"
                  :items="branches"
                  :item-title="(b) => pickLocalized(b, 'name', locale)"
                  item-value="id"
                  :label="$t('gpms.roles.branchOptionalLabel')"
                  clearable
                  variant="outlined"
                  density="compact"
                  prepend-inner-icon="mdi-domain"
                  :hint="$t('gpms.roles.branchOptionalHint')"
                  persistent-hint
                />
              </v-col>

              <v-col cols="6">
                <v-text-field
                  v-model="form.valid_from"
                  :label="$t('gpms.roles.validFromLabel')"
                  type="date"
                  variant="outlined"
                  density="compact"
                  prepend-inner-icon="mdi-calendar-start"
                />
              </v-col>

              <v-col cols="6">
                <v-text-field
                  v-model="form.valid_until"
                  :label="$t('gpms.roles.validUntilLabel')"
                  type="date"
                  variant="outlined"
                  density="compact"
                  prepend-inner-icon="mdi-calendar-end"
                />
              </v-col>

              <v-col cols="12">
                <v-textarea
                  v-model="form.notes"
                  :label="$t('gpms.roles.notesOptionalLabel')"
                  variant="outlined"
                  density="compact"
                  rows="2"
                  prepend-inner-icon="mdi-note-text-outline"
                  auto-grow
                />
              </v-col>
            </v-row>
          </v-form>
        </v-card-text>
        <v-divider />
        <v-card-actions class="px-6 pb-5">
          <v-spacer />
          <v-btn variant="text" @click="createDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn
            color="primary"
            variant="flat"
            :loading="saving"
            prepend-icon="mdi-content-save"
            @click="saveAssignment"
          >
            {{ $t('gpms.roles.saveAssignmentBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- ===== Dialog: تأكيد الحذف ===== -->
    <v-dialog v-model="deleteDialog" max-width="420">
      <v-card color="surface" rounded="lg" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
        <v-card-title class="d-flex align-center ga-2 pt-5 px-6">
          <v-icon icon="mdi-alert-circle-outline" color="error" />
          <span>{{ $t('gpms.common.confirmDeleteTitle') }}</span>
        </v-card-title>
        <v-card-text class="px-6">
          {{ $t('gpms.common.confirmDeleteIrreversible') }}
        </v-card-text>
        <v-card-actions class="px-6 pb-5">
          <v-spacer />
          <v-btn variant="text" @click="deleteDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
          <v-btn
            color="error"
            variant="flat"
            :loading="deleting !== null"
            @click="deleteAssignment"
          >
            {{ $t('gpms.roles.deleteForeverBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- ===== Snackbar ===== -->
    <v-snackbar
      v-model="snackbar.show"
      :color="snackbar.color"
      location="bottom end"
      :timeout="3500"
    >
      <v-icon :icon="snackbar.icon" class="me-2" />
      {{ snackbar.message }}
    </v-snackbar>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted, inject } from 'vue'
import { useI18n } from 'vue-i18n'
import { pickLocalized } from '@/utils/gpmsI18n'

const { t, locale } = useI18n()
const shared = inject('shared')

const roleCodes = ['R01', 'R02', 'R03', 'R04', 'R05', 'R06', 'R07', 'R08']

const roleChoices = computed(() =>
  roleCodes.map((code) => ({
    value: code,
    title: t(`gpms.roles.roleNames.${code}`),
  }))
)

const activeChoices = computed(() => [
  { value: true, title: t('gpms.roles.active') },
  { value: false, title: t('gpms.roles.revoked') },
])

const tableHeaders = computed(() => [
  { title: t('gpms.roles.colUserId'), key: 'ums_user_id', align: 'start' },
  { title: t('gpms.roles.colRole'), key: 'role', align: 'start' },
  { title: t('gpms.roles.colBranch'), key: 'fk_branch', align: 'start' },
  { title: t('gpms.roles.colStatus'), key: 'is_active', align: 'center' },
  { title: t('gpms.roles.colValidFrom'), key: 'valid_from', align: 'center' },
  { title: t('gpms.roles.colValidUntil'), key: 'valid_until', align: 'center' },
  { title: t('gpms.common.actions'), key: 'actions', align: 'center', sortable: false },
])

const loading = ref(false)
const saving = ref(false)
const revoking = ref(null)
const deleting = ref(null)

const assignments = ref([])
const branches = ref([])

const filters = ref({ role: null, branch: null, is_active: null })

const createDialog = ref(false)
const deleteDialog = ref(false)
const deleteTarget = ref(null)
const createForm = ref(null)

const form = ref({
  ums_user_id: null,
  role: null,
  fk_branch: null,
  valid_from: null,
  valid_until: null,
  notes: '',
})

const snackbar = ref({
  show: false,
  message: '',
  color: 'success',
  icon: 'mdi-check-circle',
})

const filteredAssignments = computed(() => {
  return assignments.value.filter(a => {
    if (filters.value.role && a.role !== filters.value.role) return false
    if (filters.value.branch != null && a.fk_branch !== filters.value.branch) return false
    if (filters.value.is_active != null && a.is_active !== filters.value.is_active) return false
    return true
  })
})

function getRoleTitle(roleCode) {
  return roleChoices.value.find(r => r.value === roleCode)?.title ?? roleCode
}

function getBranchName(branchId) {
  const b = branches.value.find(x => x.id === branchId)
  return b ? pickLocalized(b, 'name', locale.value) : `#${branchId}`
}

function notify(message, color = 'success') {
  snackbar.value = {
    show: true,
    message,
    color,
    icon: color === 'success' ? 'mdi-check-circle' : color === 'error' ? 'mdi-alert-circle' : 'mdi-information',
  }
}

function resetForm() {
  form.value = {
    ums_user_id: null,
    role: null,
    fk_branch: null,
    valid_from: null,
    valid_until: null,
    notes: '',
  }
}

async function fetchAssignments() {
  loading.value = true
  try {
    const res = await shared.api.get('gpms/user-role/')
    assignments.value = res?.data?.results ?? res?.data ?? []
  } catch (e) {
    notify(t('gpms.roles.fetchError'), 'error')
  } finally {
    loading.value = false
  }
}

async function fetchBranches() {
  try {
    const res = await shared.api.get('gpms/ums-lookups/')
    branches.value = res?.data?.data?.branches ?? []
  } catch {
    // optional
  }
}

function openCreateDialog() {
  resetForm()
  createDialog.value = true
}

async function saveAssignment() {
  const { valid } = await createForm.value.validate()
  if (!valid) return

  saving.value = true
  try {
    const payload = {
      ums_user_id: form.value.ums_user_id,
      role: form.value.role,
      fk_branch: form.value.fk_branch || null,
      valid_from: form.value.valid_from || null,
      valid_until: form.value.valid_until || null,
      notes: form.value.notes || '',
    }
    await shared.api.post('gpms/user-role/', payload)
    notify(t('gpms.roles.assignSuccess'))
    createDialog.value = false
    fetchAssignments()
  } catch (e) {
    const msg = e?.response?.data?.detail ?? e?.response?.data ?? t('gpms.common.saveError')
    notify(typeof msg === 'string' ? msg : JSON.stringify(msg), 'error')
  } finally {
    saving.value = false
  }
}

async function revokeAssignment(item) {
  revoking.value = item.id
  try {
    await shared.api.patch(`gpms/user-role/${item.id}/revoke/`, {})
    notify(t('gpms.roles.revokeSuccess', { id: item.ums_user_id }), 'warning')
    fetchAssignments()
  } catch (e) {
    const msg = e?.response?.data?.detail ?? t('gpms.roles.revokeError')
    notify(typeof msg === 'string' ? msg : JSON.stringify(msg), 'error')
  } finally {
    revoking.value = null
  }
}

function confirmDelete(item) {
  deleteTarget.value = item
  deleteDialog.value = true
}

async function deleteAssignment() {
  if (!deleteTarget.value) return
  deleting.value = deleteTarget.value.id
  try {
    await shared.api.delete(`gpms/user-role/${deleteTarget.value.id}/`)
    notify(t('gpms.roles.deleteSuccess'))
    deleteDialog.value = false
    deleteTarget.value = null
    fetchAssignments()
  } catch (e) {
    const msg = e?.response?.data?.detail ?? t('gpms.roles.deleteError')
    notify(typeof msg === 'string' ? msg : JSON.stringify(msg), 'error')
  } finally {
    deleting.value = null
  }
}

onMounted(() => {
  fetchBranches()
  fetchAssignments()
})
</script>

<style scoped>
/* لا ألوان صريحة — Vuetify theme variables فقط */
</style>

