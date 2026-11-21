<template>
  <div
    class="academic-elite-dashboard"
    :class="{ 'theme-dark': isDark }"
    :data-is-loaded="isLoaded"
  >
    <!-- Premium Atmosphere Layer -->
    <div class="atmosphere">
      <div class="grid-texture"></div>
      <div class="noise-layer"></div>
    </div>

    <div class="scroll-container" v-if="dashboardData">
      <div class="dashboard-core">
        <!-- Official Institutional Header -->
        <header class="executive-header mb-10 mb-md-15" v-animate="'fade-down'">
          <div class="official-glass-card">
            <div
              class="
                header-inner
                d-flex
                flex-column flex-lg-row
                align-center
                justify-space-between
                pa-4 pa-md-6
                ga-6
              "
            >
              <!-- Left: Institutional Branding -->
              <div class="branding-official d-flex align-center ga-4 ga-md-5">
                <div class="brand-monogram">
                  <div class="monogram-frame">
                    <v-icon color="indigo-darken-3" size="30"
                      >mdi-account-group-outline</v-icon
                    >
                  </div>
                  <div class="frame-edge"></div>
                </div>
                <div class="title-block">
                  <h1 class="header-title tracking-tight text-slate-900 mb-0">
                    لوحة شؤون الموظفين
                  </h1>
                  <div class="d-flex align-center ga-2 mt-1 flex-wrap">
                    <v-chip
                      size="x-small"
                      color="primary"
                      variant="flat"
                      class="font-weight-black px-2"
                    >
                      جامعة
                    </v-chip>
                    <span class="text-caption text-slate-400 font-weight-bold">
                      جامعة العلوم والتكنولوجيا | {{ filters.period }}
                    </span>
                  </div>
                </div>
              </div>

              <!-- Right: Professional Tools & Command Dock -->
              <div class="tools-official w-100 w-lg-auto">
                <div
                  class="
                    official-command-dock
                    d-flex
                    flex-column flex-sm-row
                    align-center
                    ga-2
                    pa-2
                  "
                >
                  <div class="filter-item w-100 w-sm-auto px-1">
                    <v-select
                      v-model="filters.period"
                      :items="periodOptions"
                      variant="solo"
                      flat
                      density="compact"
                      hide-details
                      class="dock-select-official"
                      @update:model-value="fetchDashboardData"
                    >
                      <template v-slot:prepend-inner>
                        <v-icon size="16" color="indigo"
                          >mdi-sort-variant</v-icon
                        >
                      </template>
                    </v-select>
                  </div>
                  <div class="dock-separator d-none d-sm-block"></div>
                  <div
                    class="
                      date-dock-group
                      d-flex
                      align-center
                      ga-2
                      px-0 px-sm-2
                      w-100 w-sm-auto
                      justify-center
                    "
                  >
                    <div class="date-input-wrap flex-grow-1">
                      <v-text-field
                        v-model="filters.start_date"
                        type="date"
                        variant="solo"
                        flat
                        density="compact"
                        hide-details
                        class="dock-date-input"
                        @change="fetchDashboardData"
                      ></v-text-field>
                    </div>
                    <v-icon color="slate-lighten-4" size="14"
                      >mdi-arrow-left-thin</v-icon
                    >
                    <div class="date-input-wrap flex-grow-1">
                      <v-text-field
                        v-model="filters.end_date"
                        type="date"
                        variant="solo"
                        flat
                        density="compact"
                        hide-details
                        class="dock-date-input"
                        @change="fetchDashboardData"
                      ></v-text-field>
                    </div>
                  </div>
                  <v-btn
                    class="dock-action-btn w-100 w-sm-auto"
                    variant="flat"
                    color="primary"
                    @click="fetchDashboardData"
                    :loading="loading"
                  >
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
          <v-col
            v-for="(card, i) in masterStats"
            :key="i"
            cols="12"
            sm="6"
            lg="3"
          >
            <div
              class="architecture-card"
              :class="card.theme"
              v-animate="'fade-up-' + i"
            >
              <div class="card-background">
                <div class="mesh"></div>
                <div class="glow"></div>
              </div>
              <div class="card-content">
                <div class="card-top d-flex justify-space-between align-center">
                  <div class="icon-portal">
                    <v-icon size="26">{{ card.icon }}</v-icon>
                  </div>
                  <div
                    class="trend-tag"
                    :class="card.trend > 0 ? 'up' : 'stable'"
                  >
                    <v-icon size="14">{{
                      card.trend > 0 ? "mdi-trending-up" : "mdi-check-decagram"
                    }}</v-icon>
                    <span>{{
                      card.trend > 0 ? "+" + card.trend + "%" : "مستقر"
                    }}</span>
                  </div>
                </div>

                <div class="card-mid mt-8">
                  <span class="subject text-uppercase">{{ card.label }}</span>
                  <div class="d-flex align-baseline ga-2 mt-2">
                    <h2 class="value tracking-tighter">
                      {{ formatNumber(card.value) }}
                    </h2>
                    <span class="unit">{{ card.unit }}</span>
                  </div>
                </div>

                <div class="card-footer mt-auto pt-6">
                  <div
                    class="
                      footer-meta
                      d-flex
                      justify-space-between
                      align-center
                      mb-3
                    "
                  >
                    <span class="desc">{{ card.desc }}</span>
                    <div
                      class="perc-chip"
                      :style="{
                        backgroundColor: card.color + '15',
                        color: card.color,
                      }"
                    >
                      {{ card.progress }}%
                    </div>
                  </div>
                  <div class="pro-linear-wrap">
                    <div
                      class="pro-linear-fill"
                      :style="{
                        width: card.progress + '%',
                        backgroundColor: card.color,
                        boxShadow: '0 0 10px ' + card.color + '60',
                      }"
                    ></div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- 3. MAIN INTELLIGENCE HUB -->
        <v-row class="mb-12 g-8">
          <v-col cols="12" lg="12">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div
                class="
                  panel-header
                  d-flex
                  justify-space-between
                  align-center
                  pa-6 pa-lg-10
                  pb-0
                "
              >
                <div class="d-flex align-center ga-4">
                  <div class="accent-line indigo"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      تحليل القوى العاملة بالأقسام
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      توزيع الكادر الإداري والتدريسي الفعلي
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6 pb-12">
                <apexchart
                  v-if="isLoaded"
                  type="bar"
                  height="400"
                  :options="charts.deptBar.options"
                  :series="charts.deptBar.series"
                />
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
                  <div class="accent-line amber"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      التوازن النوعي وإحصائيات الرصيد
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-black">
                      توزيع الجندر ومتوسط رصيد الإجازات
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6 d-flex flex-column align-center">
                <apexchart
                  v-if="isLoaded"
                  type="pie"
                  height="280"
                  :options="charts.genderPie.options"
                  :series="charts.genderPie.series"
                />
                <div class="kpi-mini-grid w-100 mt-6 px-4">
                  <div class="d-flex ga-2 mb-4">
                    <div class="kpi-micro-box bg-blue-lighten-5 flex-grow-1">
                      <span class="label">ذكور</span>
                      <span class="val">{{
                        dashboardData?.statistics?.employees?.by_gender?.male ||
                        0
                      }}</span>
                    </div>
                    <div class="kpi-micro-box bg-pink-lighten-5 flex-grow-1">
                      <span class="label">إناث</span>
                      <span class="val">{{
                        dashboardData?.statistics?.employees?.by_gender
                          ?.female || 0
                      }}</span>
                    </div>
                  </div>
                  <div
                    class="
                      metric-glass-card
                      pa-4
                      d-flex
                      justify-space-between
                      align-center
                      border-amber
                    "
                  >
                    <div>
                      <div
                        class="text-caption font-weight-black text-slate-400"
                      >
                        متوسط رصيد الإجازات المتبقي
                      </div>
                      <div
                        class="text-h5 font-weight-black text-amber-darken-3"
                      >
                        {{
                          dashboardData?.statistics?.leave_balances
                            ?.avg_remaining || 0
                        }}
                        يوم
                      </div>
                    </div>
                    <div class="text-right">
                      <div class="text-caption font-weight-bold text-slate-400">
                        لـ
                        {{
                          dashboardData?.statistics?.leave_balances
                            ?.total_employees_with_balance || 0
                        }}
                        موظف
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>

          <v-col cols="12" md="6" lg="5">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-1'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line indigo"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      اتجاه طلبات الإجازات
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-black">
                      رسم بياني يوضح نمو الطلبات شهرياً
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-8">
                <apexchart
                  v-if="isLoaded"
                  type="area"
                  height="300"
                  :options="charts.leavesTrend.options"
                  :series="charts.leavesTrend.series"
                />
              </div>
            </div>
          </v-col>

          <!-- Interactive Training Success (Premium Style) -->
          <v-col cols="12" lg="3">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-2'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line emerald"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      تحليل التدريب
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      إحصائيات البرامج التدريبية
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6 d-flex flex-column align-center">
                <apexchart
                  v-if="isLoaded"
                  type="donut"
                  :height="chartHeights.donut"
                  :options="charts.trainingDonut.options"
                  :series="charts.trainingDonut.series"
                />

                <div class="w-100 mt-4 px-2">
                  <div class="kpi-micro-box mb-2">
                    <span class="label">إجمالي الكورسات</span>
                    <span class="val">{{
                      dashboardData?.charts?.training?.total_courses || 0
                    }}</span>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- 5. PERFORMANCE HUB -->
        <v-row class="mb-12 g-10">
          <!-- Interactive KPI Flow Chart -->
          <v-col cols="12" lg="12">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line indigo"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      مؤشرات الأداء التشغيلية (KPIs)
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-black">
                      تحليل مقارن للمستهدف مقابل المحقق
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-8">
                <apexchart
                  v-if="isLoaded"
                  type="bar"
                  height="350"
                  :options="charts.kpiComparison.options"
                  :series="charts.kpiComparison.series"
                />

                <div class="legend-official d-flex justify-center ga-10 mt-6">
                  <div class="d-flex align-center ga-3">
                    <div
                      class="indicator-dot bg-indigo"
                      style="width: 12px; height: 12px"
                    ></div>
                    <span
                      class="text-subtitle-2 font-weight-black text-slate-600"
                      >المحقق فعلياً</span
                    >
                  </div>
                  <div class="d-flex align-center ga-3">
                    <div
                      class="indicator-dot bg-slate-200"
                      style="width: 12px; height: 12px"
                    ></div>
                    <span
                      class="text-subtitle-2 font-weight-black text-slate-600"
                      >المستهدف الرسمي</span
                    >
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>
        <v-row class="mb-12 g-10">
            <v-col cols="12" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line emerald"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      توزيع الحالات الوظيفية
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      تحليل دقيق لوضع الموظفين الحالي
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-4 pt-4">
                <apexchart
                  v-if="isLoaded"
                  type="donut"
                  height="300"
                  :options="charts.statusDonut.options"
                  :series="charts.statusDonut.series"
                />
                <div class="leg-item-list w-100 px-6 pb-6 mt-4">
                  <div
                    v-for="(label, idx) in dashboardData?.charts
                      ?.employees_by_status?.labels || []"
                    :key="idx"
                    class="kpi-micro-box mb-2"
                  >
                    <span class="label">{{ label }}</span>
                    <span class="val">{{
                      formatNumber(
                        dashboardData?.charts?.employees_by_status?.values?.[
                          idx
                        ] || 0
                      )
                    }}</span>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
            <v-col cols="12" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-2'">
              <div
                class="
                  panel-header
                  d-flex
                  justify-space-between
                  align-center
                  pa-6 pa-lg-10
                  pb-0
                "
              >
                <div class="d-flex align-center ga-4">
                  <div class="accent-line rose"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      مركز التنبيهات الذكي
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-black">
                      إصدارات النظام والمراقبة اللحظية
                    </p>
                  </div>
                </div>
                <div class="live-indicator">
                  <div class="pulse-dot"></div>
                  <span class="text-caption font-weight-black text-rose"
                    >نشط</span
                  >
                </div>
              </div>
              <div class="pa-6">
                <div class="alert-stack">
                  <div
                    v-for="(alert, i) in dashboardData.alerts"
                    :key="i"
                    class="alert-pro-card mb-4"
                    :class="alert.type || alert.status"
                  >
                    <div class="d-flex align-center ga-4">
                      <div class="alert-icon-wrap shadow-sm">
                        <v-icon size="20">{{
                          alert.type === "danger"
                            ? "mdi-alert-octagon"
                            : alert.type === "warning"
                            ? "mdi-shield-alert"
                            : alert.status === "success"
                            ? "mdi-check-circle-outline"
                            : "mdi-information-outline"
                        }}</v-icon>
                      </div>
                      <div class="flex-grow-1">
                        <div class="alert-title">
                          {{ alert.title || alert.unit }}
                        </div>
                        <div class="alert-msg">
                          {{ alert.message || "بيان متابعة إحصائي محدث" }}
                        </div>
                      </div>
                      <div class="alert-count">
                        {{ alert?.value || "0"
                        }}{{ alert?.status === "success" ? "%" : "" }}
                      </div>
                    </div>
                  </div>
                  <div
                    v-if="dashboardData['موظفين']"
                    class="alert-pro-card success mb-4"
                  >
                    <div class="d-flex align-center ga-4">
                      <div class="alert-icon-wrap shadow-sm">
                        <v-icon size="20">mdi-account-plus</v-icon>
                      </div>
                      <div class="flex-grow-1">
                        <div class="alert-title">موظفين جدد</div>
                        <div class="alert-msg">
                          تمت إضافتهم مؤخراً لنظام الموارد البشرية
                        </div>
                      </div>
                      <div class="alert-count">
                        {{ dashboardData?.["موظفين"]?.count || 0 }}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        <!-- Recent Activity Feed -->
        <v-col cols="12" md="4">
          <div class="intelligence-glass h-100" v-animate="'fade-up-delay-2'">
            <div class="panel-header-pro pa-10 pb-0">
              <div class="d-flex align-center ga-4">
                <div class="title-accent violet"></div>
                <div>
                  <h4 class="text-h6 font-weight-black text-slate-800">
                    نبض العمليات التنظيمية
                  </h4>
                  <p class="text-caption text-slate-400 font-weight-black">
                    آخر التحديثات الهيكلية والتنظيمية
                  </p>
                </div>
              </div>
            </div>
            <div class="pa-10">
              <div class="modern-activity-hub">
                <div
                  v-for="(act, i) in dashboardData.recent_activities"
                  :key="i"
                  class="activity-node"
                >
                  <div class="node-track">
                    <div class="node-dot" :class="act.type"></div>
                    <!-- <div class="node-line" v-if="i < recent_activities.length - 1"></div> -->
                  </div>
                  <div class="node-content">
                    <div class="node-card">
                      <div
                        class="d-flex align-center justify-space-between mb-1"
                      >
                        <span class="node-category" :class="act.type">{{
                          act.type
                        }}</span>
                        <span class="node-time">{{ act.timestamp }}</span>
                      </div>
                      <h5 class="node-title">{{ act.title }}</h5>
                    </div>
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
import { ref, computed, onMounted } from "vue";
import apexchart from "vue3-apexcharts";
import { state } from "@/store/state";
import { useDisplay } from "vuetify";
import shared from "external-components";

const { mobile } = useDisplay();
const chartHeights = computed(() => ({
  main: mobile.value ? 280 : 380,
  donut: mobile.value ? 280 : 340,
  pie: mobile.value ? 260 : 300,
}));

const isLoaded = ref(false);
const loading = ref(false);
const dashboardData = ref(null);
const filters = ref({
  period: "monthly",
  start_date: "",
  end_date: "",
});

const periodOptions = [
  { title: "يومي", value: "daily" },
  { title: "أسبوعي", value: "weekly" },
  { title: "شهري", value: "monthly" },
];

const fetchDashboardData = async () => {
  loading.value = true;
  try {
    const response = await shared.api.get(
      "/system-management/dashboard/employees/",
      {
        params: filters.value,
      }
    );
    dashboardData.value = response.data.data;
    isLoaded.value = true;
  } catch (error) {
    console.error("Dashboard API Error:", error);
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  fetchDashboardData();
});

const isDark = computed(
  () => state.theme?.name_en === "darkTheme" || state.theme?.name_en === "dark"
);

const masterStats = computed(() => {
  const stats = dashboardData.value?.statistics?.employees || {};
  const totalEmployees = stats?.total || 0;
  const availableEmployees = stats?.by_status?.["متاح"] || 0;

  const depts = dashboardData.value?.statistics?.departments || {};
  const salaries = dashboardData.value?.statistics?.salaries || {};
  const leaves = dashboardData.value?.statistics?.leaves || {};

  return [
    {
      label: "إجمالي الموظفين",
      value: totalEmployees,
      unit: "موظف",
      icon: "mdi-account-tie",
      theme: "indigo-theme",
      trend: 0,
      progress: totalEmployees
        ? Math.round((availableEmployees / totalEmployees) * 100)
        : 0,
      color: "#6366f1",
      desc: `المتاح حالياً: ${availableEmployees}`,
    },
    {
      label: "الأقسام المكتملة",
      value: depts?.with_employees || 0,
      unit: "قسم",
      icon: "mdi-office-building-marker",
      theme: "emerald-theme",
      trend: 0,
      progress: depts?.total
        ? Math.round(((depts?.with_employees || 0) / depts.total) * 100)
        : 0,
      color: "#10b981",
      desc: `من أصل ${depts?.total || 0} قسم`,
    },
    {
      label: "إجمالي الرواتب",
      value: ((salaries?.total_monthly || 0) / 1000000).toFixed(1),
      unit: "مليون",
      icon: "mdi-cash-multiple",
      theme: "amber-theme",
      trend: 0,
      progress: 100, // الرواتب عادة تعرض كنسبة اكتمال الصرف إذا توفر الميزانية، حالياً 100%
      color: "#f59e0b",
      desc: `المتوسط: ${((salaries?.avg_salary || 0) / 1000).toFixed(1)}k`,
    },
    {
      label: "طلبات الإجازات",
      value: leaves?.total_in_period || 0,
      unit: "طلب",
      icon: "mdi-calendar-alert",
      theme: "rose-theme",
      trend: 0,
      progress: leaves?.total_in_period
        ? Math.round(((leaves?.approved || 0) / leaves.total_in_period) * 100)
        : 0,
      color: "#f43f5e",
      desc: `الموافق عليه: ${leaves?.approved || 0}`,
    },
  ];
});

const cleanDeptValues = computed(() => {
  const labels =
    dashboardData.value?.charts?.employees_by_department?.labels || [];
  const values =
    dashboardData.value?.charts?.employees_by_department?.values || [];
  if (!labels.length) return [];
  return values.map((v) =>
    typeof v === "object" ? v?.in_period || 0 : v || 0
  );
});

const formattedKPIs = computed(() => {
  const kpis = dashboardData.value?.kpis || [];
  return kpis
    .filter((k) => k?.name !== undefined || k?.value !== undefined)
    .map((k) => ({
      ...k,
      name: k?.name || "دقة بيانات الموظفين",
      value: k?.value || 0,
      target: k?.target || 0,
    }));
});

const charts = computed(() => {
  const dark = isDark.value;
  const textColor = dark ? "#94a3b8" : "#64748b";
  const gridColor = dark ? "#334155" : "#f1f5f9";

  const kpis = dashboardData.value?.kpis || [];
  const trendData = kpis.find((k) => k?.leaves_trend)?.leaves_trend;

  const deptCharts = dashboardData.value?.charts?.employees_by_department || {};
  const statusCharts = dashboardData.value?.charts?.employees_by_status || {};
  const genderCharts = dashboardData.value?.charts?.gender_distribution || {};
  const trainingCharts = dashboardData.value?.charts?.training || {};
  const stats = dashboardData.value?.statistics?.employees?.by_status || {};

  return {
    deptBar: {
      series: [{ name: "موظفون", data: cleanDeptValues.value }],
      options: {
        chart: { toolbar: { show: false } },
        plotOptions: {
          bar: { borderRadius: 12, columnWidth: "35%", distributed: true },
        },
        colors: ["#6366f1", "#10b981"],
        xaxis: {
          categories: deptCharts?.labels || [],
          labels: { style: { colors: textColor, fontWeight: 700 } },
        },
        yaxis: { labels: { style: { colors: textColor } } },
        grid: { borderColor: gridColor },
        legend: { show: false },
        theme: { mode: dark ? "dark" : "light" },
      },
    },
    statusDonut: {
      series: statusCharts?.values || [],
      options: {
        labels: statusCharts?.labels || [],
        colors: ["#6366f1", "#f59e0b", "#f43f5e"],
        plotOptions: {
          pie: {
            donut: {
              size: "75%",
              labels: {
                show: true,
                total: {
                  show: true,
                  label: "الإجمالي",
                  formatter: () => stats?.total || 0,
                },
              },
            },
          },
        },
        stroke: { width: 0 },
        legend: { show: false },
        theme: { mode: dark ? "dark" : "light" },
      },
    },
    genderPie: {
      series: genderCharts?.values || [],
      options: {
        labels: genderCharts?.labels || [],
        colors: ["#3b82f6", "#ec4899"],
        stroke: { width: 2, colors: [dark ? "#1e293b" : "#fff"] },
        legend: {
          position: "bottom",
          labels: { colors: textColor, fontWeight: 700 },
        },
        theme: { mode: dark ? "dark" : "light" },
      },
    },
    leavesTrend: {
      series: [
        {
          name: "طلبات الإجازات",
          data: trendData ? trendData?.values || [] : [],
        },
      ],
      options: {
        chart: { toolbar: { show: false } },
        stroke: { curve: "smooth", width: 4 },
        colors: ["#6366f1"],
        fill: {
          type: "gradient",
          gradient: { opacityFrom: 0.4, opacityTo: 0 },
        },
        xaxis: {
          categories: trendData ? trendData?.labels || [] : [],
          labels: { style: { colors: textColor, fontWeight: 700 } },
        },
        yaxis: { labels: { style: { colors: textColor } } },
        grid: { borderColor: gridColor },
        theme: { mode: dark ? "dark" : "light" },
      },
    },
    trainingDonut: {
      series: [
        trainingCharts?.employees_trained || 0,
        (stats?.total || 0) - (trainingCharts?.employees_trained || 0),
      ],
      options: {
        labels: ["متدربين", "غير متدربين"],
        colors: ["#10b981", "#f1f5f9"],
        plotOptions: {
          pie: {
            donut: {
              size: "80%",
              labels: {
                show: true,
                name: {
                  show: !mobile.value,
                  fontSize: "12px",
                  fontWeight: 900,
                },
                value: {
                  show: true,
                  fontSize: mobile.value ? "18px" : "24px",
                  fontWeight: 900,
                },
                total: {
                  show: true,
                  label: "نسبة النجاح",
                  formatter: () =>
                    stats?.total
                      ? (
                          ((trainingCharts?.employees_trained || 0) /
                            stats.total) *
                          100
                        ).toFixed(1) + "%"
                      : "0%",
                },
              },
            },
          },
        },
        stroke: { width: 0 },
        legend: { show: false },
        theme: { mode: dark ? "dark" : "light" },
      },
    },
    kpiComparison: {
      series: [
        {
          name: "المحقق فعلياً",
          data: formattedKPIs.value.map((k) => k?.value || 0),
        },
        {
          name: "المستهدف الرسمي",
          data: formattedKPIs.value.map((k) => k?.target || 0),
        },
      ],
      options: {
        chart: { toolbar: { show: false }, stacked: false },
        plotOptions: {
          bar: { horizontal: false, columnWidth: "45%", borderRadius: 8 },
        },
        dataLabels: { enabled: false },
        colors: ["#6366f1", "#e2e8f0"],
        xaxis: {
          categories: formattedKPIs.value.map(
            (k) => (k?.name || "").substring(0, 15) + "..."
          ),
          labels: { style: { colors: textColor, fontWeight: 900 } },
        },
        yaxis: { labels: { style: { colors: textColor } } },
        grid: { borderColor: gridColor },
        legend: { show: false },
        theme: { mode: dark ? "dark" : "light" },
      },
    },
  };
});

const formatNumber = (v) => new Intl.NumberFormat().format(v);
</script>

<style scoped>
/* @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&family=Noto+Kufi+Arabic:wght@400;700;900&display=swap'); */

.academic-elite-dashboard {
  min-height: 100vh;
  background: #f8fafc;
  font-family: "Plus Jakarta Sans", "Noto Kufi Arabic", sans-serif;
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
  background-image: linear-gradient(
      rgba(99, 102, 241, 0.03) 1px,
      transparent 1px
    ),
    linear-gradient(90deg, rgba(99, 102, 241, 0.03) 1px, transparent 1px);
  background-size: 40px 40px;
}

.noise-layer {
  position: absolute;
  inset: 0;
  background: url("https://grainy-gradients.vercel.app/noise.svg");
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

/* Header & Glass Card */
.executive-header {
  position: relative;
  z-index: 10;
}

.official-glass-card {
  background: rgba(255, 255, 255, 0.9);
  /* backdrop-filter: blur(15px); */
  border-radius: 20px;
  border: 1px solid rgba(226, 232, 240, 0.8);
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05),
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
  padding: 8px;
}

.dock-select-official {
  width: 130px;
}

.dock-select-official :deep(.v-field) {
  border-radius: 12px !important;
  background: white !important;
  border: 1px solid #e2e8f0 !important;
}

.dock-date-input :deep(.v-field) {
  border-radius: 12px !important;
  background: white !important;
  border: 1px solid #e2e8f0 !important;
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
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02),
    0 4px 12px -4px rgba(0, 0, 10, 0.06);
  transition: all 0.3s ease;
}

.architecture-card:hover {
  transform: translateY(-4px);
  border-color: rgba(203, 213, 225, 0.6);
  box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.06),
    0 12px 24px -8px rgba(0, 0, 0, 0.1);
}

.card-background {
  position: absolute;
  inset: 0;
  z-index: 1;
  opacity: 0.4;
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

.card-mid .value {
  font-size: 2.8rem;
  font-weight: 900;
  color: #0f172a;
  line-height: 1;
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

/* Themes Colors */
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
  background: radial-gradient(
    circle at center,
    var(--card-accent) 0%,
    transparent 70%
  );
}

/* Intelligence Panels */
.intelligence-glass {
  background: white;
  border-radius: 28px;
  border: 1.5px solid #f1f5f9;
  overflow: hidden;
  box-shadow: 0 4px 20px -10px rgba(0, 0, 0, 0.05);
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

.accent-line.rose {
  background: #f43f5e;
}

/* Components */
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

.metric-glass-card {
  background: #f8fafc;
  border-radius: 24px;
  border: 1px solid transparent;
  transition: 0.3s;
}

.metric-glass-card:hover {
  background: #fff;
  border-color: #e2e8f0;
  transform: translateY(-5px);
  box-shadow: 0 10px 20px -5px rgba(0, 0, 0, 0.05);
}

.border-amber {
  border-color: #f59e0b50 !important;
  background: #fffbeb !important;
}

.pro-linear-wrap {
  height: 6px;
  background: #f1f5f9;
  border-radius: 99px;
  overflow: hidden;
}

.pro-linear-fill {
  height: 100%;
  border-radius: 99px;
  transition: width 1s ease;
}

.indicator-dot {
  border-radius: 50%;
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

/* Alerts */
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

.alert-pro-card.info {
  background: #eff6ff;
  border-color: #dbeafe;
}

.alert-pro-card.success {
  background: #f0fdf4;
  border-color: #dcfce7;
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

.info .alert-icon-wrap {
  color: #3b82f6;
}

.success .alert-icon-wrap {
  color: #10b981;
}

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

/* Dark Mode Overrides */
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

.theme-dark .header-title,
.theme-dark .value,
.theme-dark .alert-title,
.theme-dark .alert-count {
  color: #f8fafc !important;
}

.theme-dark .official-command-dock,
.theme-dark .kpi-micro-box,
.theme-dark .metric-glass-card {
  background: #334155;
  border-color: #475569;
}

.theme-dark .icon-portal,
.theme-dark .alert-icon-wrap {
  background: #0f172a;
}
.panel-header-pro {
  position: relative;
  z-index: 5;
}
.panel-header-pro {
  padding: 20px 16px 0 !important;
}
.title-accent {
  width: 5px;
  height: 44px;
  border-radius: 99px;
}

.title-accent.indigo {
  background: linear-gradient(to bottom, #6366f1, #818cf8);
}

.title-accent.emerald {
  background: linear-gradient(to bottom, #10b981, #34d399);
}

.title-accent.amber {
  background: linear-gradient(to bottom, #f59e0b, #fbbf24);
}

.title-accent.rose {
  background: linear-gradient(to bottom, #f43f5e, #fb7185);
}

.title-accent.sky {
  background: linear-gradient(to bottom, #0ea5e9, #38bdf8);
}

.title-accent.violet {
  background: linear-gradient(to bottom, #8b5cf6, #a78bfa);
}
.modern-activity-hub {
    display: flex;
    flex-direction: column;
    gap: 0;
}
.activity-node {
    display: flex;
    gap: 20px;
}
.node-track {
    display: flex;
    flex-direction: column;
    align-items: center;
    width: 12px;
}
.node-dot {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: #e2e8f0;
    border: 2px solid white;
    z-index: 2;
    margin-top: 10px;
}

.node-dot.generalization {
    background: #f59e0b;
    box-shadow: 0 0 8px rgba(245, 158, 11, 0.4);
}

.node-dot.regulation {
    background: #6366f1;
    box-shadow: 0 0 8px rgba(99, 102, 241, 0.4);
}

.node-dot.structural {
    background: #10b981;
    box-shadow: 0 0 8px rgba(16, 185, 129, 0.4);
}
.node-line {
    width: 2px;
    flex: 1;
    background: #f1f5f9;
}

.theme-dark .node-line {
    background: rgba(255, 255, 255, 0.05);
}
.node-content {
    flex: 1;
    padding-bottom: 24px;
}
.theme-dark .official-glass-card,
.theme-dark .architecture-card,
.theme-dark .intelligence-glass,
.theme-dark .kpi-micro-box,
.theme-dark .node-card,
.theme-dark .efficiency-ledger,
.theme-dark .asset-card-pro,
.theme-dark .pulse-monitor-box,
.theme-dark .asset-analytics-preview {
    background: #1e293b !important;
    border-color: rgba(255, 255, 255, 0.05) !important;
    box-shadow: 0 10px 30px -15px rgba(0, 0, 0, 0.5) !important;
}
.node-card {
    background: #f8fafc;
    border-radius: 16px;
    padding: 16px;
    border: 1px solid #f1f5f9;
}

.theme-dark .node-card {
    background: rgba(255, 255, 255, 0.02);
}
.node-category {
    font-size: 9px;
    font-weight: 900;
    text-transform: uppercase;
    padding: 2px 8px;
    border-radius: 6px;
}

.node-category.generalization {
    background: #fffbeb;
    color: #f59e0b;
}

.node-category.regulation {
    background: #eef2ff;
    color: #6366f1;
}

.node-category.structural {
    background: #ecfdf5;
    color: #10b981;
}
.node-time {
    font-size: 10px;
    font-weight: 700;
    color: #94a3b8;
}
.theme-dark .text-slate-400,
.theme-dark .text-slate-500,
.theme-dark .subject,
.theme-dark .desc,
.theme-dark .a-val,
.theme-dark .node-time,
.theme-dark .item-name,
.theme-dark .label {
    color: #94a3b8 !important;
}
.node-title {
    font-size: 0.9rem;
    font-weight: 800;
    color: #334155;
}

.theme-dark .node-title {
    color: #f1f5f9;
}
.theme-dark .header-title,
.theme-dark .text-slate-900,
.theme-dark .text-slate-800,
.theme-dark .value,
.theme-dark .a-title,
.theme-dark .node-title,
.theme-dark .item-val {
    color: #f8fafc !important;
}
</style>
