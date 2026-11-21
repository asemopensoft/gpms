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
              <div class="branding-official d-flex align-center ga-5">
                <div class="brand-monogram">
                  <div class="monogram-frame">
                    <v-icon color="indigo-darken-3" size="30"
                      >mdi-bank-outline</v-icon
                    >
                  </div>
                  <div class="frame-edge"></div>
                </div>
                <div class="title-block">
                  <h1 class="header-title tracking-tight text-slate-900 mb-0">
                    لوحة الشؤون الأكاديمية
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
          <!-- Main Growth Hub -->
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
                  <div class="accent-line emerald"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      توزيع الدفعات حسب السنوات
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      تعداد الدفعات في كل سنة أكاديمية
                    </p>
                  </div>
                </div>
                <div class="panel-actions">
                  <v-btn-toggle
                    v-model="visualMode"
                    mandatory
                    class="pro-toggle"
                    density="compact"
                  >
                    <v-btn value="bar" flat
                      ><v-icon size="18">mdi-chart-bar</v-icon></v-btn
                    >
                    <v-btn value="area" flat
                      ><v-icon size="18">mdi-chart-areaspline</v-icon></v-btn
                    >
                  </v-btn-toggle>
                </div>
              </div>
              <div class="pa-6 pb-12">
                <apexchart
                  v-if="isLoaded"
                  :key="`batches-chart-${visualMode}-${charts.batches_by_year?.labels?.length}`"
                  :type="visualMode"
                  height="400"
                  :options="chartOptions.batchesByLevel"
                  :series="series.batchesByLevel"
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
                      مؤشرات الأداء الرئيسية (KPIs)
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      قياس كفاءة النظام مقابل الأهداف الاستراتيجية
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
                        <span class="val">{{ kpi.value }}{{ kpi.unit }}</span>
                        <span
                          class="text-caption text-slate-400 font-weight-medium"
                          v-if="kpi.target"
                        >
                          (الهدف: {{ kpi.target }}{{ kpi.unit }})
                        </span>
                      </div>
                    </div>
                    <div
                      class="indicator-dot"
                      :style="{
                        background: [
                          '#10b981',
                          '#3b82f6',
                          '#f59e0b',
                          '#34d399',
                        ][i % 4],
                      }"
                    ></div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- Global Analysis Matrix - Row 1 -->
        <v-row class="mb-10 g-10">
          <!-- 1. Strategic Student distribution Mapping -->
          <v-col cols="12" md="6">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div class="panel-header-pro pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="title-accent blue"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800">
                      اتجاهات الطلاب لكل مستوى
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      تطور أعداد الطلاب في كل مستوى
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-8">
                <apexchart
                  v-if="isLoaded"
                  type="bar"
                  height="320"
                  :options="chartOptions.studentsPerBatch"
                  :series="series.studentsPerBatch"
                >
                </apexchart>
              </div>
            </div>
          </v-col>

          <!-- توزيع المقررات حسب النوع -->
          <v-col cols="12" md="6">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-1'">
              <div class="panel-header-pro pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="title-accent indigo"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800">
                      توزيع المقررات حسب النوع
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      توزيع المواد (إلزامي، اختياري، متطلب)
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6">
                <div class="d-flex flex-column flex-md-row align-center ga-6">
                  <!-- Donut Chart -->
                  <div class="donut-chart-wrapper">
                    <apexchart
                      v-if="isLoaded"
                      type="donut"
                      height="280"
                      width="280"
                      :options="chartOptions.subjectsByType"
                      :series="series.subjectsByType"
                    >
                    </apexchart>
                    <div class="donut-center-label">
                      <span class="total-value">{{
                        statistics.semester_subjects?.total || 0
                      }}</span>
                      <span class="total-label">إجمالي</span>
                    </div>
                  </div>
                  <!-- Legend -->
                  <div class="subjects-legend flex-grow-1">
                    <div
                      v-for="(label, index) in charts.subjects_per_semester
                        ?.labels || []"
                      :key="index"
                      class="
                        legend-item
                        d-flex
                        align-center
                        justify-space-between
                        pa-4
                        mb-3
                      "
                    >
                      <div class="d-flex align-center ga-3">
                        <div
                          class="legend-dot"
                          :style="{ background: subjectColors[index] }"
                        ></div>
                        <span class="legend-label">{{ label }}</span>
                      </div>
                      <div class="d-flex align-center ga-2">
                        <span class="legend-value">{{
                          (charts.subjects_per_semester?.values || [])[index] ||
                          0
                        }}</span>
                        <span
                          class="legend-percent"
                          :style="{ color: subjectColors[index] }"
                        >
                          {{
                            calculatePercent(
                              (charts.subjects_per_semester?.values || [])[
                                index
                              ],
                              statistics.semester_subjects?.total
                            )
                          }}%
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- Global Analysis Matrix - Row 2 -->
        <v-row class="g-10">
          <!-- حالة الجداول الدراسية -->
          <v-col cols="12" md="6">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-2'">
              <div class="panel-header-pro pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="title-accent emerald"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800">
                      حالة الجداول الدراسية
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      متابعة الجداول والتعارضات
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6">
                <div class="d-flex flex-column flex-md-row align-center ga-6">
                  <!-- Radial Bar Chart -->
                  <div class="radial-chart-wrapper">
                    <apexchart
                      v-if="isLoaded"
                      type="radialBar"
                      height="280"
                      width="280"
                      :options="chartOptions.schedulesStatus"
                      :series="series.schedulesStatus"
                    >
                    </apexchart>
                  </div>
                  <!-- Stats Cards -->
                  <div class="schedules-stats flex-grow-1">
                    <div class="stat-card success-card pa-5 mb-4">
                      <div class="d-flex align-center justify-space-between">
                        <div class="d-flex align-center ga-3">
                          <div class="stat-icon success">
                            <v-icon size="24" color="white"
                              >mdi-check-circle</v-icon
                            >
                          </div>
                          <div>
                            <div class="stat-label">جداول سليمة</div>
                            <div class="stat-desc">بدون تعارضات</div>
                          </div>
                        </div>
                        <div class="stat-value success-text">
                          {{
                            (statistics.schedules?.total || 0) -
                            (statistics.schedules?.with_conflicts || 0)
                          }}
                        </div>
                      </div>
                    </div>
                    <div class="stat-card danger-card pa-5 mb-4">
                      <div class="d-flex align-center justify-space-between">
                        <div class="d-flex align-center ga-3">
                          <div class="stat-icon danger">
                            <v-icon size="24" color="white"
                              >mdi-alert-circle</v-icon
                            >
                          </div>
                          <div>
                            <div class="stat-label">تعارضات</div>
                            <div class="stat-desc">تحتاج مراجعة</div>
                          </div>
                        </div>
                        <div class="stat-value danger-text">
                          {{ statistics.schedules?.with_conflicts || 0 }}
                        </div>
                      </div>
                    </div>
                    <div class="stat-card total-card pa-5">
                      <div class="d-flex align-center justify-space-between">
                        <div class="d-flex align-center ga-3">
                          <div class="stat-icon total">
                            <v-icon size="24" color="white"
                              >mdi-table-clock</v-icon
                            >
                          </div>
                          <div>
                            <div class="stat-label">إجمالي الجداول</div>
                            <div class="stat-desc">كل الجداول المسجلة</div>
                          </div>
                        </div>
                        <div class="stat-value total-text">
                          {{ statistics.schedules?.total || 0 }}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>

          <!-- 4. Smart Monitoring & Alert Nerve Center -->
          <v-col cols="12" md="6">
            <div
              class="intelligence-glass alerts-panel-pro h-100"
              v-animate="'fade-up-delay-3'"
            >
              <div
                class="
                  panel-header-pro
                  pa-10
                  pb-0
                  d-flex
                  justify-space-between
                  align-center
                "
              >
                <div class="d-flex align-center ga-4">
                  <div class="title-accent rose"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800">
                      مركز الرصد الذكي وجودة البيانات
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      إدارة مخاطر النزاهة وكفاءة البيانات
                    </p>
                  </div>
                </div>
                <div class="status-radar-pro">
                  <v-icon color="white" size="22">mdi-shield-check</v-icon>
                </div>
              </div>
              <div class="pa-6">
                <v-row align="center">
                  <v-col cols="12" sm="6">
                    <!-- Quality Radar Chart -->
                    <div class="radar-chart-wrapper">
                      <apexchart
                        v-if="isLoaded"
                        type="radar"
                        height="300"
                        :options="chartOptions.qualityRadar"
                        :series="series.qualityRadar"
                      >
                      </apexchart>
                    </div>
                  </v-col>
                  <v-col cols="12" sm="6">
                    <!-- Alert Matrix Feed -->
                    <div v-if="alerts.length > 0" class="alert-matrix-feed">
                      <div
                        v-for="(alert, i) in alerts"
                        :key="i"
                        class="matrix-item-pro"
                        :class="alert.type"
                      >
                        <div class="item-icon-pro">
                          <v-icon size="20">{{
                            alert.type === "warning"
                              ? "mdi-alert"
                              : "mdi-information"
                          }}</v-icon>
                        </div>
                        <div class="item-details-pro">
                          <div class="message">{{ alert.title }}</div>
                          <div class="timestamp">{{ alert.message }}</div>
                        </div>
                        <div class="item-meta-pro" v-if="alert.count">
                          <v-chip
                            size="x-small"
                            :color="
                              alert.type === 'warning' ? 'amber' : 'indigo'
                            "
                            variant="flat"
                            class="font-weight-bold"
                          >
                            {{ alert.count }}
                          </v-chip>
                        </div>
                      </div>
                    </div>
                    <div
                      v-else
                      class="
                        empty-nexus-pro
                        d-flex
                        flex-column
                        align-center
                        pa-8
                      "
                    >
                      <v-icon color="emerald-lighten-4" size="48"
                        >mdi-shield-check-outline</v-icon
                      >
                      <span
                        class="
                          text-caption text-slate-400
                          font-weight-bold
                          mt-2
                        "
                        >لا توجد مخاطر مكتشفة حالياً</span
                      >
                    </div>
                  </v-col>
                </v-row>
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
  name: "AcademicEliteDashboard",
  components: {
    apexchart: VueApexCharts,
  },
  data() {
    return {
      isLoaded: false,
      loading: false,
      visualMode: "bar",
      currentTime: "",
      currentDateLabel: "",
      filters: {
        period: "monthly",
        start_date: "",
        end_date: "",
      },
      periodOptions: [
        { title: "يومي", value: "daily" },
        { title: "أسبوعي", value: "weekly" },
        { title: "شهري", value: "monthly" },
        { title: "فصلي", value: "semester" },
        { title: "سنوي", value: "yearly" },
      ],

      statistics: {
        batches: {
          total: 0,
          active: 0,
          graduated: 0,
          by_level: {},
        },
        subjects: {
          total: 0,
          active: 0,
          by_type: { mandatory: 0, elective: 0, university_requirement: 0 },
        },
        semester_subjects: {
          total: 0,
          current_semester: 0,
        },
        schedules: {
          total: 0,
          with_conflicts: 0,
        },
      },
      charts: {
        batches_by_year: { labels: [], values: [] },
        subjects_per_semester: { labels: [], values: [] },
        students_by_level: { labels: [], values: [] },
      },
      kpis: [],
      alerts: [],
    };
  },
  async mounted() {
    this.updateClock();
    setInterval(this.updateClock, 1000);
    await this.fetchDashboardData();
    setTimeout(() => {
      this.isLoaded = true;
    }, 400);
  },
  computed: {
    isDark() {
      return (
        state.theme.name_en === "darkTheme" || state.theme.name_en === "dark"
      );
    },
    masterStats() {
      // Calculate dynamic progress for semester subjects
      const semesterProgress =
        this.statistics.semester_subjects?.total > 0
          ? Math.round(
              (this.statistics.semester_subjects?.current_semester /
                this.statistics.semester_subjects?.total) *
                100
            )
          : 0;

      // Calculate dynamic progress for schedules (non-conflicting)
      const schedulesProgress =
        this.statistics.schedules?.total > 0
          ? Math.round(
              ((this.statistics.schedules?.total -
                this.statistics.schedules?.with_conflicts) /
                this.statistics.schedules?.total) *
                100
            )
          : 0;

      return [
        {
          label: "إجمالي الدفعات",
          value: this.statistics.batches?.total || 0,
          unit: "دفعة",
          icon: "mdi-school",
          theme: "indigo-theme",
          trend: 0,
          progress: Math.round(
            ((this.statistics.batches?.active || 0) /
              (this.statistics.batches?.total || 1)) *
              100
          ),
          color: "#6366f1",
          desc: `النشطة: ${this.statistics.batches?.active || 0} | المتخرجة: ${
            this.statistics.batches?.graduated || 0
          }`,
        },
        {
          label: "إجمالي المقررات",
          value: this.statistics.semester_subjects?.total || 0,
          unit: "مقرر",
          icon: "mdi-book-open-page-variant",
          theme: "emerald-theme",
          trend: 0,
          progress: Math.round(
            ((this.statistics.semester_subjects?.active || 0) /
              (this.statistics.semester_subjects?.total || 1)) *
              100
          ),
          color: "#10b981",
          desc: `المقررات النشطة: ${
            this.statistics.semester_subjects?.active || 0
          }`,
        },
        {
          label: "الفصول",
          value: this.statistics.semesters?.active || 0,
          unit: "فصل",
          icon: "mdi-calendar-check",
          theme: "amber-theme",
          trend: 0,
          progress: Math.round(
            ((this.statistics.semesters?.active || 0) /
              (this.statistics.semesters?.total || 1)) *
              100
          ),
          color: "#f59e0b",
          desc: `من إجمالي ${
            this.statistics.semesters?.total || 0
          } الفصول المسجلة`,
        },
        {
          label: "إجمالي المستويات الدراسية",
          value: this.statistics.levels?.total || 0,
          unit: "مستوى",
          icon: "mdi-file-clock-outline",
          theme: "rose-theme",
          trend: 0,
          progress: Math.round(
            ((this.statistics.levels?.active || 0) /
              (this.statistics.levels?.total || 1)) *
              100
          ),
          color: "#f43f5e",
          desc: `مستويات نشطة: ${this.statistics.levels?.active || 0}`,
        },
      ];
    },
    subjectColors() {
      return ["#6366f1", "#10b981", "#f59e0b"];
    },
    schedulesSuccessRate() {
      const total = this.statistics.schedules?.total || 0;
      const conflicts = this.statistics.schedules?.with_conflicts || 0;
      if (total === 0) return 0;
      return Math.round(((total - conflicts) / total) * 100);
    },
    series() {
      return {
        batchesByLevel: [
          {
            name: "عدد الدفعات",
            data: this.charts.batches_by_year?.values || [],
          },
        ],
        kpiRadial: this.kpis.map((k) => parseFloat(k.value) || 0),
        studentsPerBatch: [
          {
            name: "عدد الطلاب",
            data: this.charts.students_by_level?.values || [],
          },
        ],
        subjectsByType: this.charts.subjects_per_semester?.values || [],
        schedulesStatus: [this.schedulesSuccessRate],
        qualityRadar: [
          {
            name: "مستوى الجودة",
            data: this.kpis.map((k) => parseFloat(k.value) || 0),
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
          animations: {
            enabled: true,
            easing: "easeinout",
            speed: 1000,
            animateGradually: { enabled: true, delay: 150 },
          },
          dropShadow: {
            enabled: true,
            top: 10,
            left: 0,
            blur: 15,
            opacity: isDark ? 0.3 : 0.05,
          },
        },
        grid: {
          show: true,
          borderColor: isDark ? "rgba(255,255,255,0.05)" : "#f1f5f9",
          strokeDashArray: 4,
          position: "back",
          xaxis: { lines: { show: false } },
          yaxis: { lines: { show: true } },
        },
        tooltip: {
          theme: isDark ? "dark" : "light",
          style: { fontSize: "12px", fontFamily: "Noto Sans Arabic" },
          marker: { show: true },
          y: { formatter: (v) => `${v} سجل` },
        },
        legend: {
          position: "top",
          horizontalAlign: "right",
          fontWeight: 800,
          labels: { colors: isDark ? "#94a3b8" : "#64748b" },
          itemMargin: { horizontal: 15 },
        },
      };

      return {
        // === توزيع الدفعات حسب المستويات - Area/Bar Chart ===
        batchesByLevel: {
          ...sharedConfig,
          colors: ["#10b981"],
          plotOptions: {
            bar: {
              borderRadius: 12,
              columnWidth: "50%",
              distributed: true,
              dataLabels: { position: "top" },
            },
          },
          stroke: { curve: "smooth", width: 3, lineCap: "round" },
          markers: {
            size: 6,
            strokeColors: "#fff",
            strokeWidth: 3,
            hover: { size: 8 },
          },
          fill: {
            type: "gradient",
            gradient: {
              shade: "light",
              type: "vertical",
              shadeIntensity: 0.4,
              gradientToColors: ["#34d399"],
              opacityFrom: 0.9,
              opacityTo: 0.4,
              stops: [0, 95, 100],
            },
          },
          xaxis: {
            categories: this.charts.batches_by_year?.labels || [],
            axisBorder: { show: false },
            axisTicks: { show: false },
            labels: {
              style: { colors: "#64748b", fontWeight: 700, fontSize: "12px" },
              offsetY: 2,
            },
          },
          yaxis: {
            labels: {
              style: { colors: "#94a3b8", fontWeight: 700, fontSize: "12px" },
              formatter: (val) => Math.round(val),
            },
          },
          dataLabels: {
            enabled: true,
            offsetY: -25,
            style: {
              fontWeight: 900,
              fontSize: "14px",
              colors: [isDark ? "#f8fafc" : "#1e293b"],
            },
            formatter: (val) => val,
            background: {
              enabled: true,
              foreColor: isDark ? "#1e293b" : "#fff",
              padding: 6,
              borderRadius: 8,
              borderWidth: 0,
              opacity: 0.9,
            },
          },
          tooltip: {
            theme: "light",
            y: { formatter: (val) => `${val} دفعة` },
          },
        },

        // === مؤشرات الأداء - Radial Bar Chart ===
        kpiRadial: {
          ...sharedConfig,
          labels: this.kpis.map((k) => k.name),
          colors: ["#10b981", "#3b82f6", "#f59e0b"],
          plotOptions: {
            radialBar: {
              offsetY: 0,
              startAngle: -135,
              endAngle: 135,
              hollow: {
                size: "45%",
                margin: 5,
                background: "transparent",
              },
              track: {
                background: "#f1f5f9",
                strokeWidth: "100%",
                margin: 8,
                dropShadow: {
                  enabled: true,
                  top: 2,
                  left: 0,
                  blur: 4,
                  opacity: 0.08,
                },
              },
              dataLabels: {
                name: {
                  show: true,
                  fontSize: "13px",
                  fontWeight: 800,
                  color: "#64748b",
                  offsetY: -5,
                },
                value: {
                  show: true,
                  fontSize: "20px",
                  fontWeight: 900,
                  color: "#1e293b",
                  offsetY: 5,
                  formatter: (v) => v + "%",
                },
                total: {
                  show: true,
                  label: "متوسط الأداء",
                  fontSize: "12px",
                  fontWeight: 700,
                  color: "#64748b",
                  formatter: () => {
                    const avg =
                      this.kpis.length > 0
                        ? Math.round(
                            this.kpis.reduce(
                              (a, b) => a + parseFloat(b.value),
                              0
                            ) / this.kpis.length
                          )
                        : 0;
                    return avg + "%";
                  },
                },
              },
            },
          },
          stroke: { lineCap: "round" },
        },

        // === اتجاهات الطلاب لكل دفعة - Horizontal Bar Chart ===
        // === اتجاهات الطلاب لكل دفعة - Bar Chart ===
        studentsPerBatch: {
          ...sharedConfig,
          colors: ["#f59e0b"],
          chart: { ...sharedConfig.chart, type: "bar" },
          plotOptions: {
            bar: {
              horizontal: true,
              borderRadius: 8,
              barHeight: "60%",
              distributed: true,
              dataLabels: { position: "center" },
            },
          },
          fill: {
            type: "gradient",
            gradient: {
              shade: isDark ? "dark" : "light",
              type: "horizontal",
              shadeIntensity: 0.3,
              gradientToColors: ["#fbbf24", "#fcd34d"],
              opacityFrom: 1,
              opacityTo: 0.8,
              stops: [0, 100],
            },
          },
          xaxis: {
            categories: this.charts.students_by_level?.labels || [],
            axisBorder: { show: false },
            axisTicks: { show: false },
            labels: {
              show: true,
              style: {
                fontSize: "11px",
                fontWeight: 700,
                colors: isDark ? "#94a3b8" : "#64748b",
              },
            },
          },
          yaxis: {
            labels: {
              style: {
                fontWeight: 800,
                colors: isDark ? "#f1f5f9" : "#334155",
                fontSize: "13px",
              },
              offsetX: 0,
            },
          },
          dataLabels: {
            enabled: true,
            textAnchor: "middle",
            style: {
              fontWeight: 900,
              fontSize: "14px",
              colors: ["#fff"],
            },
            formatter: (val) => val + " طالب",
            dropShadow: {
              enabled: true,
              top: 1,
              left: 1,
              blur: 2,
              opacity: 0.3,
            },
          },
          tooltip: {
            theme: "dark",
            y: { formatter: (val) => `${val} طالب` },
          },
        },

        // === توزيع المقررات حسب النوع - Donut Chart ===
        subjectsByType: {
          ...sharedConfig,
          labels: this.charts.subjects_per_semester?.labels || [],
          colors: ["#6366f1", "#10b981", "#f59e0b"],
          chart: {
            ...sharedConfig.chart,
            type: "donut",
            dropShadow: {
              enabled: true,
              top: 4,
              left: 0,
              blur: 10,
              opacity: isDark ? 0.3 : 0.1,
            },
          },
          stroke: { width: 4, colors: [isDark ? "#1e293b" : "#fff"] },
          legend: { show: false },
          plotOptions: {
            pie: {
              donut: {
                size: "72%",
                labels: {
                  show: true,
                  name: {
                    show: true,
                    fontSize: "13px",
                    fontWeight: 700,
                    color: isDark ? "#94a3b8" : "#64748b",
                    offsetY: -10,
                  },
                  value: {
                    show: true,
                    fontSize: "26px",
                    fontWeight: 900,
                    color: isDark ? "#f1f5f9" : "#1e293b",
                    offsetY: 4,
                    formatter: (val) => val,
                  },
                  total: {
                    show: true,
                    label: "إجمالي",
                    fontSize: "13px",
                    fontWeight: 700,
                    color: isDark ? "#64748b" : "#64748b",
                    formatter: () =>
                      this.statistics.semester_subjects?.total || 0,
                  },
                },
              },
              expandOnClick: true,
            },
          },
          dataLabels: { enabled: false },
          tooltip: {
            ...sharedConfig.tooltip,
            y: { formatter: (val) => `${val} مقرر` },
          },
        },

        // === حالة الجداول الدراسية - Radial Bar Chart ===
        schedulesStatus: {
          ...sharedConfig,
          colors: ["#10b981"],
          plotOptions: {
            radialBar: {
              startAngle: -120,
              endAngle: 120,
              hollow: {
                size: "70%",
                margin: 0,
                background: "transparent",
              },
              track: {
                background: isDark ? "rgba(255,255,255,0.05)" : "#fef2f2",
                strokeWidth: "100%",
                margin: 0,
                dropShadow: {
                  enabled: !isDark,
                  top: 2,
                  left: 0,
                  blur: 6,
                  opacity: 0.08,
                },
              },
              dataLabels: {
                name: {
                  show: true,
                  fontSize: "14px",
                  fontWeight: 700,
                  color: isDark ? "#94a3b8" : "#64748b",
                  offsetY: -12,
                },
                value: {
                  show: true,
                  fontSize: "36px",
                  fontWeight: 900,
                  color: "#10b981",
                  offsetY: 8,
                  formatter: (val) => val + "%",
                },
              },
            },
          },
          fill: {
            type: "gradient",
            gradient: {
              shade: "dark",
              type: "horizontal",
              shadeIntensity: 0.5,
              gradientToColors: ["#34d399"],
              inverseColors: false,
              opacityFrom: 1,
              opacityTo: 1,
              stops: [0, 100],
            },
          },
          labels: ["نسبة النجاح"],
          stroke: {
            lineCap: "round",
          },
        },

        // === رادار جودة البيانات - Radar Chart ===
        qualityRadar: {
          ...sharedConfig,
          colors: ["#f43f5e"],
          chart: {
            ...sharedConfig.chart,
            type: "radar",
            dropShadow: {
              enabled: true,
              blur: 8,
              left: 1,
              top: 1,
              opacity: isDark ? 0.3 : 0.1,
            },
          },
          stroke: {
            show: true,
            width: 3,
            colors: ["#f43f5e"],
            dashArray: 0,
          },
          fill: {
            opacity: isDark ? 0.4 : 0.2,
          },
          markers: {
            size: 4,
            colors: [isDark ? "#1e293b" : "#fff"],
            strokeColors: "#f43f5e",
            strokeWidth: 2,
          },
          xaxis: {
            categories: this.kpis.map((k) => k.name),
            labels: {
              show: true,
              style: {
                colors: Array(this.kpis.length || 5).fill(
                  isDark ? "#94a3b8" : "#64748b"
                ),
                fontSize: "11px",
                fontWeight: 800,
              },
            },
          },
          yaxis: {
            show: false,
            min: 0,
            max: 100,
            tickAmount: 5,
          },
          grid: {
            show: true,
            borderColor: isDark ? "rgba(255,255,255,0.05)" : "#e2e8f0",
          },
          plotOptions: {
            radar: {
              polygons: {
                strokeColors: isDark ? "rgba(255,255,255,0.05)" : "#f1f5f9",
                connectorColors: isDark ? "rgba(255,255,255,0.05)" : "#f1f5f9",
                fill: {
                  colors: isDark ? ["#1e293b", "#0f172a"] : ["#f8fafc", "#fff"],
                },
              },
            },
          },
        },
      };
    },
  },
  methods: {
    updateClock() {
      const now = new Date();
      this.currentTime = now.toLocaleTimeString("ar-YE", {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
      });
      this.currentDateLabel = now.toLocaleDateString("ar-YE", {
        weekday: "long",
        year: "numeric",
        month: "long",
        day: "numeric",
      });
    },
    async fetchDashboardData() {
      this.loading = true;
      try {
        const response = await shared.api.get(
          "/system-management/dashboard/academic/",
          {
            params: this.filters,
          }
        );
        const data = response.data.data;
        this.statistics = Object.assign({}, data.statistics);
        this.charts = Object.assign({}, data.charts);
        this.kpis = [...data.kpis];
        this.alerts = [...data.alerts];
      } catch (error) {
        console.error("Academic Dashboard Error:", error);
      } finally {
        this.loading = false;
      }
    },
    calculatePercent(value, total) {
      if (!total || total === 0) return 0;
      return Math.round((value / total) * 100);
    },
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

.grid-texture::after {
  display: none;
  /* Remove secondary grid for cleaner look */
}

/* Remove noise for cleaner design */
.noise-layer {
  display: none;
}

.scroll-container {
  position: relative;
  z-index: 10;
  max-width: 1750px;
  margin: 0 auto;
}

/* Strategic Executive Hub */
.executive-hub {
  position: relative;
}

/* --- Official Executive Header --- */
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
}

/* --- Tools & Command Bar --- */
.official-clock-box {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
}

.clock-time {
  font-size: 1.1rem;
  line-height: 1;
}

/* --- Integrated Official Command Dock --- */
.official-command-dock {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.02);
}

.dock-label {
  border-left: 1px solid #e2e8f0;
  height: 32px;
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

.dock-action-btn:active {
  transform: translateY(0);
}

.official-command-bar {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 14px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

.official-select {
  width: 150px;
}

.official-select :deep(.v-field) {
  background: transparent !important;
  font-weight: 700 !important;
  font-size: 0.9rem !important;
}

.official-date-input {
  width: 135px;
}

.official-date-input :deep(.v-field) {
  background: #f8fafc !important;
  border-radius: 10px !important;
  font-size: 0.85rem !important;
  color: #475569 !important;
}

.official-refresh-btn {
  height: 40px !important;
  border-radius: 10px !important;
  font-weight: 800 !important;
  letter-spacing: 0.5px !important;
  text-transform: none !important;
}

/* --- Dark Mode Semantic Variables & Overrides --- */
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

.theme-dark .official-glass-card {
  background: rgba(30, 41, 59, 0.7);
  border-color: rgba(255, 255, 255, 0.05);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.3);
}

.theme-dark .header-title {
  color: #f1f5f9;
}

.theme-dark .official-command-dock {
  background: rgba(15, 23, 42, 0.6);
  border-color: rgba(255, 255, 255, 0.1);
}

.theme-dark .dock-select-official :deep(.v-field) {
  color: #f1f5f9 !important;
}

.theme-dark .dock-date-input :deep(.v-field) {
  background: rgba(255, 255, 255, 0.05) !important;
  border-color: rgba(255, 255, 255, 0.1);
  color: #cbd5e1 !important;
}

.theme-dark .architecture-card {
  background: rgba(30, 41, 59, 0.5);
  border-color: rgba(255, 255, 255, 0.05);
}

.theme-dark .intelligence-glass {
  background: rgba(30, 41, 59, 0.4);
  border-color: rgba(255, 255, 255, 0.05);
}

.theme-dark .text-slate-900 {
  color: #f1f5f9 !important;
}

.theme-dark .text-slate-700 {
  color: #e2e8f0 !important;
}

.theme-dark .text-slate-500 {
  color: #94a3b8 !important;
}

.theme-dark .text-slate-400 {
  color: #64748b !important;
}

.theme-dark .stat-card,
.theme-dark .legend-item {
  background: rgba(15, 23, 42, 0.4);
  border-color: rgba(255, 255, 255, 0.05);
}

.theme-dark .legend-value {
  color: #f1f5f9;
}

.theme-dark .legend-percent {
  background: rgba(255, 255, 255, 0.05);
  color: #94a3b8;
}

.theme-dark .monogram-frame {
  background: #1e293b;
  border-color: #334155;
}

.theme-dark .official-refresh-btn {
  box-shadow: 0 4px 15px rgba(99, 102, 241, 0.2) !important;
}

.hub-glass-shell {
  background: rgba(255, 255, 255, 0.7);
  /* backdrop-filter: blur(30px) saturate(180%); */
  /* -webkit-backdrop-filter: blur(30px) saturate(180%); */
  border-radius: 32px;
  border: 1px solid rgba(255, 255, 255, 0.5);
  box-shadow: 0 10px 40px -10px rgba(0, 0, 0, 0.05),
    0 0 0 1px rgba(255, 255, 255, 0.4);
  overflow: hidden;
}

.inner-command-bridge {
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.4), transparent);
}

/* --- Branding Nexus --- */
.monogram-wrapper {
  position: relative;
  padding: 10px;
}

.nexus-monogram {
  position: relative;
  width: 64px;
  height: 64px;
  z-index: 5;
}

.monogram-core {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #0f172a, #1e293b);
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  z-index: 2;
  box-shadow: 0 12px 24px -6px rgba(15, 23, 42, 0.4);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.monogram-pulse {
  position: absolute;
  inset: -5px;
  background: #6366f1;
  border-radius: 24px;
  opacity: 0.2;
  filter: blur(10px);
  animation: pulse-ring 3s infinite;
}

.monogram-orbit {
  position: absolute;
  inset: -12px;
  border: 1px dashed rgba(16, 185, 129, 0.2);
  border-radius: 30px;
  animation: orbit-rotate 20s linear infinite;
}

@keyframes pulse-ring {
  0% {
    transform: scale(0.95);
    opacity: 0.1;
  }

  50% {
    transform: scale(1.05);
    opacity: 0.3;
  }

  100% {
    transform: scale(0.95);
    opacity: 0.1;
  }
}

@keyframes orbit-rotate {
  from {
    transform: rotate(0deg);
  }

  to {
    transform: rotate(360deg);
  }
}

.live-sync-tag {
  background: #f0fdf4;
  border: 1px solid rgba(34, 197, 94, 0.2);
  border-radius: 8px;
  color: #15803d;
}

.pulse-dot {
  width: 6px;
  height: 6px;
  background: #22c55e;
  border-radius: 50%;
  animation: status-pulse 1.5s infinite;
}

@keyframes status-pulse {
  0% {
    transform: scale(1);
    box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.4);
  }

  70% {
    transform: scale(1.2);
    box-shadow: 0 0 0 6px rgba(34, 197, 94, 0);
  }

  100% {
    transform: scale(1);
    box-shadow: 0 0 0 0 rgba(34, 197, 94, 0);
  }
}

/* --- Digital Clock --- */
.nexus-digital-clock {
  background: rgba(255, 255, 255, 0.6);
  border: 1px solid #f1f5f9;
  border-radius: 20px;
}

/* --- Command Dock --- */
.command-dock-pro {
  background: #0f172a;
  border-radius: 24px;
  box-shadow: 0 20px 40px -12px rgba(15, 23, 42, 0.25);
}

.premium-dock-select {
  width: 140px;
}

.premium-dock-select :deep(.v-field) {
  background: transparent !important;
  color: white !important;
  font-weight: 800 !important;
  font-size: 0.9rem !important;
}

.dock-divider {
  width: 1px;
  height: 30px;
  background: rgba(255, 255, 255, 0.1);
  margin: 0 10px;
}

.dock-date-field {
  width: 130px;
}

.dock-date-field :deep(.v-field) {
  background: rgba(255, 255, 255, 0.05) !important;
  border-radius: 12px !important;
  color: #94a3b8 !important;
  font-size: 0.8rem !important;
}

.dock-refresh-btn {
  border-radius: 16px !important;
  background: linear-gradient(to bottom, #1e293b, #0f172a) !important;
  border: 1px solid rgba(255, 255, 255, 0.05) !important;
  /* transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important; */
}

.dock-refresh-btn:hover {
  transform: rotate(180deg) scale(1.1);
  background: #1e293b !important;
}

.live-status-pill {
  display: flex;
  gap: 8px;
  background: #ecfdf5;
  border: 1px solid #10b981;
  padding: 4px 16px;
  border-radius: 99px;
}

.pulse-point {
  width: 8px;
  height: 8px;
  background: #10b981;
  border-radius: 50%;
  box-shadow: 0 0 10px #10b981;
  box-shadow: none;
}

.live-status-pill .tag {
  font-size: 0.75rem;
  font-weight: 900;
  color: #059669;
}

.cycle-monitor {
  background: white;
  border: 1.5px solid #f1f5f9;
  padding: 12px 28px;
  border-radius: 24px;
}

/* Premium Filter Dock */
.filter-dock {
  background: #f1f5f9;
  padding: 8px;
  border-radius: 20px;
  border: 1px solid #e2e8f0;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.03);
}

.premium-select {
  width: 150px;
}

.premium-select :deep(.v-field) {
  border-radius: 12px !important;
  background: white !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05) !important;
  border: 1px solid #e2e8f0 !important;
}

.premium-date-field {
  width: 135px;
}

.premium-date-field :deep(.v-field) {
  border-radius: 12px !important;
  background: white !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05) !important;
  border: 1px solid #e2e8f0 !important;
}

.refresh-trigger {
  border-radius: 12px !important;
  box-shadow: 0 2px 8px rgba(16, 185, 129, 0.2);
}

.cycle-monitor .m-val {
  font-size: 1.1rem;
  font-weight: 900;
  color: #1e293b;
  display: flex;
  align-items: center;
}

.cycle-monitor .m-label {
  font-size: 0.7rem;
  font-weight: 800;
  color: #94a3b8;
  text-transform: uppercase;
  margin-top: 2px;
}

.nexus-timer {
  background: #1e293b;
  color: white;
  padding: 12px 32px;
  border-radius: 24px;
  text-align: right;
  box-shadow: 0 10px 20px -10px rgba(15, 23, 42, 0.2);
}

.t-clock {
  font-size: 1.2rem;
  font-weight: 900;
  letter-spacing: 1px;
  color: #10b981;
}

.t-date {
  font-size: 0.7rem;
  font-weight: 700;
  opacity: 0.5;
}

/* Panel Title Pro Design */
.panel-header-pro {
  position: relative;
  z-index: 5;
}

.title-accent {
  width: 5px;
  height: 44px;
  border-radius: 99px;
}

.title-accent.blue {
  background: linear-gradient(to bottom, #3b82f6, #60a5fa);
}

.title-accent.indigo {
  background: linear-gradient(to bottom, #6366f1, #818cf8);
}

.title-accent.emerald {
  background: linear-gradient(to bottom, #10b981, #34d399);
}

.title-accent.rose {
  background: linear-gradient(to bottom, #f43f5e, #fb7185);
}

/* Donut Pro Visuals */
.donut-nexus-pro {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 300px;
}

.donut-center-info-pro {
  position: absolute;
  text-align: center;
  pointer-events: none;
}

.donut-center-info-pro .total {
  font-size: 3rem;
  font-weight: 900;
  color: #1e293b;
  display: block;
  line-height: 0.9;
}

.donut-center-info-pro .sub {
  font-size: 0.85rem;
  font-weight: 800;
  color: #94a3b8;
  text-transform: uppercase;
  margin-top: 8px;
  display: block;
}

.donut-legend-pro {
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.leg-card {
  background: #fcfdfe;
  border: 1.5px solid #f1f5f9;
  border-radius: 20px;
  transition: all 0.3s ease;
}

.leg-card:hover {
  transform: translateX(-8px);
  border-color: #cbd5e1;
  background: white;
}

.leg-card .indicator {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.leg-card .indicator.emerald {
  background: #10b981;
  box-shadow: 0 0 10px rgba(16, 185, 129, 0.4);
}

.leg-card .indicator.slate {
  background: #94a3b8;
}

.leg-card .name {
  font-size: 0.95rem;
  font-weight: 900;
  color: #475569;
}

.leg-card .val {
  font-size: 1.25rem;
  font-weight: 900;
  color: #1e293b;
}

/* Alert Matrix Feed Pro */
.status-radar-pro {
  width: 44px;
  height: 44px;
  background: linear-gradient(135deg, #ef4444, #dc2626);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  box-shadow: 0 8px 20px -5px rgba(239, 68, 68, 0.4);
}

.matrix-item-pro {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  border-radius: 18px;
  background: white;
  border: 1px solid #f1f5f9;
  margin-bottom: 12px;
  /* transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); */
}

.matrix-item-pro:hover {
  transform: translateX(-4px);
  border-color: #e2e8f0;
  box-shadow: 0 4px 20px -10px rgba(0, 0, 0, 0.1);
}

.item-icon-pro {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.warning .item-icon-pro {
  background: #fffbeb;
  color: #f59e0b;
}

.info .item-icon-pro {
  background: #f0f9ff;
  color: #3b82f6;
}

.item-details-pro .message {
  font-size: 0.9rem;
  font-weight: 700;
  color: #334155;
  line-height: 1.4;
}

.item-details-pro .timestamp {
  font-size: 0.7rem;
  font-weight: 600;
  color: #94a3b8;
  margin-top: 2px;
}

.empty-nexus-pro .empty-icon-shell {
  width: 100px;
  height: 100px;
  background: #f8fafc;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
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

.accent-line {
  width: 6px;
  height: 32px;
  border-radius: 99px;
}

.accent-line.emerald {
  background: #10b981;
  box-shadow: none;
}

.accent-line.amber {
  background: #f59e0b;
  box-shadow: none;
}

.pro-toggle {
  background: #f1f5f9 !important;
  border-radius: 12px !important;
  padding: 3px !important;
  border: 1px solid #e2e8f0;
}

.pro-toggle .v-btn {
  border-radius: 10px !important;
  font-weight: 900 !important;
}

/* KPI Grid */
.kpi-mini-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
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

.kpi-micro-box .label {
  font-size: 0.85rem;
  font-weight: 800;
  color: #64748b;
}

.kpi-micro-box .val {
  font-size: 1.1rem;
  font-weight: 900;
  color: #0f172a;
}

.indicator-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

/* Donut & Legend */
.donut-nexus {
  position: relative;
  width: 280px;
}

.donut-center-info {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  pointer-events: none;
}

.donut-center-info .total {
  font-size: 2.5rem;
  font-weight: 900;
  color: #0f172a;
  display: block;
  line-height: 1;
}

.donut-center-info .sub {
  font-size: 0.8rem;
  font-weight: 900;
  color: #94a3b8;
  text-transform: uppercase;
}

.leg-item .name {
  font-size: 0.85rem;
  font-weight: 900;
  color: #475569;
}

.leg-item .val {
  font-size: 0.95rem;
}

/* Alert Feed */
.status-indicator-pro {
  width: 34px;
  height: 34px;
  background: #ef4444;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.ripple {
  position: absolute;
  inset: 0;
  background: #ef4444;
  border-radius: 50%;
  animation: none;
  opacity: 0.2;
}

.feed-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 18px;
  border-radius: 24px;
  border: 1px solid #f8fafc;
  margin-bottom: 12px;
  transition: all 0.2s;
}

.feed-item:hover {
  transform: scale(1.02);
  background: #fcfdfe;
  box-shadow: none;
}

.item-icon {
  width: 44px;
  height: 44px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.warning .item-icon {
  background: #fffbeb;
  color: #d97706;
}

.info .item-icon {
  background: #f1f5f9;
  color: #475569;
}

.item-body .msg {
  font-size: 0.85rem;
  font-weight: 700;
  color: #334155;
  line-height: 1.4;
}

.item-body .meta {
  font-size: 0.7rem;
  font-weight: 800;
  color: #94a3b8;
}

/* Universal Dynamics */
[v-animate] {
  opacity: 0;
}

[data-is-loaded="true"] [v-animate^="fade-up"] {
  /* animation: sUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards; */
}

[data-is-loaded="true"] [v-animate="fade-down"] {
  /* animation: sDown 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards; */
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

[v-animate="fade-up-delay"] {
  animation-delay: 0.3s;
}

[v-animate="fade-up-delay-1"] {
  animation-delay: 0.35s;
}

[v-animate="fade-up-delay-2"] {
  animation-delay: 0.4s;
}

[v-animate="fade-up-delay-3"] {
  animation-delay: 0.45s;
}

.text-tiny {
  font-size: 10px;
}

@media (max-width: 1264px) {
  .academic-elite-dashboard {
    padding: 24px;
  }

  .card-mid .value {
    font-size: 2.4rem;
  }
}

@media (max-width: 960px) {
  .executive-header {
    margin-bottom: 24px !important;
  }

  .header-inner {
    flex-direction: column !important;
    align-items: stretch !important;
    gap: 24px !important;
    padding: 24px !important;
  }

  .branding-official {
    justify-content: center;
    text-align: center;
    flex-direction: column;
  }

  .header-title {
    font-size: 1.5rem !important;
    text-align: center;
  }

  .official-command-dock {
    width: 100%;
    justify-content: center;
    flex-wrap: wrap;
    padding: 12px !important;
  }

  .dock-select-official {
    width: 100%;
  }

  .card-mid .value {
    font-size: 2rem;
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

  .header-subtitle {
    flex-direction: column;
    gap: 4px !important;
  }

  .official-command-dock {
    flex-direction: column;
    padding: 16px !important;
    gap: 12px !important;
  }

  .dock-label,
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

  .dock-date-input :deep(.v-field) {
    padding: 0 8px !important;
  }

  .dock-action-btn {
    margin-top: 4px;
    height: 48px !important;
    /* Larger touch target for mobile */
  }

  /* Stats Cards */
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

  .card-mid .value {
    font-size: 1.8rem;
  }

  /* Core Panels */
  .intelligence-glass {
    border-radius: 20px;
  }

  .panel-header,
  .panel-header-pro {
    padding: 20px 16px 0 !important;
  }

  /* Charts Adjustments */
  .donut-chart-wrapper,
  .radial-chart-wrapper {
    min-width: 100%;
    margin-bottom: 24px;
  }

  .subjects-legend,
  .schedules-stats {
    width: 100%;
    padding: 0 16px 16px !important;
  }

  .matrix-item-pro {
    padding: 14px;
    gap: 12px;
  }

  .item-icon-pro {
    width: 44px;
    height: 44px;
  }

  .ga-10,
  .ga-8,
  .ga-6 {
    gap: 16px !important;
  }

  .mb-12,
  .mb-10 {
    margin-bottom: 24px !important;
  }
}

/* Extra Small Devices */
@media (max-width: 400px) {
  .brand-metadata h1 {
    font-size: 1.1rem !important;
  }

  .card-mid .value {
    font-size: 1.6rem;
  }

  .filter-group.date-range {
    grid-template-columns: 1fr;
    justify-items: center;
  }
}

/* Ultra-Premium Chart Tooltip (Nexus-Style) */
.pro-chart-tooltip {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 14px;
  padding: 12px 18px;
  box-shadow: 0 12px 30px -8px rgba(0, 0, 0, 0.12);
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 150px;
  z-index: 1000;
}

.pro-chart-tooltip .label {
  font-size: 0.7rem;
  font-weight: 800;
  color: #94a3b8;
  text-transform: uppercase;
  letter-spacing: 0.8px;
}

.pro-chart-tooltip .value {
  font-size: 1.35rem;
  font-weight: 900;
  color: #0f172a;
  font-family: "Plus Jakarta Sans", sans-serif;
  line-height: 1;
}

.pro-chart-tooltip .value small {
  font-size: 0.8rem;
  font-weight: 700;
  color: #64748b;
  margin-right: 2px;
}

/* === Professional Donut Chart Wrapper === */
.donut-chart-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 280px;
}

.donut-center-label {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: none;
  /* Hidden since we use ApexCharts internal labels */
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.donut-center-label .total-value {
  font-size: 2rem;
  font-weight: 900;
  color: #1e293b;
  line-height: 1;
}

.donut-center-label .total-label {
  font-size: 0.85rem;
  font-weight: 700;
  color: #64748b;
  margin-top: 4px;
}

/* === Subjects Legend === */
.subjects-legend {
  min-width: 220px;
}

.legend-item {
  background: white;
  border-radius: 14px;
  border: 1px solid #f1f5f9;
  transition: all 0.3s ease;
  padding: 12px 16px !important;
}

.legend-item:hover {
  border-color: #e2e8f0;
  box-shadow: 0 4px 12px -4px rgba(0, 0, 0, 0.08);
  transform: translateX(-4px);
}

.legend-dot {
  width: 12px;
  height: 12px;
  border-radius: 4px;
}

.legend-label {
  font-size: 0.85rem;
  font-weight: 700;
  color: #64748b;
}

.legend-value {
  font-size: 1.1rem;
  font-weight: 900;
  color: #1e293b;
}

.legend-percent {
  font-size: 0.75rem;
  font-weight: 800;
  background: #f1f5f9;
  padding: 2px 8px;
  border-radius: 6px;
  color: #64748b;
}

/* === Schedules Stats Cards === */
.stat-card {
  background: white;
  border-radius: 14px;
  border: 1px solid #f1f5f9;
  transition: all 0.3s ease;
  padding: 16px !important;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 16px -4px rgba(0, 0, 0, 0.06);
}

.success-card {
  border-right: 4px solid #10b981;
}

.danger-card {
  border-right: 4px solid #f43f5e;
}

.total-card {
  border-right: 4px solid #6366f1;
}

.stat-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 900;
}

.success-text {
  color: #10b981;
}

.danger-text {
  color: #ef4444;
}

.total-text {
  color: #6366f1;
}

/* === Responsive Adjustments for New Charts === */
@media (max-width: 960px) {
  .donut-chart-wrapper,
  .radial-chart-wrapper {
    min-width: 220px;
  }

  .subjects-legend,
  .schedules-stats {
    width: 100%;
    min-width: unset;
  }

  .stat-value {
    font-size: 1.5rem;
  }
}

@media (max-width: 600px) {
  .donut-chart-wrapper,
  .radial-chart-wrapper {
    min-width: 200px;
  }

  .legend-item {
    padding: 10px !important;
  }

  .stat-card {
    padding: 12px !important;
  }

  .stat-icon {
    width: 36px;
    height: 36px;
  }

  .stat-value {
    font-size: 1.3rem;
  }
}

/* === Dark Mode Support === */
.theme-dark {
  background: #0f172a !important;
}

.theme-dark .official-glass-card,
.theme-dark .architecture-card,
.theme-dark .intelligence-glass,
.theme-dark .legend-item,
.theme-dark .stat-card,
.theme-dark .kpi-micro-box,
.theme-dark .matrix-item-pro {
  background: #1e293b !important;
  border-color: rgba(255, 255, 255, 0.05) !important;
  box-shadow: 0 10px 30px -15px rgba(0, 0, 0, 0.5) !important;
}

.theme-dark .header-title,
.theme-dark .text-slate-900,
.theme-dark .text-slate-800,
.theme-dark .value,
.theme-dark .stat-value,
.theme-dark .legend-value,
.theme-dark .item-details-pro .message,
.theme-dark .stat-label {
  color: #f8fafc !important;
}

.theme-dark .text-slate-400,
.theme-dark .text-slate-500,
.theme-dark .subject,
.theme-dark .desc,
.theme-dark .legend-label,
.theme-dark .stat-desc,
.theme-dark .item-details-pro .timestamp,
.theme-dark .label {
  color: #94a3b8 !important;
}

/* Fix Icon Backdrops (Portals) for Dark Mode */
.theme-dark .indigo-theme .icon-portal {
  background: rgba(99, 102, 241, 0.15) !important;
  color: #818cf8 !important;
}

.theme-dark .emerald-theme .icon-portal {
  background: rgba(16, 185, 129, 0.15) !important;
  color: #34d399 !important;
}

.theme-dark .amber-theme .icon-portal {
  background: rgba(245, 158, 11, 0.15) !important;
  color: #fbbf24 !important;
}

.theme-dark .rose-theme .icon-portal {
  background: rgba(244, 63, 94, 0.15) !important;
  color: #fb7185 !important;
}

/* Trend Tags and Perc-Chips */
.theme-dark .trend-tag.up {
  background: rgba(16, 185, 129, 0.15) !important;
  color: #34d399 !important;
}

.theme-dark .trend-tag.stable {
  background: rgba(148, 163, 184, 0.1) !important;
  color: #94a3b8 !important;
}

.theme-dark .perc-chip {
  background: rgba(255, 255, 255, 0.05) !important;
}

.theme-dark .success-text {
  color: #34d399 !important;
}

.theme-dark .danger-text {
  color: #fb7185 !important;
}

.theme-dark .total-text {
  color: #818cf8 !important;
}

.theme-dark .official-command-dock {
  background: rgba(30, 41, 59, 0.8) !important;
  border-color: rgba(255, 255, 255, 0.1) !important;
}

.theme-dark .dock-date-input :deep(.v-field),
.theme-dark .dock-select-official :deep(.v-field) {
  background: #334155 !important;
}

.theme-dark .pro-toggle {
  background: #334155 !important;
  border-color: #475569 !important;
}

.theme-dark .pro-toggle .v-btn {
  color: #94a3b8 !important;
}

.theme-dark .pro-toggle .v-btn--active {
  background: #475569 !important;
  color: white !important;
}

.theme-dark .atmosphere {
  background: radial-gradient(
      circle at 50% 0%,
      rgba(15, 23, 42, 1) 0%,
      transparent 80%
    ),
    radial-gradient(
      circle at 0% 0%,
      rgba(99, 102, 241, 0.1) 0%,
      transparent 40%
    ),
    radial-gradient(
      circle at 100% 0%,
      rgba(16, 185, 129, 0.1) 0%,
      transparent 40%
    );
}

.theme-dark .grid-texture {
  opacity: 0.15;
}

.theme-dark .legend-percent {
  background: #334155 !important;
  color: #cbd5e1 !important;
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

.theme-dark .indigo-darken-3,
.theme-dark .v-btn.indigo-darken-3,
.theme-dark .v-btn.bg-indigo {
  background-color: #4f46e5 !important;
}
</style>
