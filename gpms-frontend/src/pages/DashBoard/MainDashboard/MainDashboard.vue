<template>
  <div class="academic-elite-dashboard" :class="{ 'theme-dark': isDark }" :data-is-loaded="isLoaded">
    <!-- Premium Atmosphere Layer -->
    <div class="atmosphere">
      <div class="grid-texture"></div>
      <div class="noise-layer"></div>
    </div>

    <div class="scroll-container">
      <div class="dashboard-core">
        <!-- Official Institutional Header -->
        <header class="executive-header mb-10 mb-md-15" v-animate="'fade-down'">
          <div class="official-glass-card">
            <div
              class="header-inner d-flex flex-column flex-lg-row align-center justify-space-between pa-4 pa-md-6 ga-6">

              <!-- Left: Institutional Branding -->
              <div class="branding-official d-flex align-center ga-5">
                <div class="brand-monogram">
                  <div class="monogram-frame">
                    <v-icon color="indigo-darken-3" size="30">mdi-bank-outline</v-icon>
                  </div>
                  <div class="frame-edge"></div>
                </div>
                <div class="title-block">
                  <h1 class="header-title tracking-tight text-slate-900 mb-0">لوحة الإدارة المركزية</h1>
                  <div class="d-flex align-center ga-2 mt-1">
                    <v-chip size="x-small" color="primary" variant="flat" class="font-weight-black px-2">
                      {{ dashboardData?.organization?.level_display ?? '...' }}
                    </v-chip>
                    <span class="text-caption text-slate-400 font-weight-bold">
                      {{ dashboardData?.organization?.name ?? '...' }} | {{ filters.period }}
                    </span>
                  </div>
                </div>
              </div>

              <!-- Right: Professional Tools & Command Dock -->
              <div class="tools-official">
                <div class="official-command-dock d-flex align-center ga-2 pa-2">
                  <!-- Filter Select -->
                  <div class="filter-item pl-2">
                    <v-select v-model="filters.period" :items="periodOptions" variant="solo" flat density="compact"
                      hide-details class="dock-select-official" @update:model-value="fetchDashboardData">
                      <template v-slot:prepend-inner>
                        <v-icon size="16" color="indigo">mdi-sort-variant</v-icon>
                      </template>
                    </v-select>
                  </div>

                  <div class="dock-separator"></div>

                  <!-- Date Range -->
                  <div class="date-dock-group d-flex align-center ga-2 px-2">
                    <div class="date-input-wrap">
                      <v-text-field v-model="filters.start_date" type="date" variant="solo" flat density="compact"
                        hide-details class="dock-date-input" @change="fetchDashboardData"></v-text-field>
                    </div>
                    <v-icon color="slate-lighten-4" size="14">mdi-arrow-left-thin</v-icon>
                    <div class="date-input-wrap">
                      <v-text-field v-model="filters.end_date" type="date" variant="solo" flat density="compact"
                        hide-details class="dock-date-input" @change="fetchDashboardData"></v-text-field>
                    </div>
                  </div>

                  <!-- Action Button -->
                  <v-btn class="dock-action-btn" variant="flat" color="primary" @click="fetchDashboardData"
                    :loading="loading">
                    <v-icon size="18" class="ml-2">mdi-sync</v-icon>
                    <span class="font-weight-black">تحديث</span>
                  </v-btn>
                </div>
              </div>

            </div>
          </div>
        </header>

        <!-- Architectural Matrix Stats -->
        <v-row class="mb-12 g-6">
          <v-col v-for="(card, i) in masterStats" :key="i" cols="12" sm="6" lg="3">
            <div class="architecture-card" :class="card.theme" v-animate="'fade-up-' + i">
              <div class="card-background">
                <div class="mesh"></div>
                <div class="glow"></div>
              </div>
              <div class="card-content">
                <div class="card-top d-flex justify-space-between align-center">
                  <div class="icon-portal">
                    <v-icon size="26">{{ card.icon }}</v-icon>
                  </div>
                  <div class="trend-tag" :class="card.trend > 0 ? 'up' : 'stable'">
                    <v-icon size="14">{{ card.trend > 0 ? 'mdi-trending-up' : 'mdi-check-decagram' }}</v-icon>
                    <span>{{ card.trend > 0 ? '+' + card.trend + '%' : 'مستقر' }}</span>
                  </div>
                </div>

                <div class="card-mid mt-8">
                  <span class="subject text-uppercase">{{ card.label }}</span>
                  <div class="d-flex align-baseline ga-2 mt-2">
                    <h2 class="value tracking-tighter">{{ formatNumber(card.value) }}</h2>
                    <span class="unit">{{ card.unit }}</span>
                  </div>
                </div>

                <div class="card-footer mt-auto pt-6">
                  <div class="footer-meta d-flex justify-space-between align-center mb-3">
                    <span class="desc">{{ card.desc }}</span>
                    <div class="perc-chip" :style="{ backgroundColor: card.color + '15', color: card.color }">
                      {{ card.progress }}%
                    </div>
                  </div>
                  <div class="pro-linear-wrap">
                    <div class="pro-linear-fill"
                      :style="{ width: card.progress + '%', backgroundColor: card.color, boxShadow: '0 0 10px ' + card.color + '60' }">
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- 3. MAIN INTELLIGENCE HUB -->
        <v-row class="mb-12 g-8">
          <!-- Main Growth Hub (Student Trend) -->
          <v-col cols="12" lg="8">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div class="panel-header d-flex justify-space-between align-center pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line indigo"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">تحليل اتجاهات القبول</h3>
                    <p class="text-caption text-slate-400 font-weight-bold">متابعة نمو أعداد الطلاب الجدد شهرياً</p>
                  </div>
                </div>
              </div>
              <div class="pa-6 pb-12">
                <apexchart v-if="isLoaded" type="area" height="400" :options="charts.studentTrend.options"
                  :series="charts.studentTrend.series" />
              </div>
            </div>
          </v-col>

          <!-- Financial Performance Nexus -->
          <v-col cols="12" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line emerald"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">ميزان التحصيل المالي</h3>
                    <p class="text-caption text-slate-400 font-weight-bold">تحليل التدفقات النقدية والمستحقات</p>
                  </div>
                </div>
              </div>
              <div class="pa-4 pt-4">
                <apexchart v-if="isLoaded" type="line" height="280" :options="charts.financialAnalysis.options"
                  :series="charts.financialAnalysis.series" />
                <div class="kpi-mini-grid w-100 px-6 pb-6 mt-4">
                  <div class="kpi-micro-box bg-emerald-lighten-5">
                    <div class="d-flex flex-column">
                      <span class="label text-emerald-darken-2">إجمالي المحصل</span>
                      <span class="val">{{ formatCurrency(dashboardData?.statistics?.financial?.total_fees_collected)
                      }}</span>
                    </div>
                  </div>
                  <div class="kpi-micro-box bg-rose-lighten-5">
                    <div class="d-flex flex-column">
                      <span class="label text-rose-darken-2">المستحق المتأخر</span>
                      <span class="val">{{ formatCurrency(dashboardData?.statistics?.financial?.outstanding) }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- 4. ANALYTICS GRID -->
        <v-row class="mb-12 g-10">
          <v-col cols="12" md="6" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line indigo"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">توزيع الحالات</h3>
                    <p class="text-caption text-slate-400 font-weight-black">التصنيف الأكاديمي والخدمي</p>
                  </div>
                </div>
              </div>
              <div class="pa-6">
                <apexchart v-if="isLoaded" type="donut" height="240" :options="charts.studentsByStatus.options"
                  :series="charts.studentsByStatus.series" />
                <div class="leg-item-list w-100 mt-6 mt-lg-n6">
                  <div v-for="(label, idx) in dashboardData?.charts?.students_by_status?.labels" :key="idx"
                    class="kpi-micro-box mb-2">
                    <span class="label">{{ label }}</span>
                    <span class="val">{{ formatNumber(dashboardData?.charts?.students_by_status?.values?.[idx])
                      }}</span>
                  </div>
                </div>
              </div>
            </div>
          </v-col>

          <v-col cols="12" md="6" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-1'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line amber"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">أداء الخدمات</h3>
                    <p class="text-caption text-slate-400 font-weight-black">متابعة طلبات المستفيدين</p>
                  </div>
                </div>
              </div>
              <div class="pa-6">
                <apexchart v-if="isLoaded" type="donut" height="240" :options="charts.servicesByStatus.options"
                  :series="charts.servicesByStatus.series" />
                <div class="leg-item-list w-100 mt-6 mt-lg-n6">
                  <div v-for="(label, idx) in dashboardData?.charts?.services_by_status?.labels" :key="idx"
                    class="kpi-micro-box mb-2">
                    <span class="label">{{ label }}</span>
                    <span class="val">{{ formatNumber(dashboardData?.charts?.services_by_status?.values?.[idx])
                      }}</span>
                  </div>
                </div>
              </div>
            </div>
          </v-col>

          <v-col cols="12" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-2'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line blue"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">الكثافة العددية</h3>
                    <p class="text-caption text-slate-400 font-weight-black">توزيع الكليات والتخصصات</p>
                  </div>
                </div>
              </div>
              <div class="pa-8">
                <apexchart v-if="isLoaded" type="bar" height="400" :options="charts.topColleges.options"
                  :series="charts.topColleges.series" />
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- 5. INSTITUTIONAL HEALTH & PERFORMANCE MATRIX -->
        <v-row class="mb-12 g-10">
          <v-col cols="12" md="6" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line emerald"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">توازن الصحة المؤسسية</h3>
                    <p class="text-caption text-slate-400 font-weight-black">توزيع الكفاءة بين القطاعات</p>
                  </div>
                </div>
              </div>
              <div class="pa-6 d-flex flex-column align-center">
                <apexchart v-if="isLoaded" type="radar" height="350" :options="charts.kpiHealthRadar.options"
                  :series="charts.kpiHealthRadar.series" />
                <div class="radar-legend mt-n4">
                  <v-chip size="x-small" color="indigo" class="mx-1">الحالي</v-chip>
                  <v-chip size="x-small" color="slate" class="mx-1">المستهدف</v-chip>
                </div>
              </div>
            </div>
          </v-col>

          <v-col cols="12" md="6" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-1'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line indigo"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">زخم الإنجاز الفعلي</h3>
                    <p class="text-caption text-slate-400 font-weight-black">مؤشر التنفيذ التراكمي %</p>
                  </div>
                </div>
              </div>
              <div class="pa-8">
                <apexchart v-if="isLoaded" type="bar" height="320" :options="charts.kpiBenchmarks.options"
                  :series="charts.kpiBenchmarks.series" />
              </div>
            </div>
          </v-col>

          <v-col cols="12" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-2'">
              <div class="panel-header d-flex justify-space-between align-center pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line rose"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">تدفق العمليات اللحظي</h3>
                    <p class="text-caption text-slate-400 font-weight-black">نبض النشاط التنظيمي</p>
                  </div>
                </div>
                <div class="live-indicator">
                  <div class="pulse-dot"></div>
                  <span class="text-caption font-weight-black text-rose">مباشر</span>
                </div>
              </div>
              <div class="pa-6">
                <!-- Activity Pulse Chart -->
                <div class="pulse-chart-wrap bg-slate-50 rounded-xl pa-4 mb-6">
                  <div class="d-flex justify-space-between align-center mb-2 px-2">
                    <span class="text-caption font-weight-black text-slate-400">كثافة النشاط (24 ساعة)</span>
                    <v-icon color="indigo" size="16">mdi-chart-bell-curve-cumulative</v-icon>
                  </div>
                  <apexchart v-if="isLoaded" type="area" height="100" :options="charts.activityVolumeTrend.options"
                    :series="charts.activityVolumeTrend.series" />
                </div>

                <div class="alert-stack">
                  <div v-for="(alert, i) in dashboardData?.alerts" :key="i" class="alert-pro-card mb-3"
                    :class="alert.type">
                    <div class="d-flex align-center ga-4">
                      <div class="alert-icon-wrap shadow-sm">
                        <v-icon size="20">{{ alert.type === 'danger' ? 'mdi-alert-octagon' : 'mdi-shield-alert'
                        }}</v-icon>
                      </div>
                      <div class="flex-grow-1">
                        <div class="alert-title">{{ alert.title }}</div>
                        <div class="alert-msg">{{ alert.message }}</div>
                      </div>
                      <div class="alert-count">{{ alert.count }}</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- 6. ANALYTICAL PERFORMANCE DEEP-DIVE -->
        <v-row class="mb-12 g-10">
          <v-col cols="12" lg="8">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line emerald"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">تفاصيل مؤشرات الأداء المستهدفة</h3>
                    <p class="text-caption text-slate-400 font-weight-black">تحليل مقارن للقيمة المستهدفة مقابل المحققة
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-8">
                <v-row align="center">
                  <v-col cols="12" md="5">
                    <apexchart v-if="isLoaded" type="polarArea" height="340"
                      :options="charts.performancePolarScale.options" :series="charts.performancePolarScale.series" />
                  </v-col>
                  <v-col cols="12" md="7">
                    <div v-for="kpi in dashboardData?.kpis" :key="kpi.name"
                      class="metric-glass-card pa-5 mb-4 hover-lift">
                      <div class="d-flex justify-space-between align-center mb-3">
                        <div class="d-flex align-center ga-3">
                          <div class="icon-circle shadow-sm" :class="'bg-' + kpi.status + '-lighten-5'">
                            <v-icon :color="kpi.status" size="18">mdi-target-variant</v-icon>
                          </div>
                          <div>
                            <div class="text-caption text-slate-400 font-weight-black">{{ kpi.name_en }}</div>
                            <div class="text-subtitle-1 font-weight-black text-slate-800">{{ kpi.name }}</div>
                          </div>
                        </div>
                        <div class="text-h5 font-weight-black" :class="'text-' + kpi.status">{{ kpi.achievement }}%
                        </div>
                      </div>
                      <div class="pro-linear-wrap" style="height: 6px; background: #f1f5f9;">
                        <div class="pro-linear-fill" :class="'bg-' + kpi.status"
                          :style="{ width: kpi.achievement + '%' }">
                        </div>
                      </div>
                    </div>
                  </v-col>
                </v-row>
              </div>
            </div>
          </v-col>

          <v-col cols="12" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-1'">
              <div class="panel-header d-flex justify-space-between align-center pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line indigo"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">سجل الأنشطة التنظيمية</h3>
                    <p class="text-caption text-slate-400 font-weight-black">آخر العمليات المكتملة</p>
                  </div>
                </div>
              </div>
              <div class="pa-6">
                <div class="advanced-timeline pl-2">
                  <div v-for="(act, i) in dashboardData?.recent_activities" :key="i" class="activity-node"
                    :class="{ 'latest-node': i === 0 }" v-animate="'fade-up-' + i">

                    <!-- Timeline Vector -->
                    <div class="node-line"></div>

                    <!-- Activity Icon Portal -->
                    <div class="node-portal">
                      <v-icon size="16">{{ getActivityIcon(act.title) }}</v-icon>
                      <div class="portal-pulse" v-if="i === 0"></div>
                    </div>

                    <!-- Activity Content Card -->
                    <div class="node-content-glass">
                      <div class="d-flex justify-space-between align-center mb-2">
                        <div class="d-flex align-center ga-2">
                          <span class="act-type-tag">{{ act.title }}</span>
                          <v-icon size="12" color="slate-lighten-2">mdi-circle-small</v-icon>
                          <span class="act-time-stamp">{{ formatTime(act.timestamp) }}</span>
                        </div>
                        <v-chip size="x-small" :color="i === 0 ? 'indigo' : 'slate-lighten-3'" variant="flat"
                          class="font-weight-black">
                          {{ i === 0 ? 'مباشر' : 'مكتمل' }}
                        </v-chip>
                      </div>
                      <p class="act-description-text mb-0">{{ act.description }}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import apexchart from "vue3-apexcharts";
import { state } from "@/store/state";
import shared from "external-components";

const isLoaded = ref(false);
const loading = ref(false);
const currentTime = ref('');

const filters = ref({
  period: 'monthly',
  start_date: '',
  end_date: ''
});

const periodOptions = [
  { title: 'يومي', value: 'daily' },
  { title: 'أسبوعي', value: 'weekly' },
  { title: 'شهري', value: 'monthly' },
  { title: 'فصلي', value: 'semester' },
  { title: 'سنوي', value: 'yearly' }
];

const updateClock = () => {
  const now = new Date();
  currentTime.value = now.toLocaleTimeString('ar-YE', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
};

const dashboardData = ref(null);

const fetchDashboardData = async () => {
  loading.value = true;
  try {
    const response = await shared.api.get("system-management/dashboard/main/", {
      params: filters.value
    });
    dashboardData.value = response.data;
    isLoaded.value = true;
  } catch (error) {
    console.error("Main Dashboard API Error:", error);
  } finally {
    loading.value = false;
  }
};

const getActivityIcon = (title) => {
  if (!title) return 'mdi-lightning-bolt';
  const lower = title.toLowerCase();
  if (lower.includes('خدمة') || lower.includes('req')) return 'mdi-face-agent';
  if (lower.includes('مالي') || lower.includes('رسوم')) return 'mdi-cash-check';
  if (lower.includes('طالب')) return 'mdi-account-plus';
  return 'mdi-lightning-bolt';
};

const formatTime = (ts) => {
  if (!ts) return '';
  if (ts.includes('T')) return ts.split('T')[1].substring(0, 5);
  return ts;
};

onMounted(() => {
  updateClock();
  setInterval(updateClock, 1000);
  fetchDashboardData();
});

const isDark = computed(() => state.theme?.name_en === 'darkTheme' || state.theme?.name_en === 'dark');

const masterStats = computed(() => {
  const stats = dashboardData.value?.statistics;
  const comparisons = dashboardData.value?.comparisons;

  return [
    {
      label: 'إجمالي الطلاب',
      value: stats?.overview?.total_students || 0,
      unit: 'طالب',
      icon: 'mdi-account-school',
      theme: 'indigo-theme',
      trend: comparisons?.students?.percentage || 0,
      progress: Math.round(((stats?.overview?.active_students || 0) / (stats?.overview?.total_students || 1)) * 100) || 0,
      color: '#6366f1',
      desc: `نشط: ${stats?.overview?.active_students || 0}`
    },
    {
      label: 'القوة التشغيلية',
      value: stats?.overview?.total_employees || 0,
      unit: 'موظف',
      icon: 'mdi-account-tie',
      theme: 'emerald-theme',
      trend: 0,
      progress: Math.round(((stats?.employees?.active || 0) / (stats?.employees?.total || 1)) * 100) || 0,
      color: '#10b981',
      desc: `منجز الخدمات: ${stats?.services?.completed || 0}`
    },
    {
      label: 'خريجو المؤسسة',
      value: stats?.overview?.total_graduates || 0,
      unit: 'خريج',
      icon: 'mdi-school',
      theme: 'amber-theme',
      trend: 0,
      progress: 100,
      color: '#f59e0b',
      desc: `لهذا العام: ${stats?.overview?.graduates_this_year || 0}`
    },
    {
      label: 'إجمالي الخدمات',
      value: stats?.services?.total_in_period || 0,
      unit: 'طلب',
      icon: 'mdi-shield-check',
      theme: 'rose-theme',
      trend: comparisons?.services?.percentage || 0,
      progress: Math.round(((stats?.services?.completed || 0) / (stats?.services?.total_in_period || 1)) * 100) || 0,
      color: '#f43f5e',
      desc: `مرفوض: ${stats?.services?.rejected || 0}`
    }
  ];
});

const charts = computed(() => {
  const dark = isDark.value;
  const textColor = dark ? '#94a3b8' : '#64748b';
  const gridColor = dark ? '#334155' : '#f1f5f9';
  const data = dashboardData.value?.charts || {};
  const kpis = dashboardData.value?.kpis || [];
  const stats = dashboardData.value?.statistics || {};

  return {
    studentTrend: {
      series: [{ name: 'تسجيل جديد', data: data.students_trend?.values || [] }],
      options: {
        chart: { toolbar: { show: false }, fontFamily: 'Noto Kufi Arabic, sans-serif' },
        stroke: { curve: 'smooth', width: 3 },
        fill: { type: 'gradient', gradient: { opacityFrom: 0.4, opacityTo: 0 } },
        colors: ['#6366f1'],
        xaxis: { categories: data.students_trend?.labels || [], labels: { style: { colors: textColor } } },
        yaxis: { labels: { style: { colors: textColor } } },
        grid: { borderColor: gridColor },
        theme: { mode: dark ? 'dark' : 'light' }
      }
    },
    topColleges: {
      series: [{ name: 'طلاب', data: data.top_colleges?.values || [] }],
      options: {
        chart: { toolbar: { show: false } },
        plotOptions: { bar: { borderRadius: 10, distributed: true, horizontal: true } },
        colors: ['#3b82f6', '#818cf8', '#10b981', '#f59e0b', '#f43f5e'],
        xaxis: { categories: data.top_colleges?.labels || [], labels: { style: { colors: textColor } } },
        yaxis: { labels: { style: { colors: textColor } } },
        legend: { show: false },
        theme: { mode: dark ? 'dark' : 'light' }
      }
    },
    studentsByStatus: {
      series: data.students_by_status?.values || [],
      options: {
        labels: data.students_by_status?.labels || [],
        colors: ['#6366f1', '#10b981', '#f59e0b', '#f43f5e'],
        plotOptions: { pie: { donut: { size: '75%' } } },
        stroke: { width: 0 },
        legend: { show: false },
        theme: { mode: dark ? 'dark' : 'light' }
      }
    },
    servicesByStatus: {
      series: data.services_by_status?.values || [],
      options: {
        labels: data.services_by_status?.labels || [],
        colors: ['#f59e0b', '#3b82f6', '#10b981', '#ef4444'],
        plotOptions: { pie: { donut: { size: '75%' } } },
        stroke: { width: 0 },
        legend: { show: false },
        theme: { mode: dark ? 'dark' : 'light' }
      }
    },
    financialAnalysis: {
      series: [
        { name: 'المبالغ المحصلة', type: 'column', data: [stats.financial?.total_fees_collected || 0] },
        { name: 'المبالغ المستحقة', type: 'line', data: [stats.financial?.outstanding || 0] }
      ],
      options: {
        chart: { stacked: false, toolbar: { show: false } },
        stroke: { width: [0, 4], curve: 'smooth' },
        plotOptions: { bar: { columnWidth: '35%', borderRadius: 12 } },
        colors: ['#10b981', '#f43f5e'],
        xaxis: { categories: ['إجمالي التدفق المالي'], labels: { style: { colors: textColor, fontWeight: 900 } } },
        yaxis: { labels: { formatter: v => formatNumber(v), style: { colors: textColor } } },
        tooltip: { shared: true, intersect: false },
        legend: { position: 'bottom', labels: { colors: textColor } },
        theme: { mode: dark ? 'dark' : 'light' }
      }
    },
    performancePolarScale: {
      series: kpis.map(k => k.achievement || 0),
      options: {
        chart: { type: 'polarArea' },
        labels: kpis.map(k => k.name || ''),
        fill: { opacity: 0.8 },
        stroke: { width: 1, colors: [gridColor] },
        theme: { mode: dark ? 'dark' : 'light', palette: 'palette1' },
        plotOptions: { polarArea: { rings: { strokeWidth: 0 }, spokes: { strokeWidth: 0 } } },
        legend: { position: 'bottom', labels: { colors: textColor } }
      }
    },
    activityVolumeTrend: {
      series: [{ name: 'كثافة النشاط', data: [31, 40, 28, 51, 42, 109, 100] }],
      options: {
        chart: { type: 'area', height: 100, sparkline: { enabled: true } },
        stroke: { curve: 'smooth', width: 2 },
        fill: { type: 'gradient', gradient: { shadeIntensity: 1, opacityFrom: 0.4, opacityTo: 0 } },
        colors: ['#6366f1'],
        tooltip: { enabled: false }
      }
    },
    kpiHealthRadar: {
      series: [
        { name: 'القيمة الحالية', data: kpis.map(k => k.value || 0) },
        { name: 'المستهدف', data: kpis.map(k => k.target || 0) }
      ],
      options: {
        chart: { type: 'radar', toolbar: { show: false }, dropShadow: { enabled: true, blur: 1, left: 1, top: 1 } },
        colors: ['#6366f1', '#94a3b8'],
        plotOptions: { radar: { size: 100, polygons: { strokeColors: gridColor, fill: { colors: [dark ? '#1e293b' : '#f8fafc', dark ? '#0f172a' : '#fff'] } } } },
        stroke: { width: 2 },
        fill: { opacity: 0.2 },
        markers: { size: 4, strokeWidth: 2 },
        xaxis: { categories: kpis.map(k => k.name || ''), labels: { style: { colors: textColor, fontSize: '11px', fontWeight: 900 } } },
        yaxis: { show: false },
        legend: { position: 'bottom', labels: { colors: textColor } },
        theme: { mode: dark ? 'dark' : 'light' }
      }
    },
    kpiBenchmarks: {
      series: [{ name: 'نسبة الإنجاز', data: kpis.map(k => k.achievement || 0) }],
      options: {
        chart: { type: 'bar', toolbar: { show: false } },
        plotOptions: { bar: { borderRadius: 8, columnWidth: '40%', distributed: true, dataLabels: { position: 'top' } } },
        colors: ['#6366f1', '#3b82f6', '#10b981'],
        dataLabels: { enabled: true, formatter: v => v + '%', style: { fontSize: '12px', fontWeight: 900 } },
        xaxis: { categories: kpis.map(k => (k.name_en || k.name || '').split(' ')[0]), labels: { style: { colors: textColor, fontWeight: 700 } } },
        yaxis: { labels: { show: false } },
        grid: { show: false },
        legend: { show: false },
        theme: { mode: dark ? 'dark' : 'light' }
      }
    }
  };
});

const formatNumber = (v) => new Intl.NumberFormat().format(v || 0);
const formatCurrency = (v) => new Intl.NumberFormat().format(v || 0) + ' ر.ي';
</script>

<style scoped>

.academic-elite-dashboard {
  min-height: 100vh;
  background: #f8fafc;
  font-family: 'Plus Jakarta Sans', 'Noto Kufi Arabic', sans-serif;
  position: relative;
  direction: rtl;
  overflow-x: hidden;
}

.atmosphere {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
}

.grid-texture {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(99, 102, 241, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(99, 102, 241, 0.03) 1px, transparent 1px);
  background-size: 40px 40px;
}

.noise-layer {
  position: absolute;
  inset: 0;
  background: url('https://grainy-gradients.vercel.app/noise.svg');
  opacity: 0.05;
  filter: contrast(150%) brightness(100%);
}

.scroll-container {
  position: relative;
  z-index: 10;
  max-width: 1750px;
  margin: 0 auto;
  padding: 2rem;
}

/* Official Institutional Header */
.executive-header {
  position: relative;
  z-index: 10;
}

.official-glass-card {
  background: rgba(255, 255, 255, 0.9);
  /* backdrop-filter: blur(15px); */
  /* -webkit-backdrop-filter: blur(15px); */
  border-radius: 20px;
  border: 1px solid rgba(226, 232, 240, 0.8);
  box-shadow:
    0 4px 6px -1px rgba(0, 0, 0, 0.05),
    0 10px 15px -3px rgba(0, 0, 0, 0.02);
}

.brand-monogram {
  position: relative;
  width: 60px;
  height: 60px;
}

.monogram-frame {
  width: 100%;
  height: 100%;
  background: #f8fafc;
  border: 2px solid #e2e8f0;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  z-index: 2;
}

.frame-edge {
  position: absolute;
  inset: -4px;
  border: 1px solid #c7d2fe;
  border-radius: 20px;
  opacity: 0.5;
}

.header-title {
  font-size: 1.75rem;
  font-weight: 800;
  color: #1e293b;
}

.official-command-dock {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.02);
  padding: 8px;
}

.dock-select-official {
  width: 130px;
}

.dock-select-official :deep(.v-field) {
  border-radius: 12px !important;
  background: white !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05) !important;
  border: 1px solid #e2e8f0 !important;
}

.dock-date-input {
  width: 140px;
}

.dock-date-input :deep(.v-field) {
  border-radius: 12px !important;
  background: white !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05) !important;
  border: 1px solid #e2e8f0 !important;
  padding-right: 8px !important;
}

.dock-separator {
  width: 1px;
  height: 30px;
  background: #e2e8f0;
  margin: 0 10px;
}

.dock-action-btn {
  border-radius: 12px !important;
  font-weight: 900 !important;
}

/* Architecture Cards */
.architecture-card {
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.95);
  /* backdrop-filter: blur(8px); */
  border: 1px solid rgba(255, 255, 255, 0.9);
  position: relative;
  overflow: hidden;
  height: 100%;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02), 0 4px 12px -4px rgba(0, 0, 10, 0.06);
  transition: all 0.3s ease;
}

.architecture-card:hover {
  transform: translateY(-4px);
  border-color: rgba(203, 213, 225, 0.6);
  box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.06), 0 12px 24px -8px rgba(0, 0, 0, 0.1);
}

.card-background {
  position: absolute;
  inset: 0;
  z-index: 1;
  opacity: 0.4;
}

.card-background .mesh {
  position: absolute;
  inset: 0;
  background-image: radial-gradient(#cbd5e1 0.5px, transparent 0.5px);
  background-size: 12px 12px;
  opacity: 0.2;
}

.card-background .glow {
  position: absolute;
  top: -20%;
  right: -20%;
  width: 140%;
  height: 140%;
  transition: opacity 0.6s ease;
  filter: blur(40px);
  opacity: 0;
  z-index: 0;
}

.architecture-card:hover .glow {
  opacity: 0.6;
}

.card-content {
  position: relative;
  z-index: 2;
  padding: 32px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.icon-portal {
  width: 60px;
  height: 60px;
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

/* Themes */
.indigo-theme {
  --card-accent: #6366f1;
  color: #6366f1;
}

.emerald-theme {
  --card-accent: #10b981;
  color: #10b981;
}

.amber-theme {
  --card-accent: #f59e0b;
  color: #f59e0b;
}

.rose-theme {
  --card-accent: #f43f5e;
  color: #f43f5e;
}

.indigo-theme .icon-portal {
  background: #eef2ff;
  color: #6366f1;
}

.emerald-theme .icon-portal {
  background: #ecfdf5;
  color: #10b981;
}

.amber-theme .icon-portal {
  background: #fffbeb;
  color: #f59e0b;
}

.rose-theme .icon-portal {
  background: #fff1f2;
  color: #f43f5e;
}

.architecture-card .glow {
  background: radial-gradient(circle at center, var(--card-accent) 0%, transparent 70%);
}

.trend-tag {
  padding: 4px 10px;
  border-radius: 8px;
  font-size: 0.7rem;
  font-weight: 900;
  display: flex;
  align-items: center;
  gap: 4px;
}

.trend-tag.up {
  background: #ecfdf5;
  color: #059669;
}

.trend-tag.stable {
  background: #f1f5f9;
  color: #64748b;
}

.card-mid .subject {
  font-size: 0.8rem;
  font-weight: 900;
  color: #94a3b8;
  letter-spacing: 0.05em;
}

.card-mid .value {
  font-size: 2.8rem;
  font-weight: 900;
  color: #0f172a;
  line-height: 1;
}

.card-mid .unit {
  font-size: 1rem;
  font-weight: 800;
  color: #cbd5e1;
}

.card-footer .desc {
  font-size: 0.75rem;
  font-weight: 700;
  color: #64748b;
}

.perc-chip {
  padding: 2px 8px;
  border-radius: 6px;
  font-size: 0.75rem;
  font-weight: 900;
}

.pro-linear-wrap {
  height: 6px;
  background: #f8fafc;
  border-radius: 99px;
  overflow: hidden;
}

.pro-linear-fill {
  height: 100%;
  border-radius: 99px;
  transition: width 1s ease;
}

/* Intelligence Glass Panels */
.intelligence-glass {
  background: white;
  border-radius: 28px;
  border: 1.5px solid #f1f5f9;
  overflow: hidden;
}

.accent-line {
  width: 6px;
  height: 32px;
  border-radius: 10px;
}

.accent-line.indigo {
  background: #6366f1;
}

.accent-line.emerald {
  background: #10b981;
}

.accent-line.amber {
  background: #f59e0b;
}

.accent-line.blue {
  background: #3b82f6;
}

.accent-line.rose {
  background: #f43f5e;
}

.pro-toggle {
  background: #f1f5f9 !important;
  border-radius: 12px !important;
  padding: 4px !important;
}

.pro-toggle .v-btn {
  border-radius: 10px !important;
  font-weight: 700 !important;
}

.kpi-micro-box {
  background: #f8fafc;
  border-radius: 16px;
  padding: 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border: 1px solid transparent;
  transition: 0.2s;
}

.kpi-micro-box:hover {
  border-color: #e2e8f0;
  transform: translateX(-5px);
  background: #fff;
}

.kpi-micro-box .label {
  font-size: 0.8rem;
  font-weight: 700;
  color: #64748b;
}

.kpi-micro-box .val {
  font-size: 1rem;
  font-weight: 900;
  color: #1e293b;
}

.indicator-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.donut-nexus {
  position: relative;
}

.donut-center-info {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
}

.donut-center-info .total {
  display: block;
  font-size: 2rem;
  font-weight: 900;
  color: #1e293b;
  line-height: 1;
}

.donut-center-info .sub {
  font-size: 0.75rem;
  font-weight: 700;
  color: #94a3b8;
}

/* Title Accents */
.title-accent {
  width: 4px;
  height: 40px;
  border-radius: 10px;
}

.title-accent.blue {
  background: #3b82f6;
}

.title-accent.indigo {
  background: #6366f1;
}

.title-accent.emerald {
  background: #10b981;
}

.title-accent.rose {
  background: #f43f5e;
}

.matrix-item-pro {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  background: #f8fafc;
  border-radius: 18px;
  margin-bottom: 12px;
}

.item-icon-pro {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
}

.item-details-pro .message {
  font-size: 0.9rem;
  font-weight: 800;
  color: #334155;
}

.item-details-pro .timestamp {
  font-size: 0.7rem;
  color: #94a3b8;
  font-weight: 700;
}

.status-radar-pro {
  width: 40px;
  height: 40px;
  background: #f43f5e;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8px 16px -4px rgba(244, 63, 94, 0.4);
}

/* Theme Dark Overrides */
.theme-dark {
  background: #0f172a;
}

.theme-dark .official-glass-card,
.theme-dark .intelligence-glass,
.theme-dark .architecture-card {
  background: #1e293b;
  border-color: #334155;
  color: white;
}

.theme-dark .header-title {
  background: linear-gradient(90deg, #f1f5f9, #cbd5e1);
  -webkit-background-clip: text;
}

.theme-dark .official-command-dock,
.theme-dark .kpi-micro-box,
.theme-dark .matrix-item-pro {
  background: #334155;
  border-color: #475569;
}

.theme-dark .card-mid .value {
  color: white;
}

/* Universal Dynamics */
[v-animate] {
  opacity: 0;
}

[data-is-loaded="true"] [v-animate^="fade-up"] {
  animation: sUp 0.8s ease forwards;
}

[data-is-loaded="true"] [v-animate="fade-down"] {
  animation: sDown 0.8s ease forwards;
}

@keyframes sUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes sDown {
  from {
    opacity: 0;
    transform: translateY(-30px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

[v-animate="fade-up-0"] {
  animation-delay: 0.1s;
}

[v-animate="fade-up-1"] {
  animation-delay: 0.2s;
}

[v-animate="fade-up-2"] {
  animation-delay: 0.3s;
}

[v-animate="fade-up-3"] {
  animation-delay: 0.4s;
}

.live-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(244, 63, 94, 0.1);
  padding: 6px 12px;
  border-radius: 20px;
}

.pulse-dot {
  width: 8px;
  height: 8px;
  background: #f43f5e;
  border-radius: 50%;
  animation: pulse-ring 1.5s infinite;
}

@keyframes pulse-ring {
  0% {
    transform: scale(0.8);
    opacity: 1;
  }

  100% {
    transform: scale(2.4);
    opacity: 0;
  }
}

/* Alert Cards */
.alert-pro-card {
  padding: 16px;
  border-radius: 16px;
  border: 1px solid transparent;
  transition: all 0.3s ease;
}

.alert-pro-card.warning {
  background: #fffbeb;
  border-color: #fef3c7;
}

.alert-pro-card.danger {
  background: #fef2f2;
  border-color: #fee2e2;
}

.alert-icon-wrap {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
}

.warning .alert-icon-wrap {
  color: #f59e0b;
}

.danger .alert-icon-wrap {
  color: #f43f5e;
}

.alert-title {
  font-size: 0.85rem;
  font-weight: 900;
  color: #1e293b;
}

.alert-msg {
  font-size: 0.75rem;
  color: #64748b;
  font-weight: 700;
}

.alert-count {
  font-size: 1.2rem;
  font-weight: 900;
  color: #1e293b;
}

/* Advanced Professional Timeline */
.advanced-timeline {
  position: relative;
  display: flex;
  flex-direction: column;
}

.activity-node {
  position: relative;
  padding-right: 48px;
  padding-bottom: 32px;
}

.activity-node:last-child {
  padding-bottom: 0;
}

.node-line {
  position: absolute;
  right: 17px;
  top: 36px;
  bottom: -4px;
  width: 2px;
  background: linear-gradient(180deg, #e2e8f0 0%, transparent 100%);
  z-index: 1;
}

.activity-node:last-child .node-line {
  display: none;
}

.node-portal {
  position: absolute;
  right: 0;
  top: 0;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: white;
  border: 2px solid #f1f5f9;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
  color: #64748b;
  transition: all 0.3s ease;
}

.latest-node .node-portal {
  background: #6366f1;
  border-color: #818cf8;
  color: white;
  box-shadow: 0 0 15px rgba(99, 102, 241, 0.4);
}

.portal-pulse {
  position: absolute;
  inset: -4px;
  border-radius: 50%;
  border: 2px solid #6366f1;
  opacity: 0;
  animation: pulse-ring 2s cubic-bezier(0.24, 0, 0.38, 1) infinite;
}

@keyframes pulse-ring {
  0% {
    transform: scale(0.7);
    opacity: 0;
  }

  50% {
    opacity: 0.5;
  }

  100% {
    transform: scale(1.3);
    opacity: 0;
  }
}

.node-content-glass {
  background: rgba(255, 255, 255, 0.6);
  /* backdrop-filter: blur(10px); */
  border: 1px solid rgba(241, 245, 249, 0.8);
  border-radius: 18px;
  padding: 16px;
  transition: all 0.3s ease;
}

.node-content-glass:hover {
  transform: translateX(-5px);
  background: white;
  box-shadow: 0 10px 20px -5px rgba(0, 0, 0, 0.05);
  border-color: #6366f130;
}

.act-type-tag {
  font-size: 0.85rem;
  font-weight: 900;
  color: #1e293b;
}

.act-time-stamp {
  font-size: 0.75rem;
  font-weight: 700;
  color: #94a3b8;
}

.act-description-text {
  font-size: 0.8rem;
  color: #64748b;
  font-weight: 600;
  line-height: 1.5;
}

/* Theme Dark Overrides for Timeline */
.theme-dark .node-portal {
  background: #1e293b;
  border-color: #334155;
}

.theme-dark .node-content-glass {
  background: rgba(30, 41, 59, 0.5);
  border-color: rgba(255, 255, 255, 0.05);
}

.theme-dark .node-content-glass:hover {
  background: rgba(30, 41, 59, 0.8);
}

.theme-dark .act-type-tag {
  color: white;
}

.theme-dark .act-description-text {
  color: #94a3b8;
}

.theme-dark .node-line {
  background: linear-gradient(180deg, #334155 0%, transparent 100%);
}

/* === Universal Responsiveness System === */
@media (max-width: 1400px) {
  .scroll-container {
    padding: 30px;
  }
}

@media (max-width: 1264px) {
  .card-mid .value {
    font-size: 2.2rem;
  }

  .intelligence-glass {
    border-radius: 20px;
  }
}

@media (max-width: 960px) {
  .executive-header {
    margin-bottom: 30px !important;
  }

  .header-inner {
    flex-direction: column !important;
    align-items: center !important;
    text-align: center;
    gap: 24px !important;
    padding: 24px !important;
  }

  .branding-official {
    flex-direction: column;
    gap: 16px !important;
  }

  .header-title {
    font-size: 1.5rem !important;
  }

  .official-command-dock {
    width: 100%;
    flex-wrap: wrap;
    justify-content: center;
    gap: 12px !important;
    padding: 12px !important;
  }

  .dock-select-official,
  .date-dock-group,
  .dock-action-btn {
    width: 100% !important;
  }

  .dock-separator {
    display: none;
  }

  .card-mid .value {
    font-size: 2rem;
  }
}

@media (max-width: 600px) {
  .scroll-container {
    padding: 16px;
  }

  .header-inner {
    padding: 20px 16px !important;
  }

  .brand-monogram {
    width: 50px;
    height: 50px;
  }

  .header-title {
    font-size: 1.3rem !important;
  }

  .official-command-dock {
    flex-direction: column;
    padding: 16px !important;
  }

  .date-dock-group {
    flex-direction: column;
    width: 100% !important;
    gap: 12px !important;
  }

  .dock-date-input {
    width: 100% !important;
  }

  .dock-date-input :deep(.v-field) {
    padding-right: 12px !important;
  }

  .architecture-card {
    border-radius: 18px;
  }

  .card-content {
    padding: 24px;
  }

  .icon-portal {
    width: 50px;
    height: 50px;
  }

  .card-mid .value {
    font-size: 1.8rem;
  }

  /* Intelligence Hub Adjustments */
  .panel-header,
  .panel-header-pro {
    padding: 20px 16px 0 !important;
  }

  .pa-10,
  .pa-8,
  .pa-6 {
    padding: 16px !important;
  }

  /* List & Grid spacing */
  .g-10,
  .g-8,
  .g-6 {
    gap: 16px !important;
  }
}

@media (max-width: 400px) {
  .header-title {
    font-size: 1.15rem !important;
  }

  .card-mid .value {
    font-size: 1.6rem;
  }
}

/* Theme Dark Overrides */
.theme-dark .pulse-chart-wrap {
  background: #1e293b !important;
  border-color: #334155;
}

.theme-dark .timeline-pro-item {
  border-right-color: #334155;
}

.theme-dark .icon-circle {
  background: #0f172a !important;
}

.theme-dark .timeline-marker {
  border-color: #1e293b;
}

.theme-dark .bg-slate-50 {
  background: #1e293b !important;
}

.theme-dark .text-slate-900,
.theme-dark .text-slate-800 {
  color: white !important;
}

.theme-dark .text-slate-400,
.theme-dark .text-slate-500 {
  color: #94a3b8 !important;
}
</style>
