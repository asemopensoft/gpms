<template>
  <div class="chat-dashboard pa-6">
    <div class="d-flex align-center justify-space-between mb-8">
      <div>
        <h1 class="text-h4 font-weight-bold text-primary mb-1">لوحة تحكم النظام</h1>
        <p class="text-subtitle-1 text-medium-emphasis">إحصائيات شاملة لمؤشرات الأداء في الشات والتعميمات</p>
      </div>
      <v-btn
        color="primary"
        variant="tonal"
        prepend-icon="mdi-refresh"
        @click="loadStats"
        :loading="loading"
        class="rounded-lg px-6"
      >
        تحديث البيانات
      </v-btn>
    </div>

    <!-- Filters Row -->
    <v-card class="mb-6 rounded-xl border-thin bg-surface" variant="flat" v-if="company_level && [20, 30, 40].includes(company_level.zi)">
      <v-card-text>
        <v-row class="align-center">
          <fields
            :data="filter"
            :fields="$filter_fields()"
            :attr="{
              fk_governorate: {
                depend: true,
                cols: 3,
              },
              fk_directorate: {
                depend: true,
                cols: 3,
                param: filter?.fk_governorate,
              },
              fk_school: {
                depend: true,
                cols: 3,
                param: filter?.fk_directorate,
              },
            }"
          />
          <v-col cols="3" class="d-flex justify-end">
            <v-btn variant="text" color="error" @click="resetFilters" prepend-icon="mdi-close" class="me-3">
              إعادة ضبط (إحصائية كاملة)
            </v-btn>
            <v-btn color="primary" @click="loadStats" prepend-icon="mdi-filter" :loading="loading">
              تطبيق الفلاتر
            </v-btn>
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>

    <!-- Skeleton Loader -->
    <div v-if="loading && !stats" class="d-flex flex-column gap-6">
      <v-row>
        <v-col cols="12" md="3" v-for="i in 4" :key="i">
          <v-skeleton-loader type="article" class="rounded-xl"></v-skeleton-loader>
        </v-col>
      </v-row>
      <v-skeleton-loader type="image" height="400" class="rounded-xl"></v-skeleton-loader>
    </div>

    <div v-else-if="stats" class="dashboard-content">
      <!-- KPI Cards Row 1 -->
      <v-row class="mb-4">
        <v-col cols="12" sm="6" md="3">
          <v-card class="stat-card rounded-xl pa-5 bg-surface border-thin" variant="flat">
            <div class="d-flex justify-space-between align-start">
              <div>
                <div class="text-overline text-medium-emphasis mb-1">إجمالي المحادثات</div>
                <div class="text-h3 font-weight-bold color-text-primary">{{ stats.summary.total_chats }}</div>
              </div>
              <v-avatar color="primary" variant="tonal" rounded="lg" size="48">
                <v-icon icon="mdi-forum" size="28"></v-icon>
              </v-avatar>
            </div>
            <div class="d-flex align-center mt-4 text-caption">
              <span class="text-success font-weight-bold me-1">
                <v-icon icon="mdi-account-group" size="14" class="me-1"></v-icon>
                {{ stats.summary.group_chats }} مجموعات
              </span>
              <v-spacer></v-spacer>
              <span class="text-info font-weight-bold">
                <v-icon icon="mdi-account" size="14" class="me-1"></v-icon>
                {{ stats.summary.private_chats }} خاصة
              </span>
            </div>
          </v-card>
        </v-col>

        <v-col cols="12" sm="6" md="3">
          <v-card class="stat-card rounded-xl pa-5 bg-surface border-thin" variant="flat">
            <div class="d-flex justify-space-between align-start">
              <div>
                <div class="text-overline text-medium-emphasis mb-1">إجمالي الرسائل</div>
                <div class="text-h3 font-weight-bold color-text-primary">{{ stats.summary.total_messages }}</div>
              </div>
              <v-avatar color="info" variant="tonal" rounded="lg" size="48">
                <v-icon icon="mdi-message-text" size="28"></v-icon>
              </v-avatar>
            </div>
            <div class="mt-4 text-caption text-medium-emphasis">
              <v-icon icon="mdi-trending-up" size="14" color="success" class="me-1"></v-icon>
              <span class="font-weight-bold text-success">{{ stats.summary.messages_last_week }}</span> رسالة هذا الأسبوع
            </div>
          </v-card>
        </v-col>

        <v-col cols="12" sm="6" md="3">
          <v-card class="stat-card rounded-xl pa-5 bg-surface border-thin" variant="flat">
            <div class="d-flex justify-space-between align-start">
              <div>
                <div class="text-overline text-medium-emphasis mb-1">التعميمات</div>
                <div class="text-h3 font-weight-bold color-text-primary">{{ stats.summary.total_generalizations }}</div>
              </div>
              <v-avatar color="warning" variant="tonal" rounded="lg" size="48">
                <v-icon icon="mdi-bullhorn" size="28"></v-icon>
              </v-avatar>
            </div>
            <div class="mt-4 text-caption text-medium-emphasis">
              <v-icon icon="mdi-calendar-month" size="14" class="me-1"></v-icon>
              <span class="font-weight-bold color-text-primary">{{ stats.summary.generalizations_last_month }}</span> تعميم هذا الشهر
            </div>
          </v-card>
        </v-col>

        <v-col cols="12" sm="6" md="3">
          <v-card class="stat-card rounded-xl pa-5 bg-surface border-thin" variant="flat">
            <div class="d-flex justify-space-between align-start">
              <div>
                <div class="text-overline text-medium-emphasis mb-1">ردود التعميمات</div>
                <div class="text-h3 font-weight-bold color-text-primary">{{ stats.summary.total_replies }}</div>
              </div>
              <v-avatar color="success" variant="tonal" rounded="lg" size="48">
                <v-icon icon="mdi-reply-all" size="28"></v-icon>
              </v-avatar>
            </div>
            <div class="mt-4 text-caption text-medium-emphasis">
              إجمالي الردود المباشرة من المستهدفين
            </div>
          </v-card>
        </v-col>
      </v-row>

      <!-- Charts & Lists -->
      <v-row>
        <!-- Activity Chart -->
        <v-col cols="12" lg="8">
          <v-card class="rounded-xl border-thin bg-surface h-100" variant="flat">
            <v-card-title class="px-6 pt-6 pb-2 d-flex align-center">
              <v-icon icon="mdi-chart-areaspline" color="primary" class="me-2"></v-icon>
              نشاط النظام خلال الأسبوع
            </v-card-title>
            <v-card-text class="px-2 pb-6">
              <apexchart
                type="area"
                height="350"
                :options="chartOptions"
                :series="chartSeries"
              ></apexchart>
            </v-card-text>
          </v-card>
        </v-col>

        <!-- Top Chats -->
        <v-col cols="12" lg="4">
          <v-card class="rounded-xl border-thin bg-surface h-100" variant="flat">
            <v-card-title class="px-6 pt-6 pb-2 d-flex align-center">
              <v-icon icon="mdi-fire" color="error" class="me-2"></v-icon>
              أكثر المحادثات تفاعلاً
            </v-card-title>
            <v-list lines="two" class="bg-transparent px-4">
              <v-list-item
                v-for="(chat, index) in stats.top_chats"
                :key="chat.id"
                class="rounded-lg mb-2 top-chat-item"
              >
                <template v-slot:prepend>
                  <v-avatar
                    :color="chat.type === 'group' ? 'primary' : 'info'"
                    variant="tonal"
                    class="font-weight-bold"
                  >
                    {{ index + 1 }}
                  </v-avatar>
                </template>
                <v-list-item-title class="font-weight-bold mb-1">{{ chat.name }}</v-list-item-title>
                <v-list-item-subtitle class="text-primary font-weight-medium">
                  {{ chat.messages_count }} رسالة
                </v-list-item-subtitle>
                <template v-slot:append>
                  <v-chip size="small" :color="chat.type === 'group' ? 'primary' : 'info'" variant="flat">
                    {{ chat.type === 'group' ? 'مجموعة' : 'خاصة' }}
                  </v-chip>
                </template>
              </v-list-item>
              
              <div v-if="stats.top_chats.length === 0" class="text-center pa-6 text-medium-emphasis">
                لا توجد محادثات نشطة بعد
              </div>
            </v-list>
          </v-card>
        </v-col>
      </v-row>
    </div>

    <!-- Error State -->
    <v-alert
      v-if="error"
      type="error"
      variant="tonal"
      class="rounded-xl mt-6"
      closable
      @click:close="error = null"
    >
      {{ error }}
    </v-alert>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch, getCurrentInstance } from 'vue'
import { dashboardService } from '../../services/dashboardService'
import api from '../../../plugins/axios-plugin'
import apexchart from 'vue3-apexcharts'

const { proxy } = getCurrentInstance()
const company_level = computed(() => proxy.$state?.profile || {})

const loading = ref(true)

const filter = ref({
  fk_governorate: null,
  fk_directorate: null,
  fk_school: null
})

// Clear child filters when parent changes
watch(() => filter.value.fk_governorate, () => {
  filter.value.fk_directorate = null
  filter.value.fk_school = null
})

watch(() => filter.value.fk_directorate, () => {
  filter.value.fk_school = null
})

function resetFilters() {
  filter.value = {
    fk_governorate: null,
    fk_directorate: null,
    fk_school: null
  }
  loadStats()
}
const stats = ref(null)
const error = ref(null)

const chartSeries = computed(() => {
  if (!stats.value) return []
  return [
    {
      name: 'الرسائل',
      data: stats.value.daily_activity.map(d => d.messages)
    },
    {
      name: 'التعميمات',
      data: stats.value.daily_activity.map(d => d.generalizations)
    }
  ]
})

const chartOptions = computed(() => {
  const dates = stats.value ? stats.value.daily_activity.map(d => d.date) : []
  
  return {
    chart: {
      type: 'area',
      fontFamily: 'inherit',
      toolbar: { show: false },
      zoom: { enabled: false }
    },
    colors: ['#3b82f6', '#f59e0b'],
    dataLabels: { enabled: false },
    stroke: {
      curve: 'smooth',
      width: 3
    },
    fill: {
      type: 'gradient',
      gradient: {
        shadeIntensity: 1,
        opacityFrom: 0.4,
        opacityTo: 0.05,
        stops: [0, 90, 100]
      }
    },
    xaxis: {
      categories: dates,
      axisBorder: { show: false },
      axisTicks: { show: false },
      labels: {
        style: { colors: '#9ca3af' }
      }
    },
    yaxis: {
      labels: {
        style: { colors: '#9ca3af' }
      }
    },
    grid: {
      borderColor: 'rgba(156, 163, 175, 0.1)',
      strokeDashArray: 4,
      xaxis: { lines: { show: true } },
      yaxis: { lines: { show: true } }
    },
    theme: { mode: 'light' },
    legend: {
      position: 'top',
      horizontalAlign: 'right'
    }
  }
})

async function loadStats() {
  loading.value = true
  error.value = null
  try {
    const apiFilters = {
      governorate_id: filter.value.fk_governorate,
      directorate_id: filter.value.fk_directorate,
      organization_id: filter.value.fk_school
    }
    stats.value = await dashboardService.getStats(apiFilters)
  } catch (err) {
    console.error('Error loading dashboard stats:', err)
    error.value = 'حدث خطأ أثناء تحميل الإحصائيات. الرجاء المحاولة مرة أخرى.'
    if (err.response?.status === 403) {
      error.value = 'ليس لديك صلاحية للوصول إلى لوحة التحكم. هذه الصفحة مخصصة لمدراء النظام فقط.'
    }
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadStats()
})
</script>

<style scoped>
.chat-dashboard {
  min-height: 100vh;
  background-color: rgba(var(--v-theme-background), 0.5);
}

.stat-card {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 4px;
  background: linear-gradient(90deg, rgba(var(--v-theme-primary), 0.8), rgba(var(--v-theme-info), 0.8));
  opacity: 0;
  transition: opacity 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.08) !important;
}

.stat-card:hover::before {
  opacity: 1;
}

.top-chat-item {
  transition: background-color 0.2s ease;
  border: 1px solid transparent;
}

.top-chat-item:hover {
  background-color: rgba(var(--v-theme-surface-variant), 0.3);
  border-color: rgba(var(--v-border-color), 0.2);
}

.color-text-primary {
  color: rgba(var(--v-theme-on-surface), 0.87);
}
</style>
