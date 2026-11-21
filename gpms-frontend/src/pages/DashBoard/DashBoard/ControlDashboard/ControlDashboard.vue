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
        <!-- Official Institutional Header (Synced with Academic Dashboard) -->
        <header class="executive-header mb-10 mb-md-15" v-animate="'fade-down'">
          <div class="official-glass-card">
            <div
              class="header-inner d-flex flex-column flex-lg-row align-center justify-space-between pa-4 pa-md-6 ga-6"
            >
              <!-- Left: Institutional Branding -->
              <div class="branding-official d-flex align-center ga-5">
                <div class="brand-monogram">
                  <div class="monogram-frame">
                    <v-icon color="indigo-darken-3" size="30"
                      >mdi-monitor-eye</v-icon
                    >
                  </div>
                  <div class="frame-edge"></div>
                </div>
                <div class="title-block">
                  <h1 class="header-title tracking-tight text-slate-900 mb-0">
                    لوحة تحكم الكنترول والرصد
                  </h1>
                </div>
              </div>

              <!-- Right: Professional Tools & Command Dock -->
              <div class="tools-official w-100 w-lg-auto">
                <div
                  class="official-command-dock d-flex flex-wrap align-center justify-center justify-lg-start ga-2 pa-2"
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

                  <div class="dock-separator d-none d-sm-block"></div>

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
                    <v-icon
                      color="slate-lighten-4"
                      size="14"
                      class="d-none d-sm-block"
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
                    class="dock-action-btn flex-grow-1 flex-sm-grow-0"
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
              v-animate="'fade-up-' + (i % 4)"
            >
              <div class="card-background">
                <div class="mesh"></div>
                <div
                  class="glow"
                  :style="{ '--card-accent': card.color }"
                ></div>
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
                    class="footer-meta d-flex justify-space-between align-center mb-3"
                  >
                    <span class="desc text-truncate">{{ card.desc }}</span>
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
          <!-- Grade Distribution (Main Chart) -->
          <v-col cols="12" lg="8">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div
                class="panel-header d-flex justify-space-between align-center pa-10 pb-0"
              >
                <div class="d-flex align-center ga-4">
                  <div class="accent-line indigo"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      توزيع التقديرات المكتملة
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      تحليل إحصائي وشامل لنتائج الطلاب النهائية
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
                  :key="`estimates-chart-${visualMode}-${charts.estimate_distribution?.values?.join(
                    ','
                  )}`"
                  :type="visualMode"
                  height="400"
                  :options="chartOptions.estimates"
                  :series="series.estimates"
                >
                </apexchart>
              </div>
            </div>
          </v-col>

          <!-- KPI Performance -->
          <v-col cols="12" lg="4">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay'">
              <div class="panel-header pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="accent-line amber"></div>
                  <div>
                    <h3 class="text-h6 font-weight-black text-slate-800">
                      مؤشرات الجودة (KPIs)
                    </h3>
                    <p class="text-caption text-slate-400 font-weight-bold">
                      قياس كفاءة الرصد ودقة الكنترول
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
                      <span class="label text-truncate">{{ kpi?.name }}</span>
                      <div class="d-flex align-baseline ga-2">
                        <span class="val"
                          >{{ kpi?.value }}{{ kpi?.unit || "%" }}</span
                        >
                        <span
                          class="text-caption text-slate-400 font-weight-medium"
                          v-if="kpi?.target"
                        >
                          (الهدف: {{ kpi?.target }}{{ kpi?.unit || "%" }})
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
                          '#f43f5e',
                        ][i % 4],
                      }"
                    ></div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- Global Analysis Matrix - Row 1 (6 columns each like Academy) -->
        <v-row class="mb-10 g-10">
          <!-- Result Status spectrum -->
          <v-col cols="12" md="6">
            <div class="intelligence-glass h-100" v-animate="'fade-up'">
              <div class="panel-header-pro pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="title-accent rose"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800">
                      طيف نتائج الطلاب
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      رؤية تحليلية لمستويات النجاح والرسوب
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6">
                <div class="d-flex flex-column flex-md-row align-center ga-6">
                  <div class="polar-chart-wrapper">
                    <apexchart
                      v-if="isLoaded"
                      type="polarArea"
                      height="280"
                      width="280"
                      :options="chartOptions.resultsByStatus"
                      :series="series.resultsByStatus"
                    >
                    </apexchart>
                  </div>
                  <div class="results-legend flex-grow-1">
                    <div
                      v-for="(label, idx) in charts.results_by_status?.labels"
                      :key="idx"
                      class="legend-item d-flex align-center justify-space-between pa-4 mb-3"
                    >
                      <div class="d-flex align-center ga-3">
                        <div
                          class="legend-dot"
                          :style="{
                            background: ['#10b981', '#f43f5e', '#94a3b8'][idx],
                          }"
                        ></div>
                        <span class="legend-label">{{ label }}</span>
                      </div>
                      <span class="legend-value font-weight-black">{{
                        charts.results_by_status.values[idx]?.toLocaleString()
                      }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>

          <!-- Pass/Fail Efficiency -->
          <v-col cols="12" md="6">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-1'">
              <div class="panel-header-pro pa-10 pb-0">
                <div class="d-flex align-center ga-4">
                  <div class="title-accent blue"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800">
                      معدل التحصيل والفاعلية
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      نسبة النجاح العامة مقابل الرسوب
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6">
                <div class="d-flex flex-column flex-md-row align-center ga-6">
                  <div class="donut-chart-wrapper">
                    <apexchart
                      v-if="isLoaded"
                      type="donut"
                      height="280"
                      width="280"
                      :options="chartOptions.passFailRatio"
                      :series="series.passFailRatio"
                    >
                    </apexchart>
                    <div class="donut-center-label">
                      <span class="total-value">{{
                        (series.passFailRatio || [])
                          .reduce((a, b) => a + (parseFloat(b) || 0), 0)
                          .toLocaleString()
                      }}</span>
                      <span class="total-label">إجمالي السجلات</span>
                    </div>
                  </div>
                  <div class="passfail-stats flex-grow-1">
                    <div class="stat-mini-card success pa-4 mb-3">
                      <div class="label">إجمالي الناجحين</div>
                      <div class="val text-success">
                        {{
                          (
                            charts?.results_by_status?.values?.[0] || 0
                          ).toLocaleString()
                        }}
                      </div>
                    </div>
                    <div class="stat-mini-card danger pa-4">
                      <div class="label">إجمالي الراسبين</div>
                      <div class="val text-error">
                        {{
                          (
                            charts?.results_by_status?.values?.[1] || 0
                          ).toLocaleString()
                        }}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </v-col>
        </v-row>

        <!-- Row 2 of Matrix -->
        <v-row class="mb-10 g-10">
          <!-- Clearing Materials -->
          <v-col cols="12" md="6">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-2'">
              <div class="panel-header-pro pa-10 pb-0 text-slate-800">
                <div class="d-flex align-center ga-4">
                  <div class="title-accent emerald"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black">
                      إحصائيات المقاصات العلمية
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      رؤية لتدفق المواد المعادلة لطلاب الانتقال
                    </p>
                  </div>
                </div>
              </div>
              <div class="pa-6">
                <apexchart
                  v-if="isLoaded"
                  type="bar"
                  height="300"
                  :options="chartOptions.clearingMaterials"
                  :series="series.clearingMaterials"
                >
                </apexchart>
              </div>
            </div>
          </v-col>

          <!-- Alerts Nerve Center -->
          <v-col cols="12" md="6">
            <div class="intelligence-glass h-100" v-animate="'fade-up-delay-3'">
              <div
                class="panel-header-pro pa-10 pb-0 justify-space-between d-flex align-center"
              >
                <div class="d-flex align-center ga-4">
                  <div class="title-accent amber"></div>
                  <div>
                    <h4 class="text-h6 font-weight-black text-slate-800">
                      مركز التنبيهات الذكي
                    </h4>
                    <p class="text-caption text-slate-400 font-weight-black">
                      رصد لحظي للمعوقات والمهام المعلقة
                    </p>
                  </div>
                </div>
                <div class="status-radar-pro amber">
                  <v-icon color="white" size="22">mdi-shield-alert</v-icon>
                </div>
              </div>
              <div class="pa-6">
                <v-row align="center">
                  <v-col cols="12" sm="5">
                    <div class="radar-chart-wrapper">
                      <apexchart
                        v-if="isLoaded"
                        type="radar"
                        height="280"
                        :options="chartOptions.qualityRadar"
                        :series="series.qualityRadar"
                      >
                      </apexchart>
                    </div>
                  </v-col>
                  <v-col cols="12" sm="7">
                    <div
                      v-if="alerts.length > 0"
                      class="ga-3 d-flex flex-column"
                    >
                      <div
                        v-for="(alert, i) in alerts"
                        :key="i"
                        class="insight-item-pro pa-4"
                        :class="alert.type"
                      >
                        <div class="insight-icon">
                          <v-icon
                            size="18"
                            :color="
                              alert.type === 'warning'
                                ? 'amber-darken-3'
                                : 'blue-darken-3'
                            "
                          >
                            {{
                              alert.type === "warning"
                                ? "mdi-alert-octagram"
                                : "mdi-information-variant"
                            }}
                          </v-icon>
                        </div>
                        <div class="flex-grow-1">
                          <div class="insight-title text-truncate">
                            {{ alert.title }}
                          </div>
                          <div class="insight-msg text-truncate">
                            {{ alert.message }}
                          </div>
                        </div>
                        <div class="insight-meta" v-if="alert.count">
                          <v-chip
                            size="small"
                            :color="
                              alert.type === 'warning' ? 'amber' : 'indigo'
                            "
                            variant="tonal"
                            class="font-weight-black"
                          >
                            {{ alert.count }}
                          </v-chip>
                        </div>
                      </div>
                    </div>
                    <div
                      v-else
                      class="empty-alerts-pro d-flex flex-column align-center pa-8"
                    >
                      <v-icon color="slate-lighten-4" size="48"
                        >mdi-shield-check-outline</v-icon
                      >
                      <span
                        class="text-caption text-slate-400 font-weight-bold mt-2"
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
  name: "ControlEliteDashboard",
  components: {
    apexchart: VueApexCharts,
  },
  data() {
    return {
      isLoaded: false,
      loading: false,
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

      visualMode: "bar",
      statistics: {
        grades_entry: {
          total_subjects: 0,
          grades_entered: 0,
          grades_pending: 0,
          entry_percentage: 0,
        },
        total_records: 0,
        by_status: { passed: 0, failed: 0, absent: 0 },
        distribution: {
          excellent: 0,
          very_good: 0,
          good: 0,
          acceptable: 0,
          poor: 0,
        },
        clearing_materials: { total: 0, exempted: 0, cleared: 0, remaining: 0 },
        penalties: { total: 0, in_period: 0 },
      },
      charts: {
        results_by_status: { labels: [], values: [] },
        estimate_distribution: { labels: [], values: [] },
        grades_logs: { in_period: 0 },
        grades_entry_progress: { value: 0, max: 0, percentage: 0, status: "" },
        pass_fail_ratio: {
          name: "",
          value: 0,
          target: 0,
          status: "",
          unit: "",
        },
      },
      kpis: [],
      alerts: [],
    };
  },
  async mounted() {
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
      const stats = this.statistics;
      return [
        {
          label: "إدخال الدرجات",
          value: stats?.grades_entry?.grades_entered || 0,
          unit: "مادة",
          icon: "mdi-file-edit-outline",
          theme: "indigo-theme",
          trend: 0,
          progress: Math.round(stats.grades_entry?.entry_percentage || 0),
          color: "#6366f1",
          desc: `بانتظار الرصد: ${
            stats.grades_entry?.grades_pending || 0
          } مادة`,
        },
        {
          label: "سجلات النتائج",
          value: stats?.results?.total_records || 0,
          unit: "سجل",
          icon: "mdi-chart-box-outline",
          theme: "emerald-theme",
          trend: 0,
          progress: Math.round(
            ((stats?.results?.passed || 0) / (stats?.results?.total_records || 1)) * 100
          ),
          color: "#10b981",
          desc: `إجمالي الطلاب الناجحين: ${stats?.results?.passed || 0}`,
        },
        {
          label: "تقدير ممتاز",
          value: stats?.estimates?.excellent || 0,
          unit: "طالب",
          icon: "mdi-medal-outline",
          theme: "amber-theme",
          trend: 0,
          progress: Math.round(
            ((stats.estimates?.excellent || 0) /
              (stats?.results?.total_records || 1)) *
              100
          ),
          color: "#f59e0b",
          desc: `تفوق أكاديمي مرتفع`,
        },
        {
          label: "المقاصات العلمية",
          value: stats.clearing_materials?.total || 0,
          unit: "مقاصة",
          icon: "mdi-swap-horizontal",
          theme: "rose-theme",
          trend: 0,
          progress: Math.round(
            ((stats.clearing_materials?.cleared || 0) /
              (stats.clearing_materials?.total || 1)) *
              100
          ),
          color: "#f43f5e",
          desc: `المكتملة بنجاح: ${stats.clearing_materials?.cleared || 0}`,
        },
      ];
    },
    series() {
      return {
        estimates: [
          {
            name: "عدد الطلاب",
            data: this.charts.estimate_distribution?.values || [],
          },
        ],
        kpiRadial: this.kpis?.map((k) => parseFloat(k.value) || 0) || [],
        resultsByStatus: this.charts.results_by_status?.values || [],
        clearingMaterials: [
          {
            name: "عدد المواد",
            data: [
              this.statistics.clearing_materials?.exempted || 0,
              this.statistics.clearing_materials?.cleared || 0,
              this.statistics.clearing_materials?.remaining || 0,
            ],
          },
        ],
        passFailRatio: this.charts.results_by_status?.values?.slice(0, 2) || [],
        qualityRadar: [
          {
            name: "دقة البيانات",
            data: this.kpis?.map((k) => parseFloat(k.value) || 0) || [],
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
            speed: 800,
            animateGradually: { enabled: true, delay: 150 },
            dynamicAnimation: { enabled: true, speed: 350 },
          },
          dropShadow: { enabled: false },
        },
        grid: {
          show: true,
          borderColor: isDark ? "rgba(255,255,255,0.05)" : "#f1f5f9",
          strokeDashArray: 4,
        },
        legend: {
          position: "bottom",
          fontFamily: "Noto Sans Arabic",
          labels: { colors: isDark ? "#94a3b8" : "#64748b" },
          markers: { radius: 12 },
        },
        tooltip: {
          theme: isDark ? "dark" : "light",
          custom: function ({ series, seriesIndex, dataPointIndex, w }) {
            const val = series[seriesIndex][dataPointIndex];
            const label = w.globals.labels[dataPointIndex];
            return `
                            <div class="pro-chart-tooltip">
                                <span class="label">${label}</span>
                                <span class="value">${val.toLocaleString()}<small>طالب</small></span>
                            </div>
                        `;
          },
          style: { fontSize: "12px", fontFamily: "Noto Sans Arabic" },
        },
      };

      return {
        estimates: {
          ...sharedConfig,
          colors: ["#6366f1", "#3b82f6", "#10b981", "#f59e0b", "#f43f5e"],
          plotOptions: {
            bar: {
              borderRadius: 8,
              columnWidth: "50%",
              distributed: true,
              dataLabels: { position: "top" },
            },
          },
          stroke: {
            show: true,
            width: 4,
            curve: "smooth",
            colors: isDark ? ["#1e293b"] : ["#ffffff"],
          },
          fill: {
            type: "solid",
            opacity: 1,
          },
          xaxis: {
            categories: this.charts.estimate_distribution?.labels || [],
            labels: {
              style: {
                colors: isDark ? "#94a3b8" : "#64748b",
                fontWeight: 700,
              },
            },
            axisBorder: { show: false },
            axisTicks: { show: false },
          },
          yaxis: {
            labels: {
              style: { colors: isDark ? "#94a3b8" : "#64748b" },
              formatter: (v) => v.toLocaleString(),
            },
          },
          dataLabels: {
            enabled: true,
            offsetY: -30,
            style: {
              fontWeight: 900,
              fontSize: "11px",
              colors: [isDark ? "#f8fafc" : "#1e293b"],
            },
            background: {
              enabled: true,
              foreColor: isDark ? "#1e293b" : "#fff",
              borderRadius: 10,
              padding: 6,
              opacity: 1,
              borderWidth: 0,
            },
          },
          markers: {
            size: 6,
            strokeWidth: 3,
            hover: { size: 8 },
          },
          stroke: { show: true, width: 2, colors: ["transparent"] },
        },
        kpiRadial: {
          ...sharedConfig,
          labels: this.kpis?.map((k) => k.name) || [],
          colors: ["#10b981", "#3b82f6", "#f59e0b"],
          plotOptions: {
            radialBar: {
              hollow: { size: "52%" },
              track: {
                background: isDark ? "rgba(255,255,255,0.05)" : "#f1f5f9",
                margin: 10,
                strokeWidth: "97%",
              },
              dataLabels: {
                name: {
                  fontSize: "14px",
                  fontWeight: 800,
                  color: isDark ? "#94a3b8" : "#64748b",
                  offsetY: -10,
                },
                value: {
                  fontSize: "24px",
                  fontWeight: 900,
                  color: isDark ? "#f8fafc" : "#1e293b",
                  offsetY: 6,
                  formatter: (v) => v + "%",
                },
                total: {
                  show: true,
                  label: "التحصيل",
                  color: isDark ? "#94a3b8" : "#64748b",
                  formatter: () => {
                    const avg =
                      this.kpis.reduce((a, b) => a + parseFloat(b.value), 0) /
                      (this.kpis.length || 1);
                    return Math.round(avg) + "%";
                  },
                },
              },
            },
          },
          stroke: { lineCap: "round", width: 8 },
          fill: {
            type: "solid",
            opacity: 1,
          },
        },
        resultsByStatus: {
          ...sharedConfig,
          labels: this.charts.results_by_status?.labels || [],
          colors: ["#10b981", "#f43f5e", "#64748b"],
          stroke: { width: 4, colors: [isDark ? "#1e293b" : "#fff"] },
          fill: {
            type: "solid",
            opacity: 0.9,
          },
          plotOptions: {
            polarArea: {
              rings: {
                strokeWidth: 1,
                strokeColor: isDark ? "rgba(255,255,255,0.05)" : "#f1f5f9",
              },
              spokes: {
                strokeWidth: 1,
                strokeColor: isDark ? "rgba(255,255,255,0.05)" : "#f1f5f9",
              },
            },
          },
          yaxis: { show: false },
        },
        clearingMaterials: {
          ...sharedConfig,
          colors: ["#10b981", "#3b82f6", "#f59e0b"],
          plotOptions: {
            bar: {
              horizontal: true,
              borderRadius: 6,
              barHeight: "40%",
              distributed: true,
              dataLabels: { position: "right" },
            },
          },
          tooltip: {
            ...sharedConfig.tooltip,
            custom: function ({ series, seriesIndex, dataPointIndex, w }) {
              const val = series[seriesIndex][dataPointIndex];
              const label = w.globals.labels[dataPointIndex];
              return `
                                <div class="pro-chart-tooltip">
                                    <span class="label">${label}</span>
                                    <span class="value">${val.toLocaleString()}<small>مادة</small></span>
                                </div>
                            `;
            },
          },
          fill: {
            type: "gradient",
            gradient: {
              shade: "light",
              type: "horizontal",
              shadeIntensity: 0.25,
              gradientToColors: undefined,
              inverseColors: true,
              opacityFrom: 0.85,
              opacityTo: 1,
              stops: [50, 0, 100],
            },
          },
          xaxis: {
            categories: ["إعفاء تم", "معادلة تمت", "متبقي معلق"],
            labels: {
              style: {
                colors: isDark ? "#94a3b8" : "#64748b",
                fontWeight: 700,
              },
              formatter: (v) => v.toLocaleString(),
            },
            axisBorder: { show: false },
            axisTicks: { show: false },
          },
          yaxis: {
            labels: {
              style: {
                colors: isDark ? "#f8fafc" : "#1e293b",
                fontWeight: 800,
                fontSize: "12px",
              },
            },
          },
          dataLabels: {
            enabled: true,
            textAnchor: "start",
            offsetX: 12,
            style: {
              fontWeight: 900,
              colors: [isDark ? "#f8fafc" : "#1e293b"],
              fontSize: "11px",
            },
            background: {
              enabled: true,
              foreColor: isDark ? "#1e293b" : "#fff",
              borderRadius: 6,
              padding: 4,
              opacity: 1,
              borderWidth: 0,
            },
            formatter: (v) => v.toLocaleString(),
          },
          grid: {
            ...sharedConfig.grid,
            xaxis: { lines: { show: true } },
            yaxis: { lines: { show: false } },
          },
        },
        qualityRadar: {
          ...sharedConfig,
          chart: {
            ...sharedConfig.chart,
            dropShadow: {
              enabled: true,
              blur: 8,
              left: 1,
              top: 1,
              opacity: 0.1,
            },
          },
          colors: ["#f59e0b"],
          stroke: { width: 3, curve: "smooth" },
          fill: { opacity: 0.2 },
          markers: { size: 4, strokeWidth: 2, hover: { size: 6 } },
          xaxis: {
            categories: this.kpis?.map((k) => k.name) || [],
            labels: {
              style: {
                colors: isDark ? "#94a3b8" : "#64748b",
                fontSize: "10px",
                fontWeight: 700,
              },
            },
          },
          yaxis: { show: false },
          plotOptions: {
            radar: {
              polygons: {
                strokeColors: isDark ? "rgba(255,255,255,0.05)" : "#f1f5f9",
                connectorColors: isDark ? "rgba(255,255,255,0.05)" : "#f1f5f9",
                fill: {
                  colors: isDark
                    ? ["#1e293b", "#0f172a"]
                    : ["#f8fafc", "#ffffff"],
                },
              },
            },
          },
        },
        passFailRatio: {
          ...sharedConfig,
          labels: this.charts.pass_fail_ratio?.labels || [],
          colors: ["#10b981", "#f43f5e"],
          stroke: { width: 6, colors: [isDark ? "#1e293b" : "#fff"] },
          fill: {
            type: "solid",
            opacity: 1,
          },
          plotOptions: {
            pie: {
              donut: {
                size: "78%",
                labels: {
                  show: true,
                  name: {
                    show: true,
                    fontSize: "14px",
                    fontWeight: 700,
                    color: isDark ? "#94a3b8" : "#64748b",
                    offsetY: -10,
                  },
                  value: {
                    show: true,
                    fontSize: "28px",
                    fontWeight: 900,
                    color: isDark ? "#f8fafc" : "#1e293b",
                    offsetY: 10,
                    formatter: (v) => v.toLocaleString(),
                  },
                  total: { show: false },
                },
              },
            },
          },
        },
      };
    },
  },
  methods: {
    async fetchDashboardData() {
      this.loading = true;
      try {
        const response = await shared.api.get(
          "/system-management/dashboard/control/",
          {
            params: this.filters,
          }
        );
        const data = response.data.data;
        
          this.statistics = Object.assign({}, data.statistics);
          this.charts = Object.assign({}, data.charts);
          this.kpis = [...(data.kpis || [])];
          this.alerts = [...(data.alerts || [])];
 
      } catch (error) {
        console.error("Control Dashboard API Error:", error);
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>

<style scoped>
.academic-elite-dashboard {
  min-height: 100vh;
  padding: 32px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 50%, #e2e8f0 100%);
  font-family: "Noto Sans Arabic", sans-serif;
  position: relative;
  overflow-x: hidden;
}

.atmosphere {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 1;
}

.grid-texture {
  position: absolute;
  inset: 0;
  background-image: radial-gradient(#cbd5e1 0.8px, transparent 0.8px);
  background-size: 32px 32px;
  opacity: 0.15;
}

.scroll-container {
  position: relative;
  z-index: 10;
  max-width: 1750px;
  margin: 0 auto;
}

.dashboard-core {
  width: 100%;
  margin: 0 auto;
}

/* Header Styles */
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
  font-size: 1.75rem !important;
  font-weight: 900;
  color: #1e293b;
}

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
  color: #1e293b !important;
  font-weight: 800 !important;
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
}

.dock-action-btn {
  height: 44px !important;
  border-radius: 12px !important;
  text-transform: none !important;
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
    var(--card-accent) 0%,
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
  z-index: 5;
  padding: 32px;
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

.indigo-theme {
  --card-accent: #6366f1;
  color: #6366f1;
}

.indigo-theme .icon-portal {
  background: #eef2ff;
  color: #4f46e5;
}

.emerald-theme {
  --card-accent: #10b981;
  color: #10b981;
}

.emerald-theme .icon-portal {
  background: #ecfdf5;
  color: #10b981;
}

.amber-theme {
  --card-accent: #f59e0b;
  color: #f59e0b;
}

.amber-theme .icon-portal {
  background: #fffbeb;
  color: #f59e0b;
}

.rose-theme {
  --card-accent: #f43f5e;
  color: #f43f5e;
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

/* Intelligence Glass Blocks */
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

.accent-line.indigo {
  background: #6366f1;
}

.accent-line.amber {
  background: #f59e0b;
}

.accent-line.emerald {
  background: #10b981;
}

.title-accent {
  width: 4px;
  height: 40px;
  border-radius: 99px;
}

.title-accent.blue {
  background: #3b82f6;
}

.title-accent.rose {
  background: #f43f5e;
}

.title-accent.amber {
  background: #f59e0b;
}

.title-accent.emerald {
  background: #10b981;
}

/* Sub-components like legends / mini-cards */
.legend-item {
  background: #f8fafc;
  border: 1px solid #f1f5f9;
  border-radius: 12px;
}

.legend-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.legend-label {
  font-size: 0.85rem;
  font-weight: 700;
  color: #64748b;
}

.donut-chart-wrapper {
  position: relative;
}

.donut-center-label {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  display: flex;
  flex-direction: column;
}

.donut-center-label .total-value {
  font-size: 1.5rem;
  font-weight: 900;
  color: #1e293b;
}

.donut-center-label .total-label {
  font-size: 0.7rem;
  color: #94a3b8;
  font-weight: 800;
}

.stat-mini-card {
  border-radius: 16px;
  border: 1px solid #f1f5f9;
}

.stat-mini-card.success {
  background: #ecfdf5;
}

.stat-mini-card.danger {
  background: #fff1f2;
}

.stat-mini-card .val {
  font-size: 1.2rem;
  font-weight: 900;
}

.stat-mini-card .label {
  font-size: 0.75rem;
  font-weight: 700;
  color: #64748b;
}

.kpi-micro-box {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  background: #f8fafc;
  border-radius: 20px;
  margin-bottom: 12px;
}

.kpi-micro-box .label {
  font-size: 0.8rem;
  font-weight: 800;
  color: #64748b;
}

.kpi-micro-box .val {
  font-size: 1rem;
  font-weight: 900;
  color: #1e293b;
}

.indicator-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

/* Alerts / Insights */
.insight-item-pro {
  display: flex;
  align-items: center;
  gap: 16px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px solid #f1f5f9;
  transition: all 0.3s ease;
}

.insight-item-pro:hover {
  transform: translateX(-4px);
  border-color: #cbd5e1;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03);
}

.insight-item-pro.warning {
  border-right: 4px solid #f59e0b;
}

.insight-item-pro.info {
  border-right: 4px solid #3b82f6;
}

.status-radar-pro {
  width: 48px;
  height: 48px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.status-radar-pro.amber {
  background: linear-gradient(135deg, #f59e0b, #fbbf24);
  box-shadow: 0 8px 16px -4px rgba(245, 158, 11, 0.4);
}

.status-radar-pro::after {
  content: "";
  position: absolute;
  inset: -6px;
  border-radius: 18px;
  border: 2px solid #f59e0b;
  opacity: 0.2;
}

.count-val {
  font-size: 0.8rem;
  font-weight: 900;
  color: #1e293b;
  background: #ffffff;
  padding: 2px 8px;
  border-radius: 6px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.insight-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  background: white;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
}

.insight-title {
  font-weight: 800;
  color: #1e293b;
  font-size: 0.9rem;
}

.insight-msg {
  font-size: 0.8rem;
  color: #64748b;
  font-weight: 700;
}

/* Animations */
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

/* --- Dark Mode --- */
.theme-dark {
  background: #0f172a !important;
}

.theme-dark .official-glass-card {
  background: rgba(30, 41, 59, 0.7);
  border-color: rgba(255, 255, 255, 0.08) !important;
}

.theme-dark .header-title,
.theme-dark .value,
.theme-dark .text-slate-800,
.theme-dark .val,
.theme-dark .total-value,
.theme-dark .insight-title {
  color: #f8fafc !important;
}

.theme-dark .architecture-card,
.theme-dark .intelligence-glass,
.theme-dark .kpi-micro-box,
.theme-dark .legend-item,
.theme-dark .stat-mini-card,
.theme-dark .insight-item-pro,
.theme-dark .insight-icon {
  background: #1e293b !important;
  border-color: rgba(255, 255, 255, 0.05) !important;
}

.theme-dark .subject,
.theme-dark .desc,
.theme-dark .text-slate-400,
.theme-dark .label,
.theme-dark .legend-label,
.theme-dark .insight-msg {
  color: #94a3b8 !important;
}

.theme-dark .official-command-dock {
  background: rgba(15, 23, 42, 0.6);
}

.theme-dark .dock-select-official :deep(.v-field),
.theme-dark .dock-date-input :deep(.v-field),
.theme-dark .monogram-frame {
  background: #334155 !important;
  color: #f8fafc !important;
}

.theme-dark .pro-linear-wrap {
  background: #334155 !important;
}

.theme-dark .legend-item {
  background: rgba(255, 255, 255, 0.03) !important;
}

/* Icon portals in dark mode */
.theme-dark .indigo-theme .icon-portal {
  background: rgba(99, 102, 241, 0.15);
  color: #818cf8;
}

.theme-dark .emerald-theme .icon-portal {
  background: rgba(16, 185, 129, 0.15);
  color: #34d399;
}

.theme-dark .amber-theme .icon-portal {
  background: rgba(245, 158, 11, 0.15);
  color: #fbbf24;
}

.theme-dark .trend-tag.stable {
  background: rgba(148, 163, 184, 0.1) !important;
  color: #94a3b8 !important;
}

.theme-dark .trend-tag.up {
  background: rgba(16, 185, 129, 0.15) !important;
  color: #34d399 !important;
}

.theme-dark .rose-theme .icon-portal {
  background: rgba(244, 63, 94, 0.15);
  color: #fb7185;
}

.theme-dark .pro-chart-tooltip {
  background: #1e293b !important;
  border-color: rgba(255, 255, 255, 0.1) !important;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5) !important;
}

.theme-dark .pro-chart-tooltip .value {
  color: #f8fafc !important;
}

.theme-dark .pro-chart-tooltip .value small {
  color: #94a3b8 !important;
}

.theme-dark .v-btn-toggle.pro-toggle {
  background: #334155 !important;
  border: 1px solid #475569 !important;
}

.theme-dark .pro-toggle .v-btn {
  color: #94a3b8 !important;
}

.theme-dark .pro-toggle .v-btn--active {
  background: #475569 !important;
  color: #ffffff !important;
}

.theme-dark .accent-line.indigo {
  background: #818cf8;
}

.theme-dark .accent-line.amber {
  background: #fbbf24;
}

.theme-dark .title-accent.rose {
  background: #fb7185;
}

.theme-dark .title-accent.blue {
  background: #60a5fa;
}

/* --- Responsive Optimizations (Synced with Academy) --- */
@media (max-width: 1264px) {
  .official-glass-card {
    margin: 0 16px;
  }
}

@media (max-width: 960px) {
  .header-inner {
    flex-direction: column !important;
    gap: 24px !important;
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

  .intelligence-glass {
    border-radius: 20px;
  }

  .panel-header {
    padding: 20px 16px 0 !important;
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

  .dock-action-btn {
    margin-top: 4px;
    height: 48px !important;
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

  .card-mid .value {
    font-size: 1.8rem;
  }

  .ga-8,
  .ga-6 {
    gap: 16px !important;
  }
}
</style>
