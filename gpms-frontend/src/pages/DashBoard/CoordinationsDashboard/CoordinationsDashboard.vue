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

    <div class="scroll-container">
      <div class="dashboard-core">
        <!-- Strategic Executive Header (Coordinations Edition) -->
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
              <div class="branding-official d-flex align-center ga-5">
                <div class="brand-monogram">
                  <div class="monogram-frame">
                    <v-icon color="indigo-darken-3" size="30"
                      >mdi-clipboard-account-outline</v-icon
                    >
                  </div>
                  <div class="frame-edge"></div>
                </div>
                <div class="title-block">
                  <h1 class="header-title tracking-tight mb-0">
                    لوحة التنسيق والقبول
                  </h1>
                </div>
              </div>

              <!-- Right: Professional Tools & Command Dock -->
              <div class="tools-official">
                <div
                  class="official-command-dock d-flex align-center ga-2 pa-2"
                >
                  <!-- Filter Select -->
                  <div class="filter-item pl-2">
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
                          >mdi-filter-variant</v-icon
                        >
                      </template>
                    </v-select>
                  </div>

                  <div class="dock-separator"></div>

                  <!-- Date Range -->
                  <div class="date-dock-group d-flex align-center ga-2 px-2">
                    <div class="date-input-wrap">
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
                    <div class="date-input-wrap">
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

                  <!-- Action Button -->
                  <v-btn
                    class="dock-action-btn"
                    variant="flat"
                    color="primary"
                    @click="fetchDashboardData"
                    :loading="loading"
                  >
                    <v-icon size="18" class="ml-2">mdi-refresh</v-icon>
                    <span class="font-weight-black">تحديث البيانات</span>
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
          <!-- Main Registration Trend -->
          <v-col cols="12" lg="8">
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
                      بيانات التنسيق الزمني
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      تتبع كثافة التسجيل خلال الفترة الحالية
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6 pb-12">
                <apexchart
                  v-if="isLoaded"
                  type="area"
                  height="400"
                  :options="chartOptions.registrationTrend"
                  :series="series.registrationTrend"
                />
              </div>
            </div>
          </v-col>

          <!-- KPI Achievement Nexus -->
          <v-col cols="12" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line amber"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      تحليلات الأداء
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      مؤشرات النجاح في القبول
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6 pb-10 d-flex flex-column align-center">
                <apexchart
                  v-if="isLoaded"
                  type="radialBar"
                  height="420"
                  :options="chartOptions.kpiRadial"
                  :series="series.kpiRadial"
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
                  <div class="accent-line indigo"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      حالات القبول
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-black">
                      توزيع الطلاب حسب حالة الطلب
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6 pb-10">
                <apexchart
                  v-if="isLoaded"
                  type="donut"
                  height="380"
                  :options="chartOptions.studentsByStatus"
                  :series="series.studentsByStatus"
                />
              </div>
            </div>
          </v-col>

          <v-col cols="12" md="6" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-1'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line rose"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      توزيع المقاعد
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-black">
                      تحليل توزيع المقاعد حسب التخصصات
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6 pb-10">
                <apexchart
                  v-if="isLoaded"
                  type="pie"
                  height="380"
                  :options="chartOptions.seatsDistribution"
                  :series="series.seatsDistribution"
                />
              </div>
            </div>
          </v-col>

          <v-col cols="12" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-2'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line blue"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      الطلبات حسب الكلية
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-black">
                      أكثر الكليات إقبالاً من المتقدمين
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-8">
                <apexchart
                  v-if="isLoaded"
                  type="bar"
                  height="380"
                  :options="chartOptions.byCollege"
                  :series="series.byCollege"
                />
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- 5. DEEP ANALYTICS & LOGS -->
        <v-row class="mb-12 g-10">
          <v-col cols="12" lg="8">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div class="panel-header pa-6 pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line emerald"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      الأكثر طلباً
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-black">
                      الكليات ذات الكثافة الأعلى في التنسيق
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-10">
                <apexchart
                  v-if="isLoaded"
                  type="bar"
                  height="360"
                  :options="chartOptions.topDemand"
                  :series="series.topDemand"
                />
              </div>
            </div>
          </v-col>

          <v-col cols="12" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-1'">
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
                      النشاط اللحظي
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-black">
                      تفاعلات النظام والطلاب
                    </p>
                  </div>
                </div>
                <div class="live-indicator">
                  <div class="pulse-dot"></div>
                  <span class="text-caption font-weight-black text-rose"
                    >مباشر</span
                  >
                </div>
              </div>
              <div class="pa-6">
                <!-- Alerts -->
                <div class="alert-stack mb-6">
                  <div
                    v-for="(alert, i) in alerts"
                    :key="i"
                    class="alert-pro-card"
                    :class="alert.type"
                  >
                    <div class="d-flex align-center ga-4">
                      <div class="alert-icon-wrap shadow-sm">
                        <v-icon size="20">{{
                          alert.type === "warning"
                            ? "mdi-alert-octagon"
                            : "mdi-information"
                        }}</v-icon>
                      </div>
                      <div class="flex-grow-1">
                        <div class="alert-title">{{ alert.title }}</div>
                        <div class="alert-msg">{{ alert.message }}</div>
                      </div>
                      <div class="alert-count" v-if="alert.count">
                        {{ alert.count }}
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
import { ref, onMounted, computed } from "vue";
import VueApexCharts from "vue3-apexcharts";
import { state } from "@/store/state";
import shared from "external-components";

const apexchart = VueApexCharts;

// Configuration & State
const isLoaded = ref(false);
const loading = ref(false);
const isDark = computed(
  () => state.theme?.name_en === "darkTheme" || state.theme?.name_en === "dark"
);

const filters = ref({
  period: "monthly",
  start_date: "",
  end_date: "",
});

const periodOptions = [
  { title: "يومي", value: "daily" },
  { title: "أسبوعي", value: "weekly" },
  { title: "شهري", value: "monthly" },
  { title: "فصلي", value: "semester" },
];

// Data variables from API
const statistics = ref(null);
const by_college = ref([]);
const top_demand = ref([]);
const charts = ref(null);
const kpis = ref([]);
const alerts = ref([]);

const chartColors = ["#6366f1", "#10b981", "#f59e0b", "#f43f5e", "#3b82f6"];

// Computed Formatting
const masterStats = computed(() => {
  return [
    {
      label: "إجمالي الطلبات",
      value: statistics.value?.applications?.total || 0,
      unit: "طلب",
      icon: "mdi-account-plus",
      theme: "indigo-theme",
      trend: 0,
      progress:
        Math.round(
          (statistics.value?.applications?.in_period /
            statistics.value?.applications?.total) *
            100
        ) || 0,
      color: "#6366f1",
      desc:
        "نسبة القبول: " +
        (Math.round(
          (statistics.value?.applications?.in_period /
            statistics.value?.applications?.total) *
            100
        ) || 0) +
        "%",
    },
    {
      label: "طلبات قيد المراجعة",
      value: statistics.value?.applications?.pending || 0,
      unit: "طلب",
      icon: "mdi-clock-outline",
      theme: "amber-theme",
      trend: 0,
      progress:
        Math.round(
          (statistics.value?.applications?.pending /
            statistics.value?.applications?.total) *
            100
        ) || 0,
      color: "#f59e0b",
      desc: "طلبات تنتظر المراجعة النهائية",
    },
    {
      label: "المجموعات",
      value: statistics.value?.groups?.total || 0,
      unit: "مقعد",
      icon: "mdi-chair-school",
      theme: "emerald-theme",
      trend: 0,
      progress: statistics.value?.groups?.total || 0,
      color: "#10b981",
      desc: "نسبة التسكين الحالية في الكليات",
    },
    {
      label: "التفضيلات",
      value: statistics.value?.preferences?.total || 0,
      unit: "%",
      icon: "mdi-chart-pie",
      theme: "rose-theme",
      trend: 0,
      progress: statistics.value?.preferences?.students_with_preferences || 0,
      color: "#f43f5e",
      desc: "إجمالي التفضيلات" + " " +  (statistics.value?.preferences?.total || 0),
    },
  ];
});

const series = computed(() => ({
  registrationTrend: [
    { name: "الطلبات", data: charts.value?.applications_trend?.values || [] },
  ],
  kpiRadial: kpis.value?.map((k) => k.value) || [],
  studentsByStatus: charts.value?.applications_by_status?.values || [],
  seatsDistribution: charts.value?.seats_distribution?.values || [],
  byCollege: [
    { name: "طلبات", data: by_college.value?.map((c) => c.applications) || [] },
  ],
  topDemand: [
    { name: "طلبات", data: top_demand.value?.map((c) => c.applications) || [] },
  ],
}));

const chartOptions = computed(() => {
  const base = {
    chart: {
      fontFamily: "Plus Jakarta Sans, Noto Kufi Arabic, sans-serif",
      toolbar: { show: false },
    },
    grid: { show: true, borderColor: "#f1f5f9", strokeDashArray: 4 },
  };
  return {
    registrationTrend: {
      ...base,
      colors: ["#6366f1"],
      stroke: { curve: "smooth", width: 4 },
      fill: {
        type: "gradient",
        gradient: { opacityFrom: 0.4, opacityTo: 0.05 },
      },
      xaxis: { categories: charts.value?.applications_trend?.labels || [] },
      responsive: [
        {
          breakpoint: 600,
          options: {
            chart: { height: 300 },
            xaxis: { labels: { rotate: -45, style: { fontSize: "10px" } } },
          },
        },
      ],
    },
    kpiRadial: {
      ...base,
      labels: kpis.value?.map((k) => k.name) || [],
      colors: chartColors,
      legend: {
        show: true,
        position: "bottom",
        fontSize: "13px",
        fontWeight: 600,
        markers: { radius: 12 },
      },
      plotOptions: {
        radialBar: {
          hollow: { size: "50%" },
          track: { margin: 5 },
          dataLabels: {
            name: { show: true, fontSize: "12px", fontWeight: 900 },
            value: { show: true, fontSize: "18px", fontWeight: 900 },
            total: {
              show: true,
              label: "الأداء العام",
              formatter: () => {
                const kpiList = kpis.value || [];
                const total = kpiList.reduce(
                  (acc, k) => acc + (k?.value || 0),
                  0
                );
                const avg = kpiList.length ? total / kpiList.length : 0;
                return Math.round(avg) + "%";
              },
              fontSize: "12px",
              fontWeight: 900,
            },
          },
        },
      },
      responsive: [
        {
          breakpoint: 600,
          options: {
            chart: { height: 350 },
            legend: { fontSize: "11px" },
            plotOptions: {
              radialBar: {
                dataLabels: {
                  value: { fontSize: "15px" },
                  total: { fontSize: "10px" },
                },
              },
            },
          },
        },
      ],
    },
    studentsByStatus: {
      ...base,
      labels: charts.value?.applications_by_status?.labels || [],
      colors: chartColors,
      stroke: { width: 0 },
      legend: {
        show: true,
        position: "bottom",
        fontSize: "11px",
        fontWeight: 600,
      },
      dataLabels: {
        enabled: true,
        dropShadow: { enabled: false },
        style: { fontSize: "10px", fontWeight: 800 },
      },
      plotOptions: {
        pie: {
          donut: { size: "60%" },
        },
      },
      responsive: [
        {
          breakpoint: 480,
          options: {
            chart: { height: 320 },
            legend: {
              show: true,
              position: "bottom",
              fontSize: "10px",
              itemMargin: { horizontal: 5, vertical: 2 },
            },
            dataLabels: { enabled: false },
          },
        },
      ],
    },
    seatsDistribution: {
      ...base,
      labels: charts.value?.seats_distribution?.labels || [],
      colors: chartColors,
      stroke: { width: 0 },
      legend: {
        show: true,
        position: "bottom",
        fontSize: "13px",
        fontWeight: 700,
      },
      dataLabels: {
        enabled: true,
        style: { fontSize: "12px", fontWeight: 900 },
      },
      responsive: [
        {
          breakpoint: 480,
          options: {
            chart: { height: 300 },
            legend: { fontSize: "11px" },
            dataLabels: { style: { fontSize: "10px" } },
          },
        },
      ],
    },
    byCollege: {
      ...base,
      colors: ["#6366f1"],
      plotOptions: {
        bar: {
          borderRadius: 4,
          horizontal: true,
          barHeight: "55%",
          dataLabels: { position: "top" },
        },
      },
      dataLabels: {
        enabled: true,
        offsetX: 25,
        style: { fontSize: "10px", colors: ["#64748b"], fontWeight: 700 },
      },
      xaxis: { categories: by_college.value?.map((c) => c.name) || [] },
      responsive: [
        {
          breakpoint: 600,
          options: {
            chart: { height: 300 },
            dataLabels: { enabled: false },
            xaxis: { labels: { style: { fontSize: "9px" } } },
          },
        },
      ],
    },
    topDemand: {
      ...base,
      colors: ["#10b981"],
      plotOptions: {
        bar: {
          borderRadius: 6,
          columnWidth: "60%",
          dataLabels: { position: "top" },
        },
      },
      dataLabels: {
        enabled: true,
        offsetY: -20,
        style: { fontSize: "10px", colors: ["#64748b"], fontWeight: 700 },
      },
      xaxis: { categories: top_demand.value?.map((c) => c.name) || [] },
      responsive: [
        {
          breakpoint: 600,
          options: {
            chart: { height: 280 },
            dataLabels: { enabled: false },
            plotOptions: { bar: { columnWidth: "80%" } },
          },
        },
      ],
    },
  };
});

// Methods
const formatNumber = (v) => new Intl.NumberFormat().format(v);
const formatTime = (ts) => ts.split("T")[1].substring(0, 5);

const getActivityIcon = (t) => {
  if (t.includes("تسجيل") || t.includes("طلب")) return "mdi-account-plus";
  if (t.includes("مالي") || t.includes("دفع")) return "mdi-cash-check";
  return "mdi-lightning-bolt";
};

const fetchDashboardData = async () => {
  loading.value = true;
  try {
    const response = await shared.api.get(
      "/system-management/dashboard/coordinations/",
      {
        params: filters.value,
      }
    );
    const data = response.data.data;
    statistics.value = data.statistics;
    by_college.value = data.by_college;
    top_demand.value = data.top_demand;
    charts.value = data.charts;
    kpis.value = data.kpis;
    alerts.value = data.alerts;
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
</script>

<style scoped>
.academic-elite-dashboard {
  min-height: 100vh;
  background: #f8fafc;
  font-family: "Plus Jakarta Sans", "Noto Kufi Arabic", sans-serif;
  position: relative;
  direction: rtl;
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

.dashboard-core {
  max-width: 1600px;
  margin: 0 auto;
}

/* Strategic Executive Header */
.official-glass-card {
  background: rgba(255, 255, 255, 0.9); /* backdrop-filter: blur(15px); */
  /* -webkit-backdrop-filter: blur(15px); */
  border-radius: 20px;
  border: 1px solid rgba(226, 232, 240, 0.8);
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05),
    0 10px 15px -3px rgba(0, 0, 0, 0.02);
}

.branding-official .brand-monogram {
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

/* Integrated Official Command Dock */
.official-command-dock {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.02);
}

.dock-separator {
  width: 1px;
  height: 24px;
  background: #e2e8f0;
  margin: 0 8px;
}

.dock-select-official {
  width: 160px;
}

.dock-select-official :deep(.v-field) {
  background: transparent !important;
  border-radius: 12px;
  color: #1e293b !important;
  font-weight: 800 !important;
  font-size: 0.9rem !important;
}

.dock-date-input {
  width: 135px;
}

.dock-date-input :deep(.v-field) {
  background: white !important;
  border: 1px solid #e2e8f0;
  border-radius: 10px !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03) !important;
  color: #475569 !important;
  font-size: 0.85rem !important;
  transition: all 0.2s ease;
}

.dock-action-btn {
  height: 44px !important;
  border-radius: 12px !important;
  font-size: 0.85rem !important;
  text-transform: none !important;
  letter-spacing: 0 !important;
  transition: all 0.3s ease !important;
}

/* Architecture Cards */
.architecture-card {
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.95);
  /* backdrop-filter: blur(8px); */
  /* -webkit-backdrop-filter: blur(8px); */
  border: 1px solid rgba(255, 255, 255, 0.9);
  position: relative;
  overflow: hidden;
  height: 100%;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02), 0 4px 12px -4px rgba(0, 0, 0, 0.06);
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
  background: radial-gradient(
    circle at center,
    var(--card-accent, #6366f1) 0%,
    transparent 70%
  );
  opacity: 0;
  transition: opacity 0.6s ease;
  filter: blur(40px);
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

.indigo-theme {
  --card-accent: #6366f1;
  color: #6366f1;
}

.emerald-theme {
  --card-accent: #10b981;
  color: #10b981;
}

.blue-theme {
  --card-accent: #3b82f6;
  color: #3b82f6;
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

.blue-theme .icon-portal {
  background: #eff6ff;
  color: #3b82f6;
}

.amber-theme .icon-portal {
  background: #fffbeb;
  color: #f59e0b;
}

.rose-theme .icon-portal {
  background: #fff1f2;
  color: #f43f5e;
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

.card-mid .subject {
  font-size: 0.8rem;
  font-weight: 900;
  color: #94a3b8;
  letter-spacing: 0.05em;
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

/* Intelligence Hub */
.intelligence-glass {
  background: white;
  border-radius: 24px;
  border: 1px solid #f1f5f9;
}

.accent-line {
  width: 4px;
  height: 32px;
  border-radius: 4px;
}

.accent-line.indigo {
  background: #6366f1;
}

.accent-line.amber {
  background: #f59e0b;
}

.accent-line.emerald {
  background: #10b981;
}

.accent-line.rose {
  background: #f43f5e;
}

.accent-line.blue {
  background: #3b82f6;
}

/* Timeline */
.advanced-timeline {
  position: relative;
}

.activity-node {
  position: relative;
  padding-right: 48px;
  padding-bottom: 32px;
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
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
}

.latest-node .node-portal {
  background: #6366f1;
  border-color: #818cf8;
  color: white;
}

.node-content-glass {
  background: rgba(255, 255, 255, 0.6);
  /* backdrop-filter: blur(10px); */
  border: 1px solid #f1f5f9;
  border-radius: 18px;
  padding: 16px;
  transition: 0.3s;
}

.node-content-glass:hover {
  transform: translateX(-5px);
  background: white;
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
}

.portal-pulse {
  position: absolute;
  inset: -4px;
  border-radius: 50%;
  border: 2px solid #6366f1;
  animation: pulse-node 2s infinite;
}

@keyframes pulse-node {
  0% {
    transform: scale(0.8);
    opacity: 0;
  }

  50% {
    opacity: 0.5;
  }

  100% {
    transform: scale(1.4);
    opacity: 0;
  }
}

.alert-pro-card {
  padding: 16px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.alert-pro-card.warning {
  background: #fffbeb;
  color: #92400e;
}

.alert-pro-card.info {
  background: #f0f9ff;
  color: #075985;
}

.alert-icon-wrap {
  width: 40px;
  height: 40px;
  background: white;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Global Animations */
[v-animate] {
  opacity: 0;
}

[data-is-loaded="true"] [v-animate^="fade-up"] {
  animation: sUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

[data-is-loaded="true"] [v-animate="fade-down"] {
  animation: sDown 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

@keyframes sUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes sDown {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Theme Dark Overrides */
.theme-dark {
  background: #0f172a;
}

.theme-dark .official-glass-card,
.theme-dark .architecture-card,
.theme-dark .intelligence-glass {
  background: #1e293b;
  border-color: rgba(255, 255, 255, 0.05);
}

.theme-dark .header-title,
.theme-dark .value,
.theme-dark .act-type-tag {
  color: white;
}

.theme-dark .node-content-glass {
  background: rgba(30, 41, 59, 0.5);
}

.theme-dark .node-portal {
  background: #1e293b;
  border-color: #334155;
}

/* Response Adjustments */
@media (max-width: 1280px) {
  .header-inner {
    flex-direction: column;
    gap: 1.5rem;
  }

  .tools-official {
    width: 100%;
    display: flex;
    justify-content: center;
  }

  .official-command-dock {
    width: auto;
    max-width: 100%;
    overflow-x: auto;
  }
}

@media (max-width: 960px) {
  .border-l-dashed {
    border-left: none;
    border-bottom: 1px dashed #e2e8f0;
    margin-bottom: 24px;
    padding-bottom: 24px;
  }
}

@media (max-width: 600px) {
  .scroll-container {
    padding: 1rem;
  }

  .branding-official {
    flex-direction: column;
    gap: 1rem;
    text-align: center;
  }

  .header-title {
    font-size: 1.35rem;
  }

  .official-command-dock {
    flex-direction: column;
    width: 100%;
    padding: 12px !important;
    height: auto !important;
    gap: 12px !important;
  }

  .dock-separator {
    display: none;
  }

  .filter-item,
  .date-dock-group,
  .dock-action-btn,
  .dock-select-official,
  .dock-date-input {
    width: 100% !important;
    padding: 0 !important;
  }

  .date-input-wrap {
    width: 100%;
  }

  .date-dock-group .v-icon {
    transform: rotate(90deg);
    margin: 4px 0;
  }

  /* Fix Title Overlaps in Sections */
  .panel-header .d-flex.justify-space-between {
    flex-direction: column;
    align-items: flex-start !important;
    gap: 12px;
  }

  .panel-header .d-flex.align-center.ga-4 {
    align-items: flex-start !important;
  }

  .panel-header .text-h6 {
    font-size: 1.1rem !important;
    white-space: normal;
    line-height: 1.4;
  }

  .panel-header .text-caption {
    font-size: 0.75rem !important;
    white-space: normal;
  }

  .accent-line {
    margin-top: 4px;
  }

  /* Maximize Chart Area on Mobile */
  .intelligence-glass .pa-4,
  .intelligence-glass .pa-6,
  .intelligence-glass .pa-8,
  .intelligence-glass .pa-10 {
    padding: 12px !important;
  }

  .intelligence-glass .pb-10,
  .intelligence-glass .pb-12 {
    padding-bottom: 24px !important;
  }
}
</style>
