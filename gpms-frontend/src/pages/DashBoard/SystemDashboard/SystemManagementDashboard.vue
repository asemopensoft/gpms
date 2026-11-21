<template>
  <div
    class="academic-elite-dashboard"
    :class="{ 'theme-dark': isDark }"
    :data-is-loaded="isLoaded"
  >
    <div class="atmosphere">
      <div class="grid-texture"></div>
      <div class="noise-layer"></div>
    </div>

    <div class="scroll-container">
      <div class="dashboard-core">
        <!-- Official Institutional Header (Aligned with Academic Elite) -->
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
              <div class="branding-official d-flex align-center ga-4">
                <div class="brand-monogram">
                  <div class="monogram-frame">
                    <v-icon color="indigo-darken-3" size="28"
                      >mdi-bank-outline</v-icon
                    >
                  </div>
                  <div class="frame-edge"></div>
                </div>
                <div>
                  <div class="d-flex align-center flex-wrap ga-3">
                    <h1
                      class="
                        header-title
                        text-h5
                        font-weight-black
                        text-slate-900
                        mb-0
                      "
                      style="line-height: 1.2"
                    >
                      إدارة النظم المركزية
                    </h1>
                    <v-chip
                      size="small"
                      color="indigo"
                      variant="tonal"
                      class="font-weight-bold px-3"
                      rounded="lg"
                    >
                      <v-icon start size="14" class="ml-1"
                        >mdi-calendar-check</v-icon
                      >
                      {{ statistics.academic_years?.current?.name || "---" }}
                    </v-chip>
                  </div>
                  <p
                    class="
                      text-caption text-slate-400
                      font-weight-medium
                      mt-1
                      mb-0
                    "
                  >
                    لوحة القيادة والمؤشرات الاستراتيجية
                  </p>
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

        <!-- Architectural Matrix Stats -->
        <v-row class="mb-12 g-6">
          <v-col
            v-for="(card, i) in mainStats"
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
                    <h2 class="value tracking-tighter">
                      {{ card.value.toLocaleString() }}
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

        <!-- Main Intelligence Hub -->
        <v-row class="mb-12 g-8">
          <!-- Dynamic Specialization Flow -->
          <v-col cols="12" lg="12">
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
                      التخصصات الأكاديمية
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      توزيع البرامج الدراسية والاعتمادات حسب الكليات
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6 pb-12">
                <apexchart
                  v-if="isLoaded"
                  type="bar"
                  :height="mainChartHeight"
                  :options="chartOptions.collegesSpecs"
                  :series="series.collegesSpecs"
                >
                </apexchart>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- Global Analysis Matrix -->
        <v-row class="mb-12 g-10">
          <!-- Infrastructure Capacity -->
          <v-col cols="12" md="6">
            <div
              class="intelligence-glass fixed-panel-height"
              v-animate="'fade-up'"
            >
              <div class="panel-header-pro pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="title-accent emerald"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800">
                      تحليل كفاءة القدرة الاستيعابية
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      قياس الكثافة التشغيلية ونسب الإشغال
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6">
                <div class="nightingale-architecture-wrapper">
                  <apexchart
                    v-if="
                      isLoaded &&
                      series.buildingsCapacity &&
                      series.buildingsCapacity.length > 0
                    "
                    type="polarArea"
                    :height="chartCapacityHeight"
                    :options="chartOptions.buildingsCapacity"
                    :series="series.buildingsCapacity"
                  >
                  </apexchart>
                  <div v-else-if="isLoaded" class="chart-empty-state">
                    <v-icon size="48" color="slate-200">mdi-chart-rose</v-icon>
                    <span class="mt-4 text-slate-400 font-weight-bold"
                      >لا توجد بيانات كافية للتحليل</span
                    >
                  </div>
                </div>
              </div>
            </div>
          </v-col>

          <!-- Levels Distribution -->
          <v-col cols="12" md="6">
            <div
              class="intelligence-glass fixed-panel-height"
              v-animate="'fade-up-delay-1'"
            >
              <div class="panel-header-pro pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="title-accent sky"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800">
                      توزيع المستويات التعليمية
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      تحليل الكفاءة النوعية حسب المستويات
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6">
                <div class="donut-pro-wrapper">
                  <apexchart
                    v-if="isLoaded"
                    type="donut"
                    :height="360"
                    :options="chartOptions.levelDist"
                    :series="series.levelDist"
                  ></apexchart>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>

        <v-row class="mb-12 g-8">
            <!-- KPI Health Monitor -->
          <v-col cols="12" lg="6">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay'">
              <div class="panel-header pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line amber"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      مؤشرات الكفاءة التشغيلية
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      قياس الأداء مقابل الأهداف الاستراتيجية
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6 pt-0 d-flex flex-column align-center">
                <apexchart
                  v-if="isLoaded"
                  type="radialBar"
                  height="340"
                  :options="chartOptions.kpiRadial"
                  :series="series.kpiRadial"
                ></apexchart>

                <div class="kpi-legend-list mt-6 w-100 px-4">
                  <div
                    v-for="(kpi, i) in kpis"
                    :key="i"
                    class="
                      legend-item
                      d-flex
                      align-center
                      justify-space-between
                      pa-4
                      mb-3
                    "
                    v-animate="'fade-up'"
                  >
                    <div class="d-flex align-center ga-3">
                      <div
                        class="legend-dot"
                        :style="{
                          background: getKpiColor(kpi.status),
                          boxShadow:
                            '0 0 10px ' + getKpiColor(kpi.status) + '60',
                        }"
                      ></div>
                      <span class="legend-label">{{ kpi.name }}</span>
                    </div>
                    <div class="d-flex align-center ga-2">
                      <span class="legend-value font-weight-black"
                        >{{ kpi.value }}{{ kpi.unit }}</span
                      >
                      <v-icon
                        :color="getKpiColor(kpi.status)"
                        size="18"
                        class="mr-2"
                      >
                        {{
                          kpi.value > 80
                            ? "mdi-trending-up"
                            : "mdi-trending-neutral"
                        }}
                      </v-icon>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
                    <!-- Regulatory Assets -->
                    <v-col cols="12" md="6">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div class="panel-header-pro pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="title-accent rose"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800">
                      إدارة الأصول التنظيمية
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      حوكمة السياسات والقرارات المؤسسية
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-10">
                <div class="asset-analytics-preview mb-8">
                  <apexchart
                    v-if="isLoaded"
                    type="bar"
                    height="140"
                    :options="chartOptions.assetDist"
                    :series="series.assetDist"
                  >
                  </apexchart>
                </div>
                <v-row dense>
                  <v-col cols="12">
                    <div class="asset-card-pro indigo-glow">
                      <div class="asset-icon-box">
                        <v-icon color="#6366f1"
                          >mdi-shield-check-outline</v-icon
                        >
                      </div>
                      <div class="asset-details">
                        <span class="a-label">المستودع التنظيمي</span>
                        <span class="a-title">لوائح الأنظمة الأساسية</span>
                        <div class="a-meta">
                          <span class="a-val"
                            >{{
                              statistics.regulations?.total || 0
                            }}
                            وثيقة</span
                          >
                          |
                          <span class="text-caption text-slate-400"
                            >حديثة:
                            {{ statistics.regulations?.recent || 0 }}</span
                          >
                        </div>
                      </div>
                      <v-btn
                        icon="mdi-chevron-left"
                        variant="text"
                        density="comfortable"
                        color="slate-400"
                      ></v-btn>
                    </div>
                  </v-col>
                  <v-col cols="12" class="mt-4">
                    <div class="asset-card-pro amber-glow">
                      <div class="asset-icon-box">
                        <v-icon color="#f59e0b"
                          >mdi-lightning-bolt-outline</v-icon
                        >
                      </div>
                      <div class="asset-details">
                        <span class="a-label">مركز العمليات</span>
                        <span class="a-title"
                          >التعاميم والقرارات التنفيذية</span
                        >
                        <div class="a-meta">
                          <span class="a-val"
                            >{{
                              statistics.generalizations?.total || 0
                            }}
                            حركة</span
                          >
                          |
                          <span class="text-caption text-slate-400"
                            >خلال الفترة:
                            {{
                              statistics.generalizations?.in_period || 0
                            }}</span
                          >
                        </div>
                      </div>
                      <v-btn
                        icon="mdi-chevron-left"
                        variant="text"
                        density="comfortable"
                        color="slate-400"
                      ></v-btn>
                    </div>
                  </v-col>
                  <v-col cols="12" class="mt-4">
                    <div class="asset-card-pro emerald-glow">
                      <div class="asset-icon-box">
                        <v-icon color="#10b981">mdi-auto-fix</v-icon>
                      </div>
                      <div class="asset-details">
                        <span class="a-label">معايير الجودة</span>
                        <span class="a-title">أنظمة التقييم والدرجات</span>
                        <div class="a-meta">
                          <span class="a-val"
                            >{{ statistics.grading_systems?.total || 0 }} أنظمة
                            معتمدة</span
                          >
                        </div>
                      </div>
                    </div>
                  </v-col>
                </v-row>
              </div>
            </div>
          </v-col>
        </v-row>


        <!-- Monitoring & Activity Hub -->
        <v-row class="mb-12 g-8">


          <!-- Recent Activity Feed -->
          <v-col cols="12" md="12">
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
                    v-for="(act, i) in recent_activities"
                    :key="i"
                    class="activity-node"
                  >
                    <div class="node-track">
                      <div class="node-dot" :class="act.type"></div>
                      <div
                        class="node-line"
                        v-if="i < recent_activities.length - 1"
                      ></div>
                    </div>
                    <div class="node-content">
                      <div class="node-card">
                        <div
                          class="d-flex align-center justify-space-between mb-1"
                        >
                          <span class="node-category" :class="act.type">{{
                            act.type
                          }}</span>
                          <span class="node-time">{{
                            formatTime(act.timestamp)
                          }}</span>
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



        <!-- Zero Enrollment Analysis (Replaces Alerts) -->
        <!-- Zero Enrollment Strategic Insight -->
        <v-row class="mb-4">
          <v-col cols="12">
            <div class="intelligence-glass" v-animate="'fade-up'">
              <div
                class="
                  d-flex
                  flex-column flex-md-row
                  align-center
                  justify-space-between
                  pa-6
                "
              >
                <!-- Text & Icon -->
                <div class="d-flex align-center ga-6 mb-4 mb-md-0">
                  <div class="insight-icon-box rose-glow">
                    <v-icon color="#e11d48" size="32"
                      >mdi-alert-rhombus-outline</v-icon
                    >
                  </div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800 mb-1">
                      التخصصات غير النشطة (صفرية الكثافة)
                    </h4>
                    <p class="text-body-2 text-slate-500 font-weight-medium">
                      تخصصات معتمدة لا يوجد بها طلبة مسجلين حالياً
                    </p>
                  </div>
                </div>

                <!-- Stat & visual -->
                <div class="d-flex align-center ga-8">
                  <div class="d-flex flex-column align-end">
                    <div class="d-flex align-baseline ga-2">
                      <span class="text-h4 font-weight-black text-rose-600">{{
                        totalZeroEnrollment
                      }}</span>
                      <span class="text-caption text-slate-400 font-weight-bold"
                        >تخصص</span
                      >
                    </div>
                    <span class="text-caption text-slate-400"
                      >من إجمالي
                      {{
                        statistics.academic_structure?.specializations?.total ||
                        0
                      }}
                      تخصص</span
                    >
                  </div>

                  <div
                    class="insight-progress-wrap d-none d-sm-block"
                    style="width: 140px"
                  >
                    <div
                      class="
                        d-flex
                        justify-space-between
                        text-caption
                        font-weight-bold
                        mb-1
                      "
                    >
                      <span class="text-rose-600"
                        >{{
                          Math.round(
                            (totalZeroEnrollment /
                              (statistics.academic_structure?.specializations
                                ?.total || 1)) *
                              100
                          )
                        }}%</span
                      >
                      <span class="text-slate-400">المعدل</span>
                    </div>
                    <v-progress-linear
                      :model-value="
                        (totalZeroEnrollment /
                          (statistics.academic_structure?.specializations
                            ?.total || 1)) *
                        100
                      "
                      color="#e11d48"
                      height="8"
                      rounded
                      bg-color="#fecdd3"
                      bg-opacity="0.3"
                    ></v-progress-linear>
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

<script>
import VueApexCharts from "vue3-apexcharts";
import { state } from "@/store/state";
import shared from "external-components";

export default {
  name: "SystemManagementDashboard",
  components: {
    apexchart: VueApexCharts,
  },
  data() {
    return {
      isLoaded: false,
      loading: false,
      isMobile: false,
      currentTime: "",
      filters: {
        period: "monthly",
        start_date: "",
        end_date: "",
        compare: true,
      },
      periodOptions: [
        { title: "يومي", value: "daily" },
        { title: "أسبوعي", value: "weekly" },
        { title: "شهري", value: "monthly" },
        { title: "فصلي", value: "semester" },
        { title: "سنوي", value: "yearly" },
      ],
      statistics: {
        academic_years: { total: 0, current: null, completed: 0 },
        academic_structure: {
          colleges: { total: 0, active: 0, with_general_specialization: 0 },
          sections: { total: 0 },
          specializations: { total: 0, general: 0, with_mandatory: 0 },
          subjects: { total: 0 },
        },
        infrastructure: {
          buildings: { total: 0 },
          halls: { total: 0, total_capacity: 0 },
        },
        regulations: { total: 0 },
        generalizations: { total: 0, in_period: 0 },
        grading_systems: { total: 0 },
      },
      charts: {
        colleges_by_specializations: { labels: [], values: [] },
        specializations_by_level: { labels: [], values: [] },
        buildings_capacity: { labels: [], values: [] },
      },
      recent_activities: [],
      kpis: [],
      alerts: [],
    };
  },
  computed: {
    isDark() {
      return (
        state.theme.name_en === "darkTheme" || state.theme.name_en === "dark"
      );
    },
    mainStats() {
      const stats = this.statistics;
      return [
        {
          label: "الكليات",
          value: stats?.academic_structure?.colleges?.total || 0,
          unit: "كلية",
          icon: "mdi-office-building-cog",
          theme: "indigo-theme",
          color: "#6366f1",
          status: `أقسام: ${
            stats?.academic_structure?.sections?.total || 0
          } | كليات نشطة: ${stats?.academic_structure?.colleges?.active || 0}`,
          desc: `كليات بتخصص عام: ${
            stats?.academic_structure?.colleges?.with_general_specialization ||
            0
          } || كليات نشطة: ${stats?.academic_structure?.colleges?.active || 0}`,
          trend: 0,
          progress: Math.round(
            ((stats?.academic_structure?.colleges?.active || 0) /
              (stats?.academic_structure?.colleges?.total || 1)) *
              100
          ),
        },
        {
          label: "التخصصات",
          value: stats?.academic_structure?.specializations?.total || 0,
          unit: "تخصص",
          icon: "mdi-school-outline",
          theme: "emerald-theme",
          color: "#10b981",
          status: `مقررات: ${stats?.academic_structure?.subjects?.total || 0}`,
          desc: `تخصص عام: ${
            stats?.academic_structure?.specializations?.general || 0
          } | إجباري: ${
            stats?.academic_structure?.specializations?.with_mandatory || 0
          }`,
          trend: 0,
          progress: Math.round(
            ((stats?.academic_structure?.specializations?.general || 0) /
              (stats?.academic_structure?.specializations?.total || 1)) *
              100
          ),
        },
        {
          label: "البنية التحتية",
          value: stats?.infrastructure?.halls?.total_capacity || 0,
          unit: "سعة استيعابية",
          icon: "mdi-domain",
          theme: "amber-theme",
          color: "#f59e0b",
          status: `عدد القاعات: ${stats?.infrastructure?.halls?.total || 0}`,
          desc: `عدد المباني: ${stats?.infrastructure?.buildings?.total || 0}`,
          trend: 0,
          progress: Math.min(
            Math.round(
              ((stats?.infrastructure?.halls?.total || 0) / 150) * 100
            ),
            100
          ),
        },
        {
          label: "الحوكمة والنظم",
          value:
            (stats?.regulations?.total || 0) +
            (stats?.generalizations?.total || 0),
          unit: "أصل تنظيمي",
          icon: "mdi-file-document-multiple-outline",
          theme: "rose-theme",
          color: "#f43f5e",
          status: `لوائح: ${stats?.regulations?.total || 0} | تعاميم: ${
            stats?.generalizations?.total || 0
          }`,
          desc: `أنظمة درجات: ${
            stats?.grading_systems?.total || 0
          } | تعاميم الفترة: ${stats?.generalizations?.in_period || 0}`,
          trend: 0,
          progress: Math.round(
            ((stats?.academic_years?.completed || 0) /
              (stats?.academic_years?.total || 1)) *
              100
          ),
        },
      ];
    },
    series() {
      const charts = this.charts || {};
      const stats = this.statistics || {};
      return {
        collegesSpecs: [
          {
            name: "التخصصات",
            data: (charts?.colleges_by_specializations?.values || []).map(
              (v) => parseFloat(v) || 0
            ),
          },
        ],
        levelDist: (charts?.specializations_by_level?.values || []).map(
          (v) => parseFloat(v) || 0
        ),
        buildingsCapacity: (charts?.buildings_capacity?.values || []).map(
          (v) => parseFloat(v) || 0
        ),
        kpiRadial: this.kpis?.map((k) => parseFloat(k.value) || 0) || [],
        assetDist: [
          {
            name: "العدد",
            data: [
              stats?.regulations?.total || 0,
              stats?.generalizations?.total || 0,
              stats?.grading_systems?.total || 0,
            ],
          },
        ],
      };
    },
    chartOptions() {
      const isDark = this.isDark;
      const sharedConfig = {
        theme: { mode: isDark ? "dark" : "light" },
        chart: {
          fontFamily: "Noto Sans Arabic, sans-serif",
          toolbar: { show: false },
          animations: { enabled: true, easing: "easeinout", speed: 800 },
          background: "transparent",
        },
        grid: {
          show: true,
          borderColor: isDark ? "rgba(255,255,255,0.05)" : "#f1f5f9",
          strokeDashArray: 4,
        },
        tooltip: { theme: isDark ? "dark" : "light" },
      };

      return {
        collegesSpecs: {
          ...sharedConfig,
          chart: {
            ...sharedConfig.chart,
            foreColor: isDark ? "#94a3b8" : "#000000",
          },
          colors: [
            "#6366f1",
            "#10b981",
            "#f59e0b",
            "#f43f5e",
            "#8b5cf6",
            "#0ea5e9",
            "#ec4899",
            "#f97316",
          ],
          plotOptions: {
            bar: {
              horizontal: true,
              borderRadius: 12,
              barHeight: "65%",
              distributed: true,
              dataLabels: { position: "top" },
            },
          },
          dataLabels: {
            enabled: true,
            offsetX: 35,
            style: {
              fontSize: "11px",
              fontWeight: 900,
              colors: [isDark ? "#f8fafc" : "#000000"],
            },
            formatter: (val) => val + " تخصص",
          },
          xaxis: {
            categories: this.charts.colleges_by_specializations?.labels || [],
            labels: {
              show: true,
              style: {
                color: isDark ? "#94a3b8" : "#000000",
                fontWeight: 700,
              },
            },
            axisBorder: { show: false },
          },
          yaxis: {
            labels: {
              maxWidth: 180,
              style: {
                color: isDark ? "#f8fafc" : "#000000",
                fontWeight: 800,
                fontSize: "12px",
              },
            },
          },
          legend: {
            show: true,
            position: "bottom",
            labels: { colors: isDark ? "#94a3b8" : "#000000" },
          },
          stroke: { show: true, width: 2, colors: ["transparent"] },
          responsive: [
            { breakpoint: 1400, options: { chart: { height: 400 } } },
            {
              breakpoint: 1200,
              options: {
                chart: { height: 380 },
                plotOptions: { bar: { barHeight: "75%" } },
              },
            },
            {
              breakpoint: 960,
              options: {
                chart: { height: 350 },
                yaxis: { labels: { maxWidth: 120 } },
              },
            },
            {
              breakpoint: 600,
              options: {
                chart: { height: 320 },
                yaxis: { labels: { show: false } },
                dataLabels: { enabled: false },
              },
            },
          ],
        },
        levelDist: {
          ...sharedConfig,
          labels: this.charts.specializations_by_level?.labels || [],
          colors: ["#6366f1", "#10b981", "#f59e0b", "#f43f5e", "#8b5cf6"],
          chart: {
            ...sharedConfig.chart,
            type: "donut",
            dropShadow: {
              enabled: true,
              blur: 8,
              left: 0,
              top: 10,
              color: "#000",
              opacity: 0.1,
            },
          },
          stroke: { show: false },
          plotOptions: {
            pie: {
              donut: {
                size: "78%",
                labels: {
                  show: true,
                  name: {
                    show: true,
                    fontSize: "14px",
                    fontWeight: 800,
                    color: isDark ? "#94a3b8" : "#64748b",
                    offsetY: -10,
                  },
                  value: {
                    show: true,
                    fontSize: "24px",
                    fontWeight: 900,
                    color: isDark ? "#f8fafc" : "#1e293b",
                    offsetY: 10,
                    formatter: (val) => val,
                  },
                  total: {
                    show: true,
                    label: "إجمالي التوزيع",
                    color: "#94a3b8",
                    fontSize: "11px",
                    fontWeight: 700,
                    formatter: (w) =>
                      w.globals.seriesTotals.reduce((a, b) => a + b, 0),
                  },
                },
              },
            },
          },
          legend: {
            show: true,
            position: "bottom",
            labels: { colors: isDark ? "#94a3b8" : "#64748b" },
          },
          responsive: [
            { breakpoint: 1400, options: { chart: { height: 340 } } },
            { breakpoint: 1200, options: { chart: { height: 320 } } },
            { breakpoint: 960, options: { chart: { height: 300 } } },
            {
              breakpoint: 600,
              options: {
                chart: { height: 260 },
                legend: { position: "bottom", fontSize: "10px" },
                plotOptions: {
                  pie: {
                    donut: {
                      size: "70%",
                      labels: { total: { fontSize: "12px" } },
                    },
                  },
                },
              },
            },
          ],
        },
        buildingsCapacity: {
          ...sharedConfig,
          chart: {
            ...sharedConfig.chart,
            type: "polarArea",
          },
          labels: this.charts.buildings_capacity?.labels || [],
          colors: [
            "#6366f1",
            "#10b981",
            "#f59e0b",
            "#f43f5e",
            "#8b5cf6",
            "#0ea5e9",
          ],
          fill: {
            type: "gradient",
            gradient: {
              shade: "dark",
              type: "vertical",
              shadeIntensity: 0.2,
              gradientToColors: [
                "#818cf8",
                "#34d399",
                "#fbbf24",
                "#fb7185",
                "#a78bfa",
                "#38bdf8",
              ],
              inverseColors: true,
              opacityFrom: 0.9,
              opacityTo: 0.95,
              stops: [0, 100],
            },
          },
          stroke: { width: 3, colors: [isDark ? "#1e293b" : "#fff"] },
          plotOptions: {
            polarArea: {
              rings: {
                strokeWidth: 1.5,
                strokeColor: isDark ? "rgba(255,255,255,0.06)" : "#e2e8f0",
              },
              spokes: {
                strokeWidth: 1.5,
                connectorColors: isDark ? "rgba(255,255,255,0.06)" : "#e2e8f0",
              },
            },
          },
          legend: {
            show: true,
            position: "bottom",
            offsetY: -10, // Slightly adjusted for the new fixed height
            fontSize: "12px",
            fontWeight: 700,
            labels: { colors: isDark ? "#94a3b8" : "#64748b" },
            markers: { radius: 6, margin: 4 },
          },
          yaxis: { show: false },
          tooltip: {
            y: {
              formatter: (val) => val.toLocaleString() + " مقعد",
              title: { formatter: (name) => name + ":" },
            },
          },
          responsive: [
            {
              breakpoint: 1200,
              options: {
                chart: { height: 380 },
                legend: { position: "bottom", fontSize: "12px" },
              },
            },
            {
              breakpoint: 960,
              options: {
                chart: { height: 350 },
                legend: { position: "bottom", fontSize: "11px" },
              },
            },
            {
              breakpoint: 600,
              options: {
                chart: { height: 320 },
                legend: {
                  show: true,
                  position: "bottom",
                  fontSize: "10px",
                  offsetY: 0,
                  itemMargin: { horizontal: 5, vertical: 2 },
                },
              },
            },
          ],
        },
        assetDist: {
          ...sharedConfig,
          chart: {
            ...sharedConfig.chart,
            type: "bar",
            sparkline: { enabled: true },
          },
          colors: ["#6366f1", "#f59e0b", "#10b981"],
          plotOptions: {
            bar: {
              horizontal: false,
              columnWidth: "50%",
              borderRadius: 8,
              distributed: true,
            },
          },
          tooltip: {
            enabled: true,
            y: { formatter: (val) => val + " سجل" },
          },
          responsive: [
            { breakpoint: 600, options: { chart: { height: 100 } } },
          ],
        },
        operatingPulse: {
          ...sharedConfig,
          chart: {
            ...sharedConfig.chart,
            type: "area",
            sparkline: { enabled: true },
            animations: { speed: 2000 },
          },
          colors: ["#6366f1"],
          fill: {
            type: "gradient",
            gradient: {
              shadeIntensity: 1,
              opacityFrom: 0.45,
              opacityTo: 0.05,
              stops: [20, 100],
            },
          },
          stroke: { curve: "smooth", width: 3 },
          tooltip: { enabled: false },
          responsive: [{ breakpoint: 600, options: { chart: { height: 80 } } }],
        },
        kpiRadial: {
          ...sharedConfig,
          labels: this.kpis?.map((k) => k.name) || [],
          colors: ["#6366f1", "#10b981", "#f59e0b", "#f43f5e"],
          plotOptions: {
            radialBar: {
              hollow: { size: "30%" },
              track: {
                background: isDark ? "rgba(255,255,255,0.05)" : "#f1f5f9",
                strokeWidth: "100%",
                margin: 10,
              },
              dataLabels: {
                name: {
                  fontSize: "13px",
                  fontWeight: 800,
                  color: isDark ? "#94a3b8" : "#64748b",
                  offsetY: -5,
                },
                value: {
                  fontSize: "20px",
                  fontWeight: 900,
                  color: isDark ? "#f8fafc" : "#1e293b",
                  offsetY: 5,
                },
                total: {
                  show: true,
                  label: "متوسط الأداء",
                  color: isDark ? "#94a3b8" : "#64748b",
                  fontSize: "11px",
                  formatter: (w) => {
                    const sum = w.globals.seriesTotals.reduce(
                      (a, b) => a + b,
                      0
                    );
                    return Math.round(sum / w.globals.series.length) + "%";
                  },
                },
              },
            },
          },
          stroke: { lineCap: "round" },
          responsive: [
            {
              breakpoint: 1400,
              options: {
                chart: { height: 340 },
                plotOptions: { radialBar: { hollow: { size: "25%" } } },
              },
            },
            { breakpoint: 1200, options: { chart: { height: 320 } } },
            { breakpoint: 960, options: { chart: { height: 300 } } },
            {
              breakpoint: 600,
              options: {
                chart: { height: 280 },
                plotOptions: {
                  radialBar: { dataLabels: { value: { fontSize: "16px" } } },
                },
              },
            },
          ],
        },
        zeroEnrollment: {
          ...sharedConfig,
          chart: {
            ...sharedConfig.chart,
            type: "treemap",
            toolbar: { show: false },
          },
          colors: ["#f43f5e", "#fb7185", "#fda4af", "#e11d48", "#be123c"],
          plotOptions: {
            treemap: {
              distributed: true,
              enableShades: false,
              shadeIntensity: 0.5,
              reverseNegativeShade: true,
              colorScale: {
                ranges: [
                  { from: 0, to: 5, color: "#fca5a5" },
                  { from: 6, to: 10, color: "#f87171" },
                  { from: 11, to: 20, color: "#ef4444" },
                ],
              },
            },
          },
          dataLabels: {
            enabled: true,
            style: {
              fontSize: "14px",
              fontWeight: "800",
              colors: ["#fff"],
            },
            formatter: function (text, op) {
              return [text, op.value + " تخصص"];
            },
            offsetY: -4,
          },
          tooltip: {
            y: { formatter: (val) => val + " تخصص مغلق/مجمد" },
          },
          title: {
            text: undefined,
          },
        },
      };
    },
    chartHeight() {
      return this.isMobile ? 320 : 360;
    },
    chartCapacityHeight() {
      return this.isMobile ? 320 : 400;
    },

    mainChartHeight() {
      return this.isMobile ? 380 : 420;
    },
    totalZeroEnrollment() {
      // Prefer count from API alerts if available
      const alert = this.alerts?.find(
        (a) => a.title?.includes("تخصصات بدون طلاب") || a.type === "info"
      );
      return alert && alert.count ? alert.count : 0;
    },
  },
  methods: {
    updateTime() {
      const now = new Date();
      this.currentTime = now.toLocaleTimeString("ar-SA", {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
      });
    },
    handleResize() {
      this.isMobile = window.innerWidth < 960;
    },
    getKpiColor(status) {
      const colors = {
        success: "#10b981",
        warning: "#f59e0b",
        danger: "#f43f5e",
        info: "#6366f1",
      };
      return colors[status] || colors.info;
    },
    getActIcon(type) {
      const icons = {
        generalization: "mdi-bullhorn-outline",
        regulation: "mdi-script-text-outline",
        structural: "mdi-office-building-cog",
      };
      return icons[type] || "mdi-circle-medium";
    },
    getKpiIcon(name) {
      const map = {
        "كفاءة النظم": "mdi-cpu-64-bit",
        "زمن الاستجابة": "mdi-timer-flash-outline",
        "معدل الأخطاء": "mdi-bug-outline",
        "توفر النظام": "mdi-server-network",
        "الأمان والنزاهة": "mdi-shield-check-outline",
        "جودة البيانات": "mdi-database-check-outline",
      };
      return map[name] || "mdi-gauge";
    },
    formatTime(ts) {
      if (!ts) return "";
      const d = new Date(ts);
      return (
        d.toLocaleTimeString("ar-SA", { hour: "2-digit", minute: "2-digit" }) +
        " - " +
        d.toLocaleDateString("ar-SA")
      );
    },
    async fetchDashboardData() {
      this.loading = true;
      try {
        const response = await shared.api.get(
          "/system-management/dashboard/system/",
          {
            params: this.filters,
          }
        );
        const data = response.data.data;

        if (data) {
          this.statistics = Object.assign({}, data.statistics);
          this.charts = Object.assign({}, data.charts);
          this.kpis = [...(data.kpis || [])];
          this.alerts = [...(data.alerts || [])];
          this.recent_activities = [...(data.recent_activities || [])];
        }
      } catch (error) {
        console.error("System Dashboard Critical Error:", error);
      } finally {
        this.loading = false;
      }
    },
  },
  mounted() {
    this.updateTime();
    this.timer = setInterval(this.updateTime, 1000);
    this.handleResize();
    window.addEventListener("resize", this.handleResize);
    this.fetchDashboardData();
    setTimeout(() => {
      this.isLoaded = true;
    }, 800);
  },
  beforeUnmount() {
    if (this.timer) clearInterval(this.timer);
    window.removeEventListener("resize", this.handleResize);
  },
};
</script>

<style scoped>
.academic-elite-dashboard {
  min-height: 100vh;
  padding: 32px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 50%, #e2e8f0 100%);
  font-family: "Noto Sans Arabic", "Plus Jakarta Sans", sans-serif;
  position: relative;
  overflow-x: hidden;
}

/* Clean Professional Atmosphere */
.atmosphere {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background:
        /* Top gradient glow */ radial-gradient(
      ellipse 80% 50% at 50% -20%,
      rgba(99, 102, 241, 0.08) 0%,
      transparent 50%
    ),
    /* Left accent */
      radial-gradient(
        ellipse 40% 60% at -10% 50%,
        rgba(99, 102, 241, 0.04) 0%,
        transparent 50%
      ),
    /* Right accent */
      radial-gradient(
        ellipse 40% 60% at 110% 50%,
        rgba(16, 185, 129, 0.04) 0%,
        transparent 50%
      ),
    /* Bottom fade */
      radial-gradient(
        ellipse 100% 40% at 50% 120%,
        rgba(148, 163, 184, 0.06) 0%,
        transparent 50%
      );
}

/* Subtle Grid Pattern */
.grid-texture {
  position: fixed;
  inset: 0;
  opacity: 0.4;
  background-image: linear-gradient(
      rgba(148, 163, 184, 0.04) 1px,
      transparent 1px
    ),
    linear-gradient(90deg, rgba(148, 163, 184, 0.04) 1px, transparent 1px);
  background-size: 40px 40px;
  mask-image: radial-gradient(
    ellipse 100% 80% at 50% 50%,
    black 20%,
    transparent 70%
  );
  pointer-events: none;
}

.noise-layer {
  display: none;
}

.scroll-container {
  position: relative;
  z-index: 10;
  max-width: 1750px;
  margin: 0 auto;
}

@media (max-width: 960px) {
  .scroll-container {
    padding: 20px 16px;
  }
}

@media (max-width: 600px) {
  .scroll-container {
    padding: 12px 8px;
  }
}

.dashboard-core {
  max-width: 1600px;
  margin: 0 auto;
  width: 100%;
  overflow-x: hidden;
}

/* Strategic Executive Header */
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

.status-badge-official {
  background: #eef2ff;
  border: 1px solid #c7d2fe;
  border-radius: 6px;
  color: #4338ca;
  font-size: 0.75rem;
  font-weight: 800;
  display: flex;
  align-items: center;
}

/* Integrated Official Command Dock */
.official-command-dock {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.02);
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

.dock-separator {
  width: 1px;
  height: 24px;
  background: #e2e8f0;
  margin: 0 8px;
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

.dock-date-input :deep(.v-field--focused) {
  border-color: #6366f1 !important;
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1) !important;
}

.dock-action-btn {
  height: 44px !important;
  border-radius: 12px !important;
  font-size: 0.85rem !important;
  text-transform: none !important;
  letter-spacing: 0 !important;
  transition: all 0.3s ease !important;
}

.dock-action-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 16px -2px rgba(15, 23, 42, 0.4) !important;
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
  background: #f1f5f9;
}

.icon-portal::after {
  content: "";
  position: absolute;
  inset: -6px;
  border-radius: 24px;
  opacity: 0;
  transition: 0.3s;
}

.architecture-card:hover .icon-portal::after {
  opacity: 0.2;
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

.architecture-card:hover .glow {
  opacity: 0.6;
}

.card-background .glow {
  position: absolute;
  top: -20%;
  right: -20%;
  width: 140%;
  height: 140%;
  background: radial-gradient(
    circle at center,
    currentColor 0%,
    transparent 70%
  );
  opacity: 0;
  transition: opacity 0.6s ease;
  filter: blur(40px);
  z-index: 0;
}

.indigo-theme {
  --card-accent: #6366f1;
}

.emerald-theme {
  --card-accent: #10b981;
}

.amber-theme {
  --card-accent: #f59e0b;
}

.rose-theme {
  --card-accent: #f43f5e;
}

.architecture-card .glow {
  background: radial-gradient(
    circle at center,
    var(--card-accent) 0%,
    transparent 70%
  );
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
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.02), 0 8px 32px -8px rgba(0, 0, 0, 0.12);
  transform: translateY(-2px);
}

.panel-header-pro {
  position: relative;
  z-index: 5;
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

/* Regulatory Items */
.reg-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 18px;
  background: #fcfdfe;
  border-radius: 20px;
  border: 1px solid #f1f5f9;
}

/* Legend & List Styles (Matching Academic Dashboard) */
.legend-item {
  background: white;
  border-radius: 12px;
  border: 1px solid #f1f5f9;
  transition: all 0.3s ease;
}

.legend-item:hover {
  border-color: #e2e8f0;
  box-shadow: 0 4px 12px -4px rgba(0, 0, 0, 0.05);
  transform: translateX(-4px);
}

.legend-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
  position: relative;
  border: 1.5px solid white;
  box-shadow: 0 0 8px currentColor;
}

/* Ensure the currentColor works by setting color on the dot parent or dot itself */
.legend-dot-container {
  display: flex;
  align-items: center;
}

.legend-label {
  font-size: 0.85rem;
  font-weight: 800;
  color: #64748b;
}

.legend-value {
  font-size: 1.1rem;
  font-weight: 900;
  color: #1e293b;
}

.theme-dark .legend-dot {
  border-color: #1e293b;
}

.theme-dark .legend-item {
  background: rgba(30, 41, 59, 0.5) !important;
  border-color: rgba(255, 255, 255, 0.05) !important;
}

.theme-dark .legend-label {
  color: #94a3b8 !important;
}

.theme-dark .legend-value {
  color: #f8fafc !important;
}

.kpi-legend-list {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.r-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.r-icon.indigo {
  background: #eef2ff;
  color: #6366f1;
}

.r-icon.amber {
  background: #fffbeb;
  color: #f59e0b;
}

.r-icon.emerald {
  background: #ecfdf5;
  color: #10b981;
}

.r-info {
  flex: 1;
}

.r-label {
  font-size: 11px;
  font-weight: 800;
  color: #000000;
}

.r-val {
  font-size: 1.2rem;
  font-weight: 900;
  color: #000000;
}

.r-trend {
  font-size: 11px;
  font-weight: 900;
  color: #10b981;
  background: #ecfdf5;
  padding: 2px 8px;
  border-radius: 6px;
}

.r-badge {
  font-size: 10px;
  font-weight: 900;
  color: #0d9488;
  background: #f0fdfa;
  padding: 2px 8px;
  border-radius: 6px;
}

/* Alert Banner */
.alerts-banner {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.alert-pill {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  border-radius: 99px;
  font-size: 0.85rem;
  border: 1.5px solid;
}

.alert-pill.info {
  background: #eef2ff;
  border-color: #c7d2fe;
  color: #4338ca;
}

.alert-pill.warning {
  background: #fffbeb;
  border-color: #fde68a;
  color: #b45309;
}

/* KPIs */
.kpi-intelligence-grid {
  display: grid;
  gap: 12px;
}

.kpi-premium-box {
  background: #fcfdfe;
  border: 1px solid #f1f5f9;
  border-radius: 20px;
  padding: 16px 20px;
  display: flex;
  align-items: center;
  gap: 16px;
}

.box-indicator {
  width: 6px;
  height: 32px;
  border-radius: 99px;
}

.box-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.box-label {
  font-size: 0.85rem;
  font-weight: 800;
  color: #000000;
}

.box-val {
  font-size: 1.2rem;
  font-weight: 900;
  color: #1e293b;
}

/* Animations & Responsive */
[v-animate] {
  opacity: 0;
}

[data-is-loaded="true"] [v-animate^="fade-up"] {
  animation: sUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

[data-is-loaded="true"] [v-animate="fade-down"] {
  animation: sDown 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

.status-chip {
  padding: 6px 12px;
  border-radius: 8px;
  font-size: 0.75rem;
  font-weight: 800;
  display: flex;
  align-items: center;
  gap: 6px;
}

.status-chip.warning {
  background: #fff1f2;
  color: #e11d48;
  border: 1px solid #fecdd3;
}

.theme-dark .status-chip.warning {
  background: rgba(225, 29, 72, 0.1);
  border-color: rgba(225, 29, 72, 0.3);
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

@media (max-width: 960px) {
  .scroll-container {
    padding: 20px;
  }

  .hub-glass-shell {
    border-radius: 32px;
    padding: 20px !important;
  }

  .pa-10,
  .pa-8 {
    padding: 24px !important;
  }
}

@media (max-width: 600px) {
  .scroll-container {
    padding: 8px 10px 40px 10px;
  }

  .dashboard-core {
    padding-bottom: 20px;
  }

  .branding-nexus h1 {
    font-size: 1.25rem !important;
    line-height: 1.2;
  }

  .filter-dock {
    width: 100%;
    flex-direction: column;
    padding: 12px;
    gap: 8px !important;
  }

  .premium-select,
  .premium-date-field {
    width: 100% !important;
  }

  .architecture-card {
    border-radius: 28px;
    padding: 24px 20px;
  }

  .card-mid .value {
    font-size: 2.1rem !important;
  }

  .intelligence-glass {
    border-radius: 28px !important;
    height: auto !important;
  }

  .panel-header,
  .pa-10,
  .pa-8,
  .pa-6 {
    padding: 20px !important;
  }

  .panel-header h3 {
    font-size: 1.1rem !important;
  }

  .hub-context-tools {
    width: 100% !important;
  }

  .v-row.g-4,
  .v-row.g-6,
  .v-row.g-8,
  .v-row.g-10 {
    margin-left: -8px !important;
    margin-right: -8px !important;
  }

  .v-col {
    padding: 8px !important;
  }

  .reg-item {
    padding: 14px;
    gap: 12px;
  }

  .r-val {
    font-size: 1.1rem;
  }

  .alert-premium-card {
    flex-direction: column;
    align-items: flex-start !important;
    gap: 12px;
    padding: 20px;
  }

  .alert-action-btn {
    width: 100%;
  }

  /* Strategic Insight Mobile Adjustments */
  .insight-icon-box {
    width: 48px;
    height: 48px;
  }

  .insight-icon-box .v-icon {
    font-size: 24px !important;
  }

  .insight-progress-wrap {
    width: 100% !important;
    margin-top: 12px;
  }

  .d-flex.align-center.ga-8 {
    flex-direction: column;
    align-items: flex-start !important;
    gap: 8px !important;
    width: 100%;
  }

  .d-flex.flex-column.align-end {
    align-items: flex-start !important;
    width: 100%;
  }
}

/* --- Dark Mode Semantic Overwrites --- */
.academic-elite-dashboard.theme-dark {
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
}

.theme-dark .official-glass-card {
  background: rgba(30, 41, 59, 0.7);
  border-color: rgba(255, 255, 255, 0.05);
}

/* --- Dark Mode Support --- */
.theme-dark {
  background: #0f172a !important;
}

.academic-elite-dashboard.theme-dark {
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
  color: #f1f5f9;
}

.theme-dark .atmosphere {
  background: radial-gradient(
      ellipse 80% 50% at 50% -20%,
      rgba(99, 102, 241, 0.15) 0%,
      transparent 50%
    ),
    radial-gradient(
      ellipse 40% 60% at -10% 50%,
      rgba(79, 70, 229, 0.08) 0%,
      transparent 50%
    ),
    radial-gradient(
      ellipse 100% 40% at 50% 120%,
      rgba(15, 23, 42, 0.5) 0%,
      transparent 50%
    );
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

.theme-dark .header-title,
.theme-dark .text-slate-900,
.theme-dark .text-slate-800,
.theme-dark .value,
.theme-dark .a-title,
.theme-dark .node-title,
.theme-dark .item-val {
  color: #f8fafc !important;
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

.theme-dark .official-command-dock {
  background: rgba(30, 41, 59, 0.8) !important;
  border-color: rgba(255, 255, 255, 0.1) !important;
}

.theme-dark .dock-date-input :deep(.v-field),
.theme-dark .dock-select-official :deep(.v-field) {
  background: #334155 !important;
}

.theme-dark .status-badge-official {
  background: rgba(99, 102, 241, 0.1);
  border-color: rgba(99, 102, 241, 0.2);
  color: #818cf8;
}

.theme-dark .grid-texture {
  opacity: 0.15;
}

.theme-dark .pro-linear-wrap {
  background: #334155 !important;
}

/* Fix for Vuetify Select and Text Fields in Dark Mode */
.theme-dark :deep(.v-field__input),
.theme-dark :deep(.v-select__selection-text),
.theme-dark :deep(.v-label) {
  color: #f8fafc !important;
}

.theme-dark :deep(.v-icon) {
  color: #94a3b8;
}

/* Activity Feed Styles */
.activity-feed {
  display: flex;
  flex-direction: column;
}

.activity-item {
  display: flex;
  gap: 20px;
}

.act-left {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.act-icon {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f8fafc;
  color: #475569;
}

.act-icon.generalization {
  background: #fffbeb;
  color: #f59e0b;
}

.act-icon.regulation {
  background: #eef2ff;
  color: #6366f1;
}

.act-line {
  width: 2px;
  flex-grow: 1;
  background: #f1f5f9;
  margin: 4px 0;
}

.theme-dark .act-line {
  background: rgba(255, 255, 255, 0.05);
}

.act-title {
  font-size: 0.95rem;
  font-weight: 800;
  color: #1e293b;
  margin-bottom: 4px;
}

.act-time {
  font-size: 0.75rem;
  font-weight: 700;
  color: #94a3b8;
}

/* Alerts Banner Pro */
.alerts-banner-pro {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.alert-premium-card {
  display: flex;
  align-items: center;
  padding: 16px 24px;
  background: white;
  border-radius: 24px;
  border: 1px solid #f1f5f9;
  gap: 20px;
}

.alert-status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.info .alert-status-dot {
  background: #6366f1;
  box-shadow: 0 0 10px #6366f1;
}

.warning .alert-status-dot {
  background: #f59e0b;
  box-shadow: 0 0 10px #f59e0b;
}

.danger .alert-status-dot {
  background: #f43f5e;
  box-shadow: 0 0 10px #f43f5e;
}

.alert-main-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.info .alert-main-icon {
  background: #eef2ff;
  color: #6366f1;
}

.warning .alert-main-icon {
  background: #fffbeb;
  color: #f59e0b;
}

.danger .alert-main-icon {
  background: #fff1f2;
  color: #f43f5e;
}

.alert-body {
  flex: 1;
}

.alert-title {
  font-size: 0.95rem;
  font-weight: 900;
  color: #1e293b;
}

.alert-msg {
  font-size: 0.8rem;
  font-weight: 700;
  color: #64748b;
}

.alert-action-btn {
  font-weight: 800 !important;
  font-size: 0.75rem !important;
}

/* --- Premium Asset Cards --- */
.asset-card-pro {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  background: #fcfdfe;
  border: 1px solid #f1f5f9;
  border-radius: 20px;
  transition: all 0.3s ease;
  cursor: pointer;
  position: relative;
  overflow: hidden;
}

.asset-card-pro:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 24px -10px rgba(0, 0, 0, 0.1);
}

.asset-icon-box {
  width: 48px;
  height: 48px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.asset-details {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.a-label {
  font-size: 10px;
  font-weight: 800;
  color: #94a3b8;
  text-transform: uppercase;
}

.a-title {
  font-size: 0.95rem;
  font-weight: 900;
  color: #1e293b;
  margin-bottom: 4px;
}

.a-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.a-val {
  font-size: 0.8rem;
  font-weight: 800;
  color: #64748b;
}

.a-tag {
  font-size: 9px;
  font-weight: 900;
  padding: 2px 6px;
  border-radius: 4px;
}

.a-tag.indigo {
  background: #eef2ff;
  color: #6366f1;
}

.a-tag.amber {
  background: #fffbeb;
  color: #f59e0b;
}

.status-verified {
  width: 22px;
  height: 22px;
  background: #10b981;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.theme-dark .asset-card-pro {
  background: rgba(255, 255, 255, 0.03);
}

.theme-dark .asset-icon-box {
  background: rgba(255, 255, 255, 0.05);
}

.theme-dark .a-title {
  color: #f8fafc;
}

.theme-dark .a-val {
  color: #94a3b8;
}

/* --- Modern Activity Hub --- */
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

.node-title {
  font-size: 0.9rem;
  font-weight: 800;
  color: #334155;
}

.theme-dark .node-title {
  color: #f1f5f9;
}

/* --- Chart Glass Wrapper --- */
.chart-glass-wrapper {
  background: rgba(255, 255, 255, 0.4);
  /* backdrop-filter: blur(10px); */
  border-radius: 20px;
  padding: 10px;
}

.theme-dark .chart-glass-wrapper {
  background: rgba(0, 0, 0, 0.1);
}

/* --- Pulse & Asset Enhancements --- */
.pulse-monitor-box {
  background: #f8fafc;
  border-radius: 28px;
  padding: 24px;
  border: 1px solid #f1f5f9;
}

.pulse-live-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #eef2ff;
  padding: 6px 14px;
  border-radius: 99px;
  color: #6366f1;
}

.p-dot {
  width: 8px;
  height: 8px;
  background: #6366f1;
  border-radius: 50%;
  box-shadow: 0 0 10px #6366f1;
  animation: pulse-ring 2s cubic-bezier(0.455, 0.03, 0.515, 0.955) infinite;
}

@keyframes pulse-ring {
  0% {
    transform: scale(1);
    opacity: 1;
  }

  50% {
    transform: scale(1.5);
    opacity: 0.5;
  }

  100% {
    transform: scale(1);
    opacity: 1;
  }
}

.asset-analytics-preview {
  background: #fcfdfe;
  border-radius: 28px;
  padding: 20px 24px;
  border: 1px solid #f1f5f9;
}

.theme-dark .pulse-monitor-box,
.theme-dark .asset-analytics-preview {
  background: rgba(255, 255, 255, 0.02) !important;
  border-color: rgba(255, 255, 255, 0.05) !important;
}

.theme-dark .pulse-live-indicator {
  background: rgba(99, 102, 241, 0.1);
}

.text-tiny {
  font-size: 0.7rem;
  letter-spacing: 0.025em;
}

/* --- Nightingale Architecture --- */
.capacity-split-layout {
  display: flex;
  gap: 32px;
  align-items: center;
}

.visual-pane {
  flex: 1;
  min-width: 0;
}

.metrics-pane {
  width: 240px;
  flex-shrink: 0;
}

.fixed-panel-height {
  height: 520px;
  display: flex;
  flex-direction: column;
}

@media (max-width: 960px) {
  .fixed-panel-height {
    height: auto;
    min-height: 480px;
  }
}

.fixed-panel-height .pa-6 {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.nightingale-architecture-wrapper {
  position: relative;
  min-height: 320px;
  margin-top: -15px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
}

.efficiency-ledger {
  background: #f8fafc;
  border-radius: 24px;
  padding: 20px;
  border: 1px solid #f1f5f9;
}

.theme-dark .efficiency-ledger {
  background: rgba(255, 255, 255, 0.02);
}

.ledger-list {
  max-height: 320px;
  overflow-y: auto;
  padding-right: 4px;
}

.ledger-item {
  margin-bottom: 16px;
}

.ledger-item .item-name {
  font-size: 0.75rem;
  font-weight: 800;
  color: #475569;
}

.theme-dark .ledger-item .item-name {
  color: #94a3b8;
}

.ledger-item .item-val {
  font-size: 0.75rem;
  font-weight: 900;
  color: #1e293b;
}

.theme-dark .ledger-item .item-val {
  color: #f8fafc;
}

.mini-progress-track {
  height: 6px;
  background: #e2e8f0;
  border-radius: 99px;
  overflow: hidden;
}

.theme-dark .mini-progress-track {
  background: rgba(255, 255, 255, 0.05);
}

.progress-fill {
  height: 100%;
  border-radius: 99px;
  transition: width 1s ease;
}

.bespoke-scrollbar::-webkit-scrollbar {
  width: 4px;
}

.bespoke-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}

.bespoke-scrollbar::-webkit-scrollbar-thumb {
  background: #e2e8f0;
  border-radius: 10px;
}

.theme-dark .bespoke-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.1);
}

@media (max-width: 960px) {
  .official-command-dock {
    width: 100%;
    justify-content: center;
    flex-wrap: wrap;
    padding: 12px !important;
  }

  .dock-select-official {
    width: 100%;
  }

  .capacity-split-layout {
    flex-direction: column;
    gap: 16px;
  }

  .metrics-pane {
    width: 100%;
  }

  .nightingale-architecture-wrapper {
    min-height: 350px;
  }
}

@media (max-width: 600px) {
  .academic-elite-dashboard {
    padding: 0 !important;
  }

  .header-inner {
    padding: 20px 16px !important;
  }

  .brand-monogram {
    width: 50px !important;
    height: 50px !important;
  }

  .header-title {
    font-size: 1.25rem !important;
  }

  .official-command-dock {
    flex-direction: column;
    padding: 16px !important;
    gap: 12px !important;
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
    width: 100% !important;
    justify-content: space-between !important;
    padding: 0 !important;
  }

  .date-input-wrap {
    flex: 1;
    min-width: 0;
  }

  .dock-date-input {
    width: 100% !important;
  }

  .architecture-card {
    border-radius: 18px;
  }

  .card-content {
    padding: 24px !important;
  }

  .icon-portal {
    width: 48px !important;
    height: 48px !important;
  }

  .card-mid {
    margin-top: 16px !important;
  }

  .intelligence-glass {
    border-radius: 20px;
  }

  .panel-header,
  .panel-header-pro {
    padding: 20px 16px 0 !important;
  }
}
</style>
