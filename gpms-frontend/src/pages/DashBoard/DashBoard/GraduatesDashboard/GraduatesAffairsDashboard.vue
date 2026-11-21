<template>
  <div
    class="graduates-elite-dashboard"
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
        <!-- Strategic Executive Header (Synced with AcademicDashboard) -->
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
                      >mdi-school-outline</v-icon
                    >
                  </div>
                  <div class="frame-edge"></div>
                </div>
                <div class="title-block">
                  <h1 class="header-title tracking-tight mb-0">
                    لوحة شؤون الخريجين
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
                          >mdi-sort-variant</v-icon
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
                    <v-icon size="18" class="ml-2">mdi-sync</v-icon>
                    <span class="font-weight-black">تحديث</span>
                  </v-btn>
                </div>
              </div>
            </div>
          </div>
        </header>

        <!-- Architectural Matrix Stats (Matching AcademicDashboard Style) -->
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
                      card.trend > 0 ? "+" + card.trend + "%" : "مؤمن"
                    }}</span>
                  </div>
                </div>

                <div class="card-mid mt-8">
                  <span class="subject text-uppercase">{{ card.label }}</span>
                  <div class="d-flex align-baseline ga-2 mt-2">
                    <h2 class="value tracking-tighter">{{ card.value }}</h2>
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

        <!-- Main Intelligence Hub -->
        <v-row class="mb-12 g-8">
          <!-- Statistics Flow (Yearly Trend) -->
          <v-col cols="12" lg="8">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div
                class="
                  panel-header
                  d-flex
                  justify-space-between
                  align-center
                  pa-10
                  pb-0
                "
              >
                <div class="d-flex align-center ga-4">
                  <div class="accent-line indigo"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      تطور أعداد الخريجين سنوياً
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      تحليل مقارن للخريجين عبر الأعوام الأكاديمية
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6 pb-12">
                <apexchart
                  v-if="isLoaded"
                  type="area"
                  height="400"
                  :options="chartOptions.graduatesByYear"
                  :series="series.graduatesByYear"
                >
                </apexchart>
              </div>
            </div>
          </v-col>

          <!-- KPI Health Monitor -->
          <v-col cols="12" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay'">
              <div class="panel-header pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line amber"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      مؤشرات الأداء (KPIs)
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      قياس كفاءة عمليات التخرج
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-4 d-flex flex-column align-center">
                <apexchart
                  v-if="isLoaded"
                  type="radialBar"
                  height="340"
                  :options="chartOptions.kpiRadial"
                  :series="series.kpiRadial"
                ></apexchart>

                <div class="kpi-mini-grid w-100 px-8 pb-10 mt-4">
                  <div v-for="(kpi, i) in kpis" :key="i" class="kpi-micro-box">
                    <div class="d-flex flex-column">
                      <span class="label text-truncate">{{ kpi.name }}</span>
                      <div class="d-flex align-baseline ga-2">
                        <span class="val">{{ kpi.value }}%</span>
                        <span
                          class="text-caption text-slate-400 font-weight-medium"
                          >(الهدف: {{ kpi.target }}%)</span
                        >
                      </div>
                    </div>
                    <div
                      class="indicator-dot"
                      :style="{ background: chartOptions.kpiRadial.colors[i] }"
                    ></div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- Distribution Row -->
        <v-row class="mb-10 g-10">
          <!-- Graduates by College -->
          <v-col cols="12" md="6">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div class="panel-header-pro pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="title-accent emerald"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800">
                      توزيع الخريجين حسب الكلية
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      إحصائيات الكليات الأكثر تخريجاً
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-8">
                <apexchart
                  v-if="isLoaded"
                  type="bar"
                  height="320"
                  :options="chartOptions.graduatesByCollege"
                  :series="series.graduatesByCollege"
                >
                </apexchart>
              </div>
            </div>
          </v-col>

          <!-- File Status & Certificate Doughnut -->
          <v-col cols="12" md="6">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-1'">
              <div class="panel-header-pro pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="title-accent rose"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800">
                      تحليل الأرشفة والصدور
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      متابعة حالة ملفات الخريجين والشهادات
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-8">
                <v-row align="center">
                  <v-col cols="12" lg="7">
                    <apexchart
                      v-if="isLoaded"
                      type="radialBar"
                      height="350"
                      :options="chartOptions.statusRadial"
                      :series="series.statusRadial"
                    >
                    </apexchart>
                  </v-col>
                  <v-col cols="12" lg="5">
                    <div class="status-metrics-stack ga-4 d-flex flex-column">
                      <div
                        v-for="(item, i) in statusMetrics"
                        :key="i"
                        class="status-metric-card pa-4"
                      >
                        <div
                          class="d-flex align-center justify-space-between mb-1"
                        >
                          <span class="label text-slate-500 font-weight-bold">{{
                            item?.label
                          }}</span>
                          <v-chip
                            :color="item?.color"
                            size="x-small"
                            variant="flat"
                            class="font-weight-black"
                            >{{ item?.percent }}%</v-chip
                          >
                        </div>
                        <div class="d-flex align-baseline ga-2">
                          <span
                            class="
                              value
                              text-h5
                              font-weight-black
                              text-slate-800
                            "
                            >{{ item?.value }}</span
                          >
                          <span class="unit text-caption text-slate-400">{{
                            item?.unit
                          }}</span>
                        </div>
                      </div>
                    </div>
                  </v-col>
                </v-row>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- Detailed Clearance Stats & Alerts -->
        <v-row class="mb-12 g-8">
          <!-- Clearance Progress Track -->
          <v-col cols="12" lg="8">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div class="panel-header pa-lg-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line indigo"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      متابعة إخلاء الطرف التفصيلي
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      نسبة الإنجاز في مختلف مراكز إخلاء الطرف
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-10">
                <v-row>
                  <v-col
                    v-for="(count, key) in statistics?.graduates?.by_year"
                    :key="key"
                    cols="12"
                    sm="6"
                  >
                    <div class="clearance-pro-card pa-6">
                      <div
                        class="d-flex justify-space-between align-center mb-4"
                      >
                        <div class="d-flex align-center ga-3">
                          <div class="clearance-icon" :class="key">
                            <v-icon color="white" size="20">{{
                              getDegreeIcon(key)
                            }}</v-icon>
                          </div>
                          <span
                            class="
                              text-subtitle-1
                              font-weight-black
                              text-slate-700
                            "
                            >{{ getDegreeLabel(key) }}</span
                          >
                        </div>
                        <div class="text-right">
                          <div class="text-h6 font-weight-black text-slate-800">
                            {{
                              Math.round(
                                (count?.count /
                                  (statistics?.graduates?.total || 1)) *
                                  100
                              )
                            }}%
                          </div>
                        </div>
                      </div>
                      <v-progress-linear
                        :model-value="
                          (count?.count / (statistics?.graduates?.total || 1)) *
                          100
                        "
                        height="8"
                        rounded
                        class="clearance-progress"
                        :color="getDegreeColor(key)"
                      ></v-progress-linear>
                      <div
                        class="
                          d-flex
                          justify-space-between
                          mt-3
                          text-caption
                          font-weight-bold
                          text-slate-400
                        "
                      >
                        <span>العدد: {{ count?.count }}</span>
                        <span>النسبة العامة</span>
                      </div>
                    </div>
                  </v-col>
                </v-row>
              </div>
            </div>
          </v-col>

          <!-- Alert Center -->
          <v-col cols="12" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay'">
              <div
                class="
                  panel-header
                  pa-10
                  pb-0
                  d-flex
                  justify-space-between
                  align-center
                "
              >
                <div class="d-flex align-center ga-4">
                  <div class="status-radar">
                    <v-icon color="white" size="20">mdi-bulletin-board</v-icon>
                  </div>
                  <h3 class="text-h6 font-weight-black text-slate-800">
                    مركز التنبيهات
                  </h3>
                </div>
                <v-chip
                  color="rose-lighten-4"
                  class="text-rose-darken-4 font-weight-black"
                  size="small"
                >
                  {{ alerts.length }} تنبيه نشط
                </v-chip>
              </div>
              <div class="pa-6 mt-4">
                <div class="alerts-feed-stack ga-4 d-flex flex-column">
                  <div
                    v-for="(alert, i) in alerts"
                    :key="i"
                    class="premium-feed-item pa-4 d-flex ga-4 align-center"
                    :class="alert.type"
                  >
                    <div class="feed-icon-shell">
                      <v-icon size="20">{{
                        alert.type === "warning"
                          ? "mdi-alert-octagram"
                          : "mdi-shield-check"
                      }}</v-icon>
                    </div>
                    <div class="feed-content flex-grow-1">
                      <div
                        class="d-flex justify-space-between align-center mb-1"
                      >
                        <span
                          class="feed-topic font-weight-black text-slate-800"
                          >{{ alert.title }}</span
                        >
                        <span
                          class="
                            feed-time
                            text-tiny
                            font-weight-bold
                            text-slate-400
                          "
                          >الآن</span
                        >
                      </div>
                      <p
                        class="
                          feed-msg
                          text-caption text-slate-500
                          font-weight-medium
                          mb-0
                        "
                      >
                        {{ alert.message }}
                      </p>
                    </div>
                  </div>

                  <!-- Elite Honors Prestige Card -->
                  <div
                    class="elite-honors-card pa-8 mt-4"
                    v-animate="'fade-up'"
                  >
                    <div class="d-flex align-center justify-space-between">
                      <div class="d-flex align-center ga-5">
                        <div class="prestige-symbol">
                          <v-icon color="white" size="32">mdi-crown</v-icon>
                        </div>
                        <div>
                          <div
                            class="
                              text-subtitle-2 text-white
                              opacity-80
                              font-weight-black
                            "
                          >
                            استحقاق مرتبة الشرف
                          </div>
                          <div class="d-flex align-baseline ga-2">
                            <span
                              class="text-h3 font-weight-black text-white"
                              >{{
                                statistics?.honors?.total_eligible || 0
                              }}</span
                            >
                            <span
                              class="
                                text-subtitle-1
                                font-weight-bold
                                text-indigo-lighten-4
                              "
                              >خريجاً</span
                            >
                          </div>
                        </div>
                      </div>
                      <div class="honors-ornament d-none d-sm-block">
                        <v-icon size="60" color="white" class="opacity-10"
                          >mdi-school</v-icon
                        >
                      </div>
                    </div>
                    <!-- <div class="mt-6">
                      <v-btn
                        block
                        variant="glass"
                        class="honors-action-btn font-weight-black rounded-pill"
                      >
                        <v-icon class="ml-2" size="20"
                          >mdi-account-multiple-check</v-icon
                        >
                        استعراض قائمة الأوائل
                      </v-btn>
                    </div> -->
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
import VueApexCharts from "vue3-apexcharts";
import { state } from "@/store/state";
import shared from "external-components";

const apexchart = VueApexCharts;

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
  { title: "سنوي", value: "yearly" },
];

const statistics = ref(null);
const charts = ref(null);
const kpis = ref([]);
const alerts = ref([]);

const fetchDashboardData = async () => {
  loading.value = true;
  try {
    const response = await shared.api.get(
      "/system-management/dashboard/graduates/",
      {
        params: filters.value,
      }
    );
    const data = response.data.data;
    statistics.value = data.statistics;
    charts.value = data.charts;
    kpis.value = data.kpis;
    alerts.value = data.alerts;
    isLoaded.value = true;
  } catch (error) {
    console.error("Graduates Dashboard API Error:", error);
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  fetchDashboardData();
});

const masterStats = computed(() => {
  return [
    {
      label: "إجمالي الخريجين",
      value: (statistics.value?.graduates?.total || 0).toLocaleString(),
      unit: "خريج",
      icon: "mdi-account-school",
      theme: "indigo-theme",
      trend: 0,
      progress:
        Math.round(
          ((statistics.value?.graduates?.total || 0) /
            (statistics.value?.graduates?.total || 1)) *
            100
        ) || 0,
      color: "#6366f1",
      desc: "منذ تأسيس الجامعة",
    },
    {
      label: "إخلاءات مالية",
      value: statistics.value?.clearances?.financial?.cleared || 0,
      unit: "إخلاءات مالية",
      icon: "mdi-calendar-check",
      theme: "emerald-theme",
      trend: 0,
      progress: statistics.value?.clearances?.financial?.rate || 0,
      color: "#10b981",
      desc:
        "قيد الانتظار: " +
        (statistics.value?.clearances?.financial?.pending || 0) +
        " | تمت: " +
        (statistics.value?.clearances?.financial?.cleared || 0),
    },
    {
      label: "الشهادات المصدرة",
      value: statistics.value?.certificates?.issued || 0,
      unit: "شهادة",
      icon: "mdi-certificate-outline",
      theme: "blue-theme",
      trend: 0,
      progress: statistics.value?.certificates?.issuance_rate || 0,
      color: "#3b82f6",
      desc:
        "مجموع المؤهلين (مرتبة الشرف)" +
        " " +
        " " +
        (statistics.value?.honors?.total_eligible || 0),
    },
    {
      label: "إخلااءت سكن",
      value: statistics.value?.clearances?.housing?.cleared || 0,
      unit: "",
      icon: "mdi-check-all",
      theme: "amber-theme",
      trend: 0,
      progress: statistics.value?.clearances?.housing?.rate || 0,
      color: "#f59e0b",
      desc:
        "قيد الانتظار: " +
        (statistics.value?.clearances?.housing?.pending || 0) +
        " | تمت: " +
        (statistics.value?.clearances?.housing?.cleared || 0),
    },
  ];
});

const statusMetrics = computed(() => {
  return [
    {
      label: "الشهادات المستلمة",
      value: statistics.value?.certificates?.issued || 0,
      unit: "شهادة",
      percent:
        Math.round(
          ((statistics.value?.certificates?.issued || 0) /
            (statistics.value?.certificates?.issued || 1)) *
            100
        ) || 0,
      color: "#6366f1",
    },
    {
      label: "إجمالي المؤهلين للتخرج",
      value: statistics.value?.honors?.total_eligible || 0,
      unit: "خريج",
      percent: statistics.value?.honors?.total_eligible || 0,
      color: "#f43f5e",
    },
  ];
});

const series = computed(() => {
  return {
    graduatesByYear: [
      {
        name: "عدد الخريجين",
        data: charts.value?.graduates_by_year?.values || [],
      },
    ],
    kpiRadial: kpis.value?.map((k) => k.value) || [],
    statusRadial: [
      Math.round(
        ((statistics.value?.certificates?.issued || 0) /
          (statistics.value?.graduates?.total || 1)) *
          100
      ) || 0,
      statistics.value?.housing?.rate || 0,
    ],
    graduatesByCollege: [
      {
        name: "عدد الخريجين",
        data: charts.value?.graduates_by_college?.values || [],
      },
    ],
  };
});

const chartOptions = computed(() => {
  const sharedConfig = {
    chart: {
      fontFamily: "Noto Sans Arabic, sans-serif",
      toolbar: { show: false },
      animations: { enabled: true, easing: "easeinout", speed: 1000 },
    },
    grid: { show: true, borderColor: "#f1f5f9", strokeDashArray: 4 },
    tooltip: { theme: "light" },
  };

  return {
    graduatesByYear: {
      ...sharedConfig,
      colors: ["#6366f1"],
      stroke: { curve: "smooth", width: 5 },
      fill: {
        type: "gradient",
        gradient: {
          shadeIntensity: 1,
          opacityFrom: 0.5,
          opacityTo: 0.05,
          stops: [0, 90, 100],
        },
      },
      xaxis: {
        categories: charts.value?.graduates_by_year?.labels || [],
        labels: { style: { colors: "#94a3b8", fontWeight: 700 } },
      },
      markers: {
        size: 5,
        colors: ["#6366f1"],
        strokeColors: "#fff",
        strokeWidth: 3,
        hover: { size: 8 },
      },
      dataLabels: { enabled: false },
    },
    kpiRadial: {
      ...sharedConfig,
      labels: kpis.value?.map((k) => k.name) || [],
      colors: ["#6366f1", "#10b981", "#f59e0b"],
      plotOptions: {
        radialBar: {
          hollow: { size: "50%" },
          track: { background: "#f8fafc", strokeWidth: "100%", margin: 10 },
          dataLabels: {
            name: {
              fontSize: "13px",
              fontWeight: 900,
              color: "#1e293b",
              offsetY: -10,
            },
            value: {
              fontSize: "18px",
              fontWeight: 900,
              color: "#0f172a",
              offsetY: 5,
              formatter: (v) => v + "%",
            },
            total: {
              show: true,
              label: "الأداء الإجمالي",
              color: "#64748b",
              fontWeight: 700,
              formatter: () => {
                const kpiList = kpis.value || [];
                const total = kpiList.reduce(
                  (acc, k) => acc + (k?.value || 0),
                  0
                );
                const avg = kpiList.length ? total / kpiList.length : 0;
                return Math.round(avg) + "%";
              },
            },
          },
        },
      },
      stroke: { lineCap: "round" },
    },
    graduatesByCollege: {
      ...sharedConfig,
      colors: ["#6366f1"],
      plotOptions: {
        bar: {
          borderRadius: 10,
          horizontal: true,
          distributed: true,
          barHeight: "40%",
          dataLabels: { position: "top" },
        },
      },
      dataLabels: {
        enabled: true,
        textAnchor: "start",
        offsetX: -30,
        style: { fontSize: "11px", fontWeight: 900, colors: ["#fff"] },
        formatter: (val, opt) =>
          opt.w.globals.labels[opt.dataPointIndex]?.substring(0, 10) + "...",
      },
      xaxis: {
        categories: charts.value?.graduates_by_college?.labels || [],
        labels: { show: false },
      },
      yaxis: { labels: { show: false } },
      grid: { show: false },
    },
    statusRadial: {
      ...sharedConfig,
      labels: ["إصدار الشهادات", "نسبة التوظيف"],
      colors: ["#6366f1", "#f43f5e"],
      stroke: { width: 4, colors: ["#fff"] },
      plotOptions: {
        radialBar: {
          startAngle: -120,
          endAngle: 120,
          hollow: { size: "60%" },
          track: { background: "#f1f5f9", strokeWidth: "100%", margin: 15 },
          dataLabels: {
            name: {
              show: true,
              fontSize: "13px",
              fontWeight: 900,
              offsetY: -10,
            },
            value: {
              show: true,
              fontSize: "22px",
              fontWeight: 900,
              offsetY: 5,
            },
            total: {
              show: true,
              label: "الكفاءة",
              fontSize: "11px",
              fontWeight: 700,
            },
          },
        },
      },
      stroke: { lineCap: "round" },
    },
  };
});

const getDegreeIcon = (key) => {
  const icons = {
    bachelor: "mdi-school",
    diploma: "mdi-card-account-details-outline",
    master: "mdi-school-outline",
    phd: "mdi-crown-outline",
  };
  return icons[key] || "mdi-account-school";
};

const getDegreeLabel = (key) => {
  const labels = {
    bachelor: "بكالوريوس",
    diploma: "دبلوم",
    master: "ماجستير",
    phd: "دكتوراه",
  };
  return labels[key] || key;
};

const getDegreeColor = (key) => {
  const colors = {
    bachelor: "#6366f1",
    diploma: "#10b981",
    master: "#f59e0b",
    phd: "#ec4899",
  };
  return colors[key] || "#94a3b8";
};
</script>

<style scoped>
/* @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@200;300;400;500;600;700;800;900&family=Noto+Sans+Arabic:wght@100;200;300;400;500;600;700;800;900&display=swap'); */

.graduates-elite-dashboard {
  min-height: 100vh;
  background: #f8fafc;
  font-family: "Plus Jakarta Sans", "Noto Sans Arabic", sans-serif;
  position: relative;
  overflow: hidden;
  direction: rtl;
}

/* Atmosphere Elements */
.atmosphere {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}

.grid-texture {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image: linear-gradient(
      rgba(99, 102, 241, 0.03) 1px,
      transparent 1px
    ),
    linear-gradient(90deg, rgba(99, 102, 241, 0.03) 1px, transparent 1px);
  background-size: 40px 40px;
}

.noise-layer {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: url(https://grainy-gradients.vercel.app/noise.svg);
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

/* Strategic Executive Header (Synced with AcademicDashboard) */
.official-glass-card {
  background: rgba(255, 255, 255, 0.9);
  /* backdrop-filter: blur(15px); */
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

/* Architecture Cards (Matching AcademicDashboard Style) */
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
  position: relative;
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
  background: rgba(255, 255, 255, 0.95);
  /* backdrop-filter: blur(12px); */
  /* -webkit-backdrop-filter: blur(12px); */
  border-radius: 24px;
  border: 1px solid rgba(255, 255, 255, 0.9);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.02), 0 4px 16px -4px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  transition: all 0.3s ease;
}

.intelligence-glass:hover {
  border-color: rgba(203, 213, 225, 0.6);
  box-shadow: 0 8px 32px -8px rgba(0, 0, 0, 0.12);
  transform: translateY(-2px);
}

.accent-line {
  width: 6px;
  height: 32px;
  border-radius: 99px;
}

.accent-line.indigo {
  background: #6366f1;
}

.accent-line.amber {
  background: #f59e0b;
}

.accent-line.rose {
  background: #f43f5e;
}

.accent-line.emerald {
  background: #10b981;
}

.title-accent {
  width: 4px;
  height: 24px;
  border-radius: 2px;
}

.title-accent.emerald {
  background: #10b981;
}

.title-accent.rose {
  background: #f43f5e;
}

.kpi-micro-box {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  background: #fcfdfe;
  border-radius: 20px;
  border: 1px solid #f8fafc;
  transition: all 0.2s;
}

.kpi-micro-box:hover {
  transform: translateX(-8px);
  background: white;
  border-color: #cbd5e1;
}

/* Status Metrics Shell */
.status-metric-card {
  background: #f8fafc;
  border-radius: 20px;
  border: 1px solid #f1f5f9;
  transition: all 0.3s ease;
}

.status-metric-card:hover {
  background: white;
  transform: translateX(-5px);
  box-shadow: 10px 10px 20px rgba(0, 0, 0, 0.02);
}

.status-metric-card .label {
  font-size: 0.75rem;
  letter-spacing: 0.02em;
}

/* Elite Honors Card */
.elite-honors-card {
  background: linear-gradient(135deg, #d97706 0%, #f59e0b 100%);
  border-radius: 32px;
  position: relative;
  overflow: hidden;
  box-shadow: 0 20px 40px -10px rgba(217, 119, 6, 0.3);
}

.prestige-symbol {
  width: 64px;
  height: 64px;
  background: rgba(255, 255, 255, 0.2);
  /* backdrop-filter: blur(10px); */
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(255, 255, 255, 0.3);
}

.honors-action-btn {
  background: rgba(255, 255, 255, 0.15) !important;
  color: white !important;
  border: 1px solid rgba(255, 255, 255, 0.3) !important;
  height: 52px !important;
  /* backdrop-filter: blur(5px); */
}

.honors-action-btn:hover {
  background: rgba(255, 255, 255, 0.25) !important;
  transform: translateY(-2px);
}

/* Alert Radar Design (Static) */
.status-radar {
  width: 44px;
  height: 44px;
  background: #f43f5e;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8px 16px -4px rgba(244, 63, 94, 0.4);
}

/* Key Utilities */
.text-tiny {
  font-size: 10px;
}

.border-t-dashed {
  border-top: 1px dashed #e2e8f0;
}

.kpi-micro-box {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  background: #fcfdfe;
  border-radius: 20px;
  border: 1px solid #f8fafc;
  transition: all 0.2s;
}

.kpi-micro-box:hover {
  transform: translateX(-8px);
  background: white;
  border-color: #cbd5e1;
}

.indicator-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

/* Clearance Pro Cards */
.clearance-pro-card {
  background: #fdfdfd;
  border: 1px solid #f1f5f9;
  border-radius: 24px;
  transition: all 0.3s ease;
}

.clearance-icon {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.clearance-icon.financial {
  background: #6366f1;
}

.clearance-icon.library {
  background: #10b981;
}

.clearance-icon.labs {
  background: #f59e0b;
}

.clearance-icon.housing {
  background: #ec4899;
}

/* Response Design Tweaks */
@media (max-width: 1264px) {
  .dashboard-core {
    /* padding: 0 16px; */
  }

  .card-mid .value {
    font-size: 2.2rem;
  }
}

@media (max-width: 960px) {
  .official-glass-card {
    padding: 12px !important;
  }

  .header-inner {
    flex-direction: column !important;
    gap: 20px !important;
    text-align: center;
  }

  .official-command-dock {
    width: 100%;
    flex-wrap: wrap;
    justify-content: center;
  }

  .title-block {
    text-align: center;
  }

  .card-mid .value {
    font-size: 2rem;
  }

  .scroll-container {
    padding: 1rem;
  }
}

@media (max-width: 600px) {
  .scroll-container {
    padding: 0rem;
  }

  .official-command-dock {
    flex-direction: column !important;
    width: 100%;
    padding: 16px !important;
  }

  .dock-separator {
    display: none !important;
  }

  .filter-item,
  .date-dock-group,
  .dock-action-btn {
    width: 100% !important;
  }

  .date-dock-group {
    justify-content: center !important;
  }

  .dock-date-input {
    width: 100% !important;
  }

  .card-mid .value {
    font-size: 1.8rem;
  }

  .panel-header {
    padding: 24px 20px 0 !important;
  }

  .intelligence-glass {
    border-radius: 20px;
  }

  .elite-honors-card {
    padding: 24px !important;
  }

  .prestige-symbol {
    width: 48px;
    height: 48px;
    border-radius: 14px;
  }

  .prestige-symbol .v-icon {
    size: 24;
  }
}

/* Animations (Matching AcademicDashboard) */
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
    transform: translateY(25px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes sDown {
  from {
    opacity: 0;
    transform: translateY(-25px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

[v-animate="fade-up-0"] {
  animation-delay: 0.05s;
}

[v-animate="fade-up-1"] {
  animation-delay: 0.1s;
}

[v-animate="fade-up-2"] {
  animation-delay: 0.15s;
}

[v-animate="fade-up-3"] {
  animation-delay: 0.2s;
}
</style>
