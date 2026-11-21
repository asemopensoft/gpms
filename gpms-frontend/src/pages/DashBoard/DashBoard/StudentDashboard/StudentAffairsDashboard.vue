<template>
    <div class="academic-elite-dashboard student-dashboard" :class="{ 'theme-dark': isDark }"
        :data-is-loaded="isLoaded">
        <div class="atmosphere">
            <div class="grid-texture"></div>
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
                                    <div class="monogram-frame student-brand">
                                        <v-icon color="indigo-darken-3" size="30">mdi-account-group-outline</v-icon>
                                    </div>
                                    <div class="frame-edge"></div>
                                </div>
                                <div class="title-block">
                                    <h1 class="header-title tracking-tight text-slate-900 mb-0">إدارة شؤون الطلاب
                                    </h1>
                                    <div class="d-flex align-center ga-2 mt-1">
                                        <span class="status-badge-official px-2 py-1">
                                            <v-icon size="12" class="ml-1">mdi-account-check</v-icon>
                                            {{ statistics.students?.total_enrolled?.toLocaleString() || 0 }} طالب مقيد
                                        </span>
                                    </div>
                                </div>
                            </div>

                            <!-- Right: Professional Tools & Command Dock -->
                            <div class="tools-official">
                                <div class="official-command-dock d-flex flex-wrap align-center ga-2 pa-2">

                                    <!-- Filter Select -->
                                    <div class="filter-item pl-2">
                                        <v-select v-model="filters.period" :items="periodOptions" variant="solo" flat
                                            density="compact" hide-details class="dock-select-official"
                                            @update:model-value="fetchDashboardData">
                                            <template v-slot:prepend-inner>
                                                <v-icon size="16" color="indigo">mdi-sort-variant</v-icon>
                                            </template>
                                        </v-select>
                                    </div>

                                    <div class="dock-separator"></div>

                                    <!-- Date Range -->
                                    <div class="date-dock-group d-flex align-center ga-2 px-2">
                                        <div class="date-input-wrap">
                                            <v-text-field v-model="filters.start_date" type="date" variant="solo" flat
                                                density="compact" hide-details class="dock-date-input"
                                                @change="fetchDashboardData"></v-text-field>
                                        </div>
                                        <v-icon color="slate-lighten-4" size="14">mdi-arrow-left-thin</v-icon>
                                        <div class="date-input-wrap">
                                            <v-text-field v-model="filters.end_date" type="date" variant="solo" flat
                                                density="compact" hide-details class="dock-date-input"
                                                @change="fetchDashboardData"></v-text-field>
                                        </div>
                                    </div>

                                    <!-- Action Button -->
                                    <v-btn class="dock-action-btn" variant="flat" color="primary"
                                        @click="fetchDashboardData" :loading="loading">
                                        <v-icon size="18" class="ml-2">mdi-sync</v-icon>
                                        <span class="font-weight-black">تحديث</span>
                                    </v-btn>
                                </div>
                            </div>

                        </div>
                    </div>
                </header>

                <!-- Architecture Matrix Stats -->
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
                                        <v-icon size="14">{{ card.trend > 0 ? 'mdi-trending-up' : 'mdi-check-decagram'
                                        }}</v-icon>
                                        <span>{{ card.trendLabel }}</span>
                                    </div>
                                </div>

                                <div class="card-mid mt-8">
                                    <span class="subject text-uppercase">{{ card.label }}</span>
                                    <div class="d-flex align-baseline ga-2 mt-2">
                                        <h2 class="value tracking-tighter">{{ card.value.toLocaleString() }}</h2>
                                        <span class="unit">{{ card.unit }}</span>
                                    </div>
                                </div>

                                <div class="card-footer mt-auto pt-6">
                                    <div class="footer-meta d-flex justify-space-between align-center mb-3">
                                        <span class="desc">{{ card.desc }}</span>
                                        <div class="perc-chip"
                                            :style="{ backgroundColor: card.color + '15', color: card.color }">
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

                <!-- Main Analysis Grid -->
                <v-row class="mb-12 g-8">
                    <!-- Registration Trend -->
                    <v-col cols="12" lg="8">
                        <div class="intelligence-glass h-100" v-animate="'fade-up'">
                            <div class="panel-header-pro pa-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="title-accent indigo"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">اتجاهات التسجيل ونمو الطلاب
                                        </h3>
                                        <p class="text-caption text-slate-400 font-weight-bold">تحليل التسجيلات خلال
                                            الفترة الزمنية المحددة</p>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-6 pb-12">
                                <apexchart v-if="isLoaded" :key="'regTrend' + isMobile" type="area"
                                    :height="mainChartHeight" :options="chartOptions.registrationTrend"
                                    :series="series.registrationTrend">
                                </apexchart>
                            </div>
                        </div>
                    </v-col>

                    <!-- Quality & KPI Radar -->
                    <v-col cols="12" lg="4">
                        <div class="intelligence-glass h-100" v-animate="'fade-up-delay'">
                            <div class="panel-header-pro pa-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="title-accent emerald"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">رادار الأداء الاستراتيجي
                                        </h3>
                                        <p class="text-caption text-slate-400 font-weight-bold">مؤشرات الجودة والفعالية
                                            الأكاديمية</p>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-6">
                                <apexchart v-if="isLoaded" :key="'polar' + isMobile" type="polarArea"
                                    :height="chartHeight" :options="chartOptions.qualityRadar"
                                    :series="series.qualityRadar">
                                </apexchart>
                            </div>
                        </div>
                    </v-col>
                </v-row>

                <!-- Distribution Matrix -->
                <v-row class="mb-12 g-10">
                    <!-- Students by College -->
                    <v-col cols="12" lg="7">
                        <div class="intelligence-glass h-100" v-animate="'fade-up'">
                            <div class="panel-header-pro pa-8 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="title-accent amber"></div>
                                    <div>
                                        <h4 class="text-subtitle-1 font-weight-black text-slate-800">توزيع الطلاب حسب
                                            الكليات</h4>
                                        <p class="text-tiny text-slate-400 font-weight-black">رسم بياني يوضح الكثافة
                                            الطلابية في الكليات</p>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-6">
                                <apexchart v-if="isLoaded" :key="'college' + isMobile" type="bar" :height="340"
                                    :options="chartOptions.studentsByCollege" :series="series.studentsByCollege">
                                </apexchart>
                            </div>
                        </div>
                    </v-col>

                    <!-- Gender & Study Types -->
                    <v-col cols="12" lg="5">
                        <div class="intelligence-glass h-100" v-animate="'fade-up-delay-2'">
                            <div class="panel-header-pro pa-8 pb-6 d-flex justify-space-between align-center">
                                <div class="d-flex align-center ga-4">
                                    <div class="title-accent rose"></div>
                                    <div>
                                        <h4 class="text-subtitle-1 font-weight-black text-slate-800">الخصائص السكانية
                                            ونوع الدراسة</h4>
                                    </div>
                                </div>
                                <v-btn-toggle v-model="distMode" mandatory density="compact" class="pro-toggle-mini">
                                    <v-btn value="gender">
                                        <v-icon size="18" :class="{ 'ml-2': !isMobile }">mdi-gender-male-female</v-icon>
                                        <span class="btn-label-text">السكانية</span>
                                    </v-btn>
                                    <v-btn value="study">
                                        <v-icon size="18" :class="{ 'ml-2': !isMobile }">mdi-book-education</v-icon>
                                        <span class="btn-label-text">نوع الدراسة</span>
                                    </v-btn>
                                </v-btn-toggle>
                            </div>
                            <div class="pa-4 pa-sm-6 pt-0">
                                <div v-show="distMode === 'gender'" class="dist-container">
                                    <div class="chart-wrapper-pro scale-in">
                                        <apexchart v-if="isLoaded" :key="'gender' + isMobile" type="donut" :height="280"
                                            :options="chartOptions.genderDistribution"
                                            :series="series.genderDistribution">
                                        </apexchart>
                                        <div class="chart-center-nexus">
                                            <span class="center-label">الإجمالي</span>
                                            <span class="center-value">{{ (statistics?.students?.total_enrolled ||
                                                0).toLocaleString()
                                                }}</span>
                                        </div>
                                    </div>

                                    <div class="simple-gender-stats mt-6">
                                        <div class="s-gender-item male">
                                            <v-icon color="blue" class="ml-2">mdi-gender-male</v-icon>
                                            <span class="lab">طلاب ذكور</span>
                                            <v-spacer></v-spacer>
                                            <span class="val">{{ (statistics?.demographics?.by_gender?.male ||
                                                0).toLocaleString()
                                                }}</span>
                                            <span class="perc">{{ statistics?.demographics?.male_percentage || 0
                                                }}%</span>
                                        </div>
                                        <div class="s-gender-item female mt-3">
                                            <v-icon color="pink" class="ml-2">mdi-gender-female</v-icon>
                                            <span class="lab">طالبات إناث</span>
                                            <v-spacer></v-spacer>
                                            <span class="val">{{ (statistics?.demographics?.by_gender?.female ||
                                                0).toLocaleString()
                                                }}</span>
                                            <span class="perc">{{ statistics?.demographics?.female_percentage || 0
                                                }}%</span>
                                        </div>
                                    </div>
                                </div>

                                <div v-show="distMode === 'study'" class="dist-container">
                                    <div class="chart-wrapper-pro scale-in">
                                        <apexchart v-if="isLoaded" :key="'study' + isMobile" type="radialBar"
                                            :height="320" :options="chartOptions.studyTypesDistribution"
                                            :series="series.studyTypesRadialSeries">
                                        </apexchart>
                                    </div>
                                    <div class="study-architecture mt-4">
                                        <div v-for="(val, key) in statistics?.academic_performance?.study_types"
                                            :key="key" class="study-v-item">
                                            <div class="item-meta">
                                                <div class="d-flex align-center ga-3">
                                                    <div class="type-icon-box" :class="key">
                                                        <v-icon size="16">{{ key === 'general' ? 'mdi-school' : key ===
                                                            'parallel' ?
                                                            'mdi-account-switch' : 'mdi-star-face' }}</v-icon>
                                                    </div>
                                                    <span class="type-name">{{ getStudyLabel(key) }}</span>
                                                </div>
                                                <span class="type-val">{{ val.toLocaleString() }} طالب</span>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </v-col>
                </v-row>

                <!-- Academic Performance Matrix -->
                <v-row class="mb-12 g-8">
                    <!-- Academic Estimates Distribution -->
                    <v-col cols="12" md="7">
                        <div class="intelligence-glass h-100" v-animate="'fade-up'">
                            <div class="panel-header-pro pa-8 pb-0 d-flex justify-space-between align-center">
                                <div class="d-flex align-center ga-4">
                                    <div class="title-accent violet"></div>
                                    <div>
                                        <h4 class="text-subtitle-1 font-weight-black text-slate-800">توزيع التقديرات
                                            المكتملة</h4>
                                        <p class="text-tiny text-slate-400 font-weight-black">تحليل مستويات الطلاب في
                                            الفصل الحالي</p>
                                    </div>
                                </div>
                                <div class="avg-gpa-badge">
                                    <span class="g-lab">المعدل العام</span>
                                    <span class="g-num">{{ statistics.academic_performance?.avg_gpa || 0 }}</span>
                                </div>
                            </div>
                            <div class="pa-6">
                                <apexchart v-if="isLoaded" :key="'estimates' + isMobile" type="bar" :height="320"
                                    :options="chartOptions.gpaDistribution" :series="series.gpaDistribution">
                                </apexchart>
                            </div>
                        </div>
                    </v-col>

                    <!-- Students by Academic Status -->
                    <v-col cols="12" md="5">
                        <div class="intelligence-glass h-100" v-animate="'fade-up-delay'">
                            <div class="panel-header-pro pa-8 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="title-accent sky"></div>
                                    <div>
                                        <h4 class="text-subtitle-1 font-weight-black text-slate-800">الحالة الأكاديمية
                                            للسجلات</h4>
                                        <p class="text-tiny text-slate-400 font-weight-black">تحليل تدفق الطلاب (منقول،
                                            معتمد، موقف)</p>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-6" id="status-chart-wrap">
                                <apexchart v-if="isLoaded" :key="'status' + isMobile" type="donut" :height="320"
                                    :options="chartOptions.studentsByStatus" :series="series.studentsByStatus">
                                </apexchart>
                            </div>
                        </div>
                    </v-col>
                </v-row>

                <!-- Alerts & KPI Nerve Center -->
                <v-row class="mb-10 g-6">
                    <!-- Smart Alerts Center -->
                    <v-col cols="12" md="4">
                        <div class="intelligence-glass h-100" v-animate="'fade-right'">
                            <div class="panel-header-pro pa-6 pb-4 d-flex align-center ga-3">
                                <div class="alert-icon-header">
                                    <v-icon size="22" color="white">mdi-bell-ring-outline</v-icon>
                                </div>
                                <div>
                                    <h4 class="text-subtitle-1 font-weight-black text-slate-800">مركز التنبيهات الذكي
                                    </h4>
                                    <p class="text-tiny text-slate-400 font-weight-bold">مراقبة المخاطر المحتملة</p>
                                </div>
                            </div>
                            <div class="pa-5 pt-0">
                                <div v-if="alerts.length > 0" class="alerts-feed-pro">
                                    <!-- Mini Alert Distribution Chart -->
                                    <div class="alert-chart-mini mb-4" id="alert-chart-wrap">
                                        <apexchart v-if="isLoaded" type="bar" :height="100" :options="alertChartOptions"
                                            :series="alertChartSeries">
                                        </apexchart>
                                    </div>
                                    <!-- Alert Cards -->
                                    <div v-for="(alert, i) in alerts" :key="i" class="alert-card-pro mb-3"
                                        :class="alert.type">
                                        <div class="alert-left">
                                            <div class="alert-badge-pro">
                                                <v-icon size="18">{{ alert.type === 'danger' ? 'mdi-alert-octagon' :
                                                    'mdi-alert' }}</v-icon>
                                            </div>
                                        </div>
                                        <div class="alert-center">
                                            <div class="alert-title-pro">{{ alert.title }}</div>
                                            <div class="alert-desc-pro">{{ alert.message }}</div>
                                        </div>
                                        <div class="alert-right">
                                            <div class="alert-count-pro" v-if="alert.count">
                                                <v-chip size="small" :color="alert.type === 'danger' ? 'rose' : 'amber'"
                                                    variant="tonal" class="font-weight-black">
                                                    {{ alert.count?.toLocaleString() }}
                                                </v-chip>
                                            </div>
                                            <div class="alert-unit">حالة</div>
                                        </div>
                                    </div>
                                </div>
                                <div v-else
                                    class="empty-alerts-pro d-flex flex-column align-center justify-center pa-8">
                                    <div class="safe-shield-icon">
                                        <v-icon size="32" color="white">mdi-shield-check</v-icon>
                                    </div>
                                    <span class="text-subtitle-2 font-weight-black text-slate-600 mt-4">النظام
                                        آمن</span>
                                    <span class="text-caption text-slate-400">لا توجد مخاطر مكتشفة</span>
                                </div>
                            </div>
                        </div>
                    </v-col>

                    <!-- KPI Performance with RadialBar -->
                    <v-col cols="12" md="8">
                        <div class="intelligence-glass h-100" v-animate="'fade-left'">
                            <div class="panel-header-pro pa-6 pb-4 d-flex align-center ga-3">
                                <div class="kpi-icon-header">
                                    <v-icon size="22" color="white">mdi-chart-arc</v-icon>
                                </div>
                                <div>
                                    <h4 class="text-subtitle-1 font-weight-black text-slate-800">مؤشرات الأداء
                                        الاستراتيجي (KPIs)</h4>
                                    <p class="text-tiny text-slate-400 font-weight-bold">قياس الفعالية والجودة التشغيلية
                                    </p>
                                </div>
                            </div>
                            <div class="pa-5 pt-2">
                                <v-row>
                                    <v-col v-for="(kpi, i) in kpis" :key="i" cols="12" sm="4">
                                        <div class="kpi-radial-card">
                                            <apexchart v-if="isLoaded" type="radialBar" :height="180"
                                                :options="getKpiRadialOptions(kpi, i)" :series="[getKpiPercent(kpi)]">
                                            </apexchart>
                                            <div class="kpi-meta-pro">
                                                <div class="kpi-name">{{ kpi.name }}</div>
                                                <div class="kpi-target" v-if="kpi.target">
                                                    (المستهدف: {{ kpi.target }}{{ kpi.unit }})
                                                </div>
                                            </div>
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
    name: "StudentAffairsDashboard",
    components: {
        apexchart: VueApexCharts,
    },
    data() {
        return {
            isLoaded: false,
            loading: false,
            isMobile: false,
            distMode: 'gender',
            currentTime: '',
            filters: {
                period: 'monthly',
                start_date: '',
                end_date: '',
                compare: true
            },
            periodOptions: [
                { title: 'يومي', value: 'daily' },
                { title: 'أسبوعي', value: 'weekly' },
                { title: 'شهري', value: 'monthly' },
                { title: 'فصلي', value: 'semester' },
                { title: 'سنوي', value: 'yearly' }
            ],
            statistics: {
                students: { total_enrolled: 0, by_status: {} },
                active: 0,
                suspended: 0,
                transferred: 0,
                clearance: 0,
                demographics: { by_gender: { male: 0, female: 0 }, male_percentage: 0, female_percentage: 0 },
                registrations: { today: 0, this_month: 0, in_period: 0 },
                academic_performance: {
                    avg_gpa: 0,
                    levels_active: 0,
                    study_types: { general: 0, parallel: 0, private: 0 },
                    guardians: { total: 0 },
                    gpa_distribution: { labels: [], values: [] }
                }
            },
            charts: {
                students_by_status: { labels: [], values: [] },
                registration_trend: { labels: [], values: [] },
                students_by_college: { labels: [], values: [] },
                gender_distribution: { labels: [], values: [] }
            },
            kpis: [],
            alerts: [],
            comparisons: {}
        };
    },
    computed: {
        isDark() {
            return state.theme?.name_en?.toLowerCase().includes('dark') || false;
        },
        masterStats() {
            const stats = this.statistics;
            return [
                {
                    label: 'إجمالي المقيدين',
                    value: stats?.students?.total_enrolled || 0,
                    unit: 'طالب',
                    icon: 'mdi-account-group',
                    theme: 'indigo-theme',
                    color: '#6366f1',
                    trend: 0,
                    trendLabel: 'نشط',
                    progress: Math.round(((stats?.active || 0) / (stats?.students?.total_enrolled || 1)) * 100),
                    desc: 'النشطة: ' + (stats?.active || 0) + ' | الإجمالي: ' + (stats?.students?.total_enrolled || 0)
                },
                {
                    label: 'أولياء الأمور',
                    value: stats?.guardians?.total || 0,
                    unit: 'سجل',
                    icon: 'mdi-account-heart-outline',
                    theme: 'emerald-theme',
                    color: '#10b981',
                    trend: 0,
                    trendLabel: 'مكتمل',
                    progress: 100,
                    desc: 'منظومة التواصل الاجتماعي المتكاملة'
                },
                {
                    label: 'تسجيلات الشهر',
                    value: stats?.registrations?.this_month || 0,
                    unit: 'جديد',
                    icon: 'mdi-account-plus-outline',
                    theme: 'amber-theme',
                    color: '#f59e0b',
                    trend: stats?.registrations?.today || 0,
                    trendLabel: '+' + (stats?.registrations?.today || 0) + ' اليوم',
                    progress: Math.min(Math.round(((stats?.registrations?.this_month || 0) / 100) * 100), 100),
                    desc: 'حركة القبول والتسجيل للفترة الحالية'
                },
                {
                    label: 'الموقوفين / التحويل',
                    value: (stats?.students?.suspended || 0) + (stats?.students?.transferred || 0),
                    unit: 'حالة',
                    icon: 'mdi-account-convert-outline',
                    theme: 'rose-theme',
                    color: '#f43f5e',
                    trend: 0,
                    trendLabel: 'انتباه',
                    progress: Math.round((((stats?.students?.suspended || 0) + (stats?.students?.transferred || 0)) / (stats?.students?.total_enrolled || 1)) * 100),
                    desc: 'توقف القيد وحالات الانتقال الخارجي'
                }
            ];
        },
        series() {
            const stats = this.statistics;
            const charts = this.charts;
            const kpis = this.kpis;
            return {
                registrationTrend: [{ name: 'التسجيلات', data: charts?.registration_trend?.values || [] }],
                genderDistribution: [
                    stats?.demographics?.by_gender?.male || 0,
                    stats?.demographics?.by_gender?.female || 0
                ],
                studentsByCollege: [{ name: 'الطلاب', data: charts?.students_by_college?.values || [] }],
                studentsByStatus: charts?.students_by_status?.values || [],
                gpaDistribution: [{ name: 'عدد الطلاب', data: charts?.gpa_distribution?.values || [] }],
                qualityRadar: kpis?.map(k => parseFloat(k.value) || 0) || [],
                studyTypesRadialSeries: [
                    Math.round(((stats?.study_types?.general || 0) / (stats?.students?.total_enrolled || 1)) * 100),
                    Math.round(((stats?.study_types?.parallel || 0) / (stats?.students?.total_enrolled || 1)) * 100),
                    Math.round(((stats?.study_types?.private || 0) / (stats?.students?.total_enrolled || 1)) * 100)
                ]
            };
        },
        alertChartSeries() {
            return [{
                name: 'عدد الحالات',
                data: this.alerts.map(a => a.count || 0)
            }];
        },
        alertChartOptions() {
            const isDark = this.isDark;
            return {
                chart: {
                    type: 'bar',
                    fontFamily: 'Noto Sans Arabic, sans-serif',
                    toolbar: { show: false },
                    sparkline: { enabled: true }
                },
                plotOptions: {
                    bar: {
                        horizontal: true,
                        borderRadius: 6,
                        barHeight: '60%',
                        distributed: true
                    }
                },
                colors: this.alerts?.map(a => a.type === 'danger' ? '#f43f5e' : '#f59e0b') || [],
                dataLabels: {
                    enabled: true,
                    textAnchor: 'start',
                    offsetX: 8,
                    style: {
                        fontSize: '11px',
                        fontWeight: 800,
                        colors: ['#fff']
                    },
                    formatter: (val) => val?.toLocaleString() || 0
                },
                xaxis: {
                    categories: this.alerts?.map(a => a.title) || [],
                    labels: { show: false }
                },
                yaxis: { show: false },
                grid: { show: false },
                tooltip: {
                    enabled: true,
                    theme: isDark ? 'dark' : 'light',
                    y: { formatter: (val) => (val?.toLocaleString() || 0) + ' حالة' }
                }
            };
        },
        chartOptions() {
            const isDark = this.isDark;
            const sharedConfig = {
                theme: { mode: isDark ? 'dark' : 'light' },
                chart: {
                    fontFamily: 'Noto Sans Arabic, sans-serif',
                    toolbar: { show: false },
                    animations: { enabled: true, easing: 'easeinout', speed: 800 },
                    background: 'transparent',
                },
                grid: { show: true, borderColor: isDark ? 'rgba(255,255,255,0.05)' : '#f1f5f9', strokeDashArray: 4 },
                tooltip: {
                    theme: isDark ? 'dark' : 'light',
                    custom: function ({ series, seriesIndex, dataPointIndex, w }) {
                        const val = series[seriesIndex][dataPointIndex];
                        return `
                            <div class="pro-chart-tooltip">
                                <span class="label">${w.globals.labels[dataPointIndex]}</span>
                                <span class="value">${val.toLocaleString()}<small>سجل</small></span>
                            </div>
                        `;
                    }
                },
            };

            return {
                registrationTrend: {
                    ...sharedConfig,
                    colors: ['#6366f1'],
                    stroke: { curve: 'smooth', width: 4 },
                    fill: {
                        type: 'gradient',
                        gradient: { shadeIntensity: 1, opacityFrom: 0.45, opacityTo: 0.05, stops: [20, 100] }
                    },
                    markers: { size: 4, strokeWidth: 2, hover: { size: 6 } },
                    xaxis: {
                        categories: this.charts.registration_trend?.labels || [],
                        labels: { style: { colors: isDark ? '#94a3b8' : '#64748b', fontWeight: 700 } },
                        axisBorder: { show: false },
                        axisTicks: { show: false }
                    },
                    yaxis: { labels: { style: { colors: isDark ? '#94a3b8' : '#64748b' } } },
                    dataLabels: { enabled: false }
                },
                qualityRadar: {
                    ...sharedConfig,
                    labels: this.kpis?.map(k => k.name) || [],
                    colors: ['#6366f1', '#10b981', '#f59e0b', '#f43f5e', '#8b5cf6', '#0ea5e9'],
                    stroke: { width: 2, colors: [isDark ? '#1e293b' : '#fff'] },
                    fill: { opacity: 0.8 },
                    legend: {
                        show: true,
                        position: 'bottom',
                        horizontalAlign: 'center',
                        fontSize: '11px',
                        fontFamily: 'Noto Sans Arabic',
                        labels: { colors: isDark ? '#94a3b8' : '#64748b' },
                        markers: { radius: 12, offsetX: -4 },
                        itemMargin: { horizontal: 10, vertical: 5 }
                    },
                    plotOptions: {
                        polarArea: {
                            rings: { strokeWidth: 1, strokeColor: isDark ? 'rgba(255,255,255,0.08)' : '#e2e8f0' },
                            spokes: { strokeWidth: 1, connectorColors: isDark ? 'rgba(255,255,255,0.08)' : '#e2e8f0' }
                        }
                    },
                    yaxis: { show: false },
                    tooltip: {
                        enabled: true,
                        theme: isDark ? 'dark' : 'light',
                        y: {
                            formatter: (val, { seriesIndex }) => {
                                const kpi = this.kpis[seriesIndex];
                                return val + (kpi?.unit || '%');
                            }
                        }
                    }
                },
                genderDistribution: {
                    ...sharedConfig,
                    labels: ['ذكور', 'إناث'],
                    colors: ['#3b82f6', '#f43f5e'],
                    stroke: { width: 8, colors: [isDark ? '#1e293b' : '#fff'] },
                    legend: { show: false },
                    plotOptions: {
                        pie: {
                            donut: {
                                size: '82%',
                                labels: { show: false }
                            }
                        }
                    },
                    dataLabels: { enabled: false },
                    tooltip: {
                        custom: ({ series, seriesIndex, w }) => {
                            const val = series[seriesIndex];
                            const label = w.config.labels[seriesIndex];
                            return `<div class="pro-chart-tooltip">
                                <span class="label">${label}</span>
                                <span class="value">${val.toLocaleString()}<small>طالب</small></span>
                            </div>`;
                        }
                    }
                },
                studyTypesDistribution: {
                    ...sharedConfig,
                    labels: ['نظامي', 'موازي', 'خاص'],
                    colors: ['#6366f1', '#10b981', '#f43f5e'],
                    plotOptions: {
                        radialBar: {
                            hollow: { size: '20%' },
                            track: {
                                background: isDark ? 'rgba(255,255,255,0.05)' : '#f1f5f9',
                                strokeWidth: '100%',
                                margin: 8
                            },
                            dataLabels: {
                                name: { fontSize: '14px', fontWeight: 800, color: isDark ? '#94a3b8' : '#64748b', offsetY: -5 },
                                value: { fontSize: '20px', fontWeight: 900, color: isDark ? '#f8fafc' : '#1e293b', offsetY: 5 },
                                total: {
                                    show: true,
                                    label: 'نوع الدراسة',
                                    color: isDark ? '#94a3b8' : '#64748b',
                                    fontSize: '11px',
                                    formatter: () => 'المسارات'
                                }
                            }
                        }
                    },
                    stroke: { lineCap: 'round' }
                },
                studentsByCollege: {
                    ...sharedConfig,
                    colors: ['#f59e0b'],
                    plotOptions: {
                        bar: { horizontal: true, borderRadius: 8, barHeight: '45%', distributed: true }
                    },
                    xaxis: {
                        categories: this.charts.students_by_college?.labels || [],
                        labels: { style: { colors: isDark ? '#94a3b8' : '#64748b', fontWeight: 700, fontSize: '11px' } },
                        axisBorder: { show: false }
                    },
                    yaxis: { labels: { style: { colors: isDark ? '#f8fafc' : '#1e293b', fontWeight: 800 } } },
                    dataLabels: { enabled: true, textAnchor: 'start', offsetX: 10, style: { fontWeight: 900 } }
                },
                studentsByStatus: {
                    ...sharedConfig,
                    labels: this.charts.students_by_status?.labels || [],
                    colors: ['#10b981', '#f59e0b', '#f43f5e', '#6366f1', '#8b5cf6'],
                    legend: {
                        show: true,
                        position: 'bottom',
                        fontSize: this.isMobile ? '10px' : '12px',
                        labels: { colors: isDark ? '#94a3b8' : '#64748b' },
                        itemMargin: { horizontal: 5, vertical: 2 }
                    },
                    stroke: { width: 4, colors: [isDark ? '#1e293b' : '#fff'] },
                    plotOptions: {
                        pie: {
                            donut: {
                                size: '70%',
                                labels: {
                                    show: !this.isMobile,
                                    total: { show: true, label: 'الحالات', color: isDark ? '#94a3b8' : '#64748b' }
                                }
                            }
                        }
                    }
                },
                gpaDistribution: {
                    ...sharedConfig,
                    colors: ['#818cf8'],
                    plotOptions: {
                        bar: { borderRadius: 10, columnWidth: '55%', distributed: true, dataLabels: { position: 'top' } }
                    },
                    xaxis: {
                        categories: this.statistics?.academic_performance?.gpa_distribution?.labels || [],
                        labels: { style: { colors: isDark ? '#94a3b8' : '#64748b', fontWeight: 700 } },
                        axisBorder: { show: false }
                    },
                    yaxis: { show: false },
                    dataLabels: { enabled: true, offsetY: -25, style: { fontWeight: 900, colors: [isDark ? '#f8fafc' : '#1e293b'] }, background: { enabled: true, foreColor: isDark ? '#1e293b' : '#fff', borderRadius: 8, padding: 6, opacity: 1 } }
                }
            };
        },
        chartHeight() { return this.isMobile ? 320 : 360; },
        mainChartHeight() { return this.isMobile ? 380 : 420; }
    },
    methods: {
        getKpiPercent(kpi) {
            const val = parseFloat(kpi?.value) || 0;
            const target = parseFloat(kpi?.target) || 100;
            if (kpi?.unit === '%') {
                return Math.min(val, 100);
            }
            return Math.min((val / (target || 1)) * 100, 100);
        },
        getKpiRadialOptions(kpi, index) {
            const isDark = this.isDark;
            const colors = ['#10b981', '#3b82f6', '#f59e0b', '#f43f5e'];
            const color = colors[index % colors.length];
            return {
                chart: {
                    fontFamily: 'Noto Sans Arabic, sans-serif',
                    sparkline: { enabled: true }
                },
                colors: [color],
                plotOptions: {
                    radialBar: {
                        startAngle: -120,
                        endAngle: 120,
                        hollow: { size: '65%', margin: 0 },
                        track: {
                            background: isDark ? 'rgba(255,255,255,0.05)' : '#f1f5f9',
                            strokeWidth: '100%'
                        },
                        dataLabels: {
                            name: { show: false },
                            value: {
                                show: true,
                                fontSize: '22px',
                                fontWeight: 900,
                                color: isDark ? '#f8fafc' : '#1e293b',
                                offsetY: 8,
                                formatter: () => (kpi?.value || 0) + (kpi?.unit || '')
                            }
                        }
                    }
                },
                stroke: { lineCap: 'round' },
                fill: {
                    type: 'gradient',
                    gradient: {
                        shade: 'dark',
                        type: 'horizontal',
                        gradientToColors: [color],
                        stops: [0, 100]
                    }
                }
            };
        },
        getStudyLabel(key) {
            const labels = { general: 'نظام عام', parallel: 'نظام موازي', private: 'خاص / منحة' };
            return labels[key] || key;
        },
        async fetchDashboardData() {
            this.loading = true;
            try {
                const response = await shared.api.get("/system-management/dashboard/students/", {
                    params: this.filters
                });
                const data = response.data.data;
                this.statistics = Object.assign({}, data.statistics);
                this.charts = Object.assign({}, data.charts);
                this.kpis = [...data.kpis];
                this.alerts = [...data.alerts];
            } catch (error) {
                console.error("Student Dashboard API Error:", error);
            } finally {
                this.loading = false;
                this.isLoaded = true;
            }
        }
    },
    mounted() {
        this.fetchDashboardData();
        this.isMobile = window.innerWidth < 960;
        window.addEventListener('resize', () => {
            this.isMobile = window.innerWidth < 960;
        });
    }
};
</script>

<style scoped>
.academic-elite-dashboard {
    min-height: 100vh;
    padding: 32px;
    background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 50%, #e2e8f0 100%);
    font-family: 'Noto Sans Arabic', 'Plus Jakarta Sans', sans-serif;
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
        /* Top gradient glow */
        radial-gradient(ellipse 80% 50% at 50% -20%, rgba(99, 102, 241, 0.08) 0%, transparent 50%),
        /* Left accent */
        radial-gradient(ellipse 40% 60% at -10% 50%, rgba(99, 102, 241, 0.04) 0%, transparent 50%),
        /* Right accent */
        radial-gradient(ellipse 40% 60% at 110% 50%, rgba(16, 185, 129, 0.04) 0%, transparent 50%),
        /* Bottom fade */
        radial-gradient(ellipse 100% 40% at 50% 120%, rgba(148, 163, 184, 0.06) 0%, transparent 50%);
}

/* Subtle Grid Pattern */
.grid-texture {
    position: fixed;
    inset: 0;
    opacity: 0.4;
    background-image:
        linear-gradient(rgba(148, 163, 184, 0.04) 1px, transparent 1px),
        linear-gradient(90deg, rgba(148, 163, 184, 0.04) 1px, transparent 1px);
    background-size: 40px 40px;
    mask-image: radial-gradient(ellipse 100% 80% at 50% 50%, black 20%, transparent 70%);
    pointer-events: none;
}

.scroll-container {
    position: relative;
    z-index: 10;
    max-width: 1750px;
    margin: 0 auto;
}

.dashboard-core {
    max-width: 1650px;
    margin: 0 auto;
}

/* --- Official Executive Header --- */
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

.monogram-frame.student-brand {
    background: linear-gradient(135deg, #eef2ff, #e0e7ff);
    border-color: #c7d2fe;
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
.official-command-dock {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.02);
}

.dock-separator {
    width: 1px;
    height: 28px;
    background: #e2e8f0;
}

.dock-select-official {
    width: 140px;
}

.dock-select-official :deep(.v-field) {
    background: transparent !important;
    border-radius: 12px;
    color: #1e293b !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
    padding-right: 8px !important;
}

.dock-select-official :deep(.v-field__input) {
    padding: 4px 8px !important;
    min-height: 36px !important;
}

.date-input-wrap {
    width: 130px;
}

.dock-date-input :deep(.v-field) {
    background: white !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 10px !important;
    font-size: 0.8rem !important;
    font-weight: 700 !important;
}

.dock-date-input :deep(.v-field__input) {
    padding: 6px 10px !important;
    min-height: 36px !important;
}

.dock-action-btn {
    border-radius: 12px !important;
    font-size: 0.85rem !important;
    padding: 0 20px !important;
    height: 40px !important;
}

/* Legacy Hub Styles */
.executive-hub {
    position: relative;
}

.hub-glass-shell {
    background: white;
    border-radius: 44px;
    border: 1px solid #f1f5f9;
    box-shadow: 0 15px 45px -15px rgba(0, 0, 0, 0.08);
}

.nexus-monogram {
    position: relative;
    width: 68px;
    height: 68px;
}

.monogram-core {
    width: 100%;
    height: 100%;
    background: #1e293b;
    border-radius: 22px;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    z-index: 2;
    box-shadow: 0 8px 16px -4px rgba(15, 23, 42, 0.2);
}

.nexus-monogram.student-color .monogram-core {
    background: linear-gradient(135deg, #0ea5e9, #0284c7);
    box-shadow: 0 8px 16px -4px rgba(14, 165, 233, 0.3);
}

.monogram-glow {
    position: absolute;
    inset: -4px;
    border-radius: 25px;
    background: linear-gradient(135deg, #0ea5e9, transparent);
    opacity: 0.3;
}

.cycle-monitor {
    background: white;
    border: 1.5px solid #f1f5f9;
    padding: 12px 28px;
    border-radius: 24px;
}

.cycle-monitor-pill {
    background: white;
    padding: 4px 12px;
    border-radius: 99px;
    border: 1px solid #f1f5f9;
    font-size: 0.75rem;
    font-weight: 800;
    color: #64748b;
    display: flex;
    align-items: center;
    gap: 4px;
}

/* Premium Filter Bridge */
.filter-dock {
    background: #f8fafc;
    padding: 6px;
    border-radius: 20px;
    border: 1.5px solid #f1f5f9;
}

.premium-select {
    width: 160px;
}

.premium-select :deep(.v-field) {
    border-radius: 14px !important;
    background: white !important;
    box-shadow: none !important;
}

.premium-date-field {
    width: 140px;
}

.premium-date-field :deep(.v-field) {
    border-radius: 14px !important;
    background: white !important;
    box-shadow: none !important;
}

.refresh-trigger {
    border-radius: 14px !important;
}

/* Premium Pro Toggle */
.pro-toggle,
.pro-toggle-mini {
    background: #f1f5f9;
    padding: 4px !important;
    border-radius: 14px !important;
    border: 1px solid #e2e8f0 !important;
    height: auto !important;
}

.pro-toggle .v-btn,
.pro-toggle-mini .v-btn {
    border-radius: 10px !important;
    text-transform: none !important;
    font-weight: 800 !important;
    font-size: 0.75rem !important;
    letter-spacing: 0 !important;
    color: #64748b !important;
    border: none !important;
    height: 36px !important;
    transition: all 0.3s ease !important;
    padding: 0 16px !important;
}

.pro-toggle .v-btn--active,
.pro-toggle-mini .v-btn--active {
    background: white !important;
    color: #4f46e5 !important;
    box-shadow: 0 4px 12px -2px rgba(79, 70, 229, 0.15) !important;
}

.pro-toggle .v-btn:not(.v-btn--active):hover,
.pro-toggle-mini .v-btn:not(.v-btn--active):hover {
    background: rgba(0, 0, 0, 0.02) !important;
    color: #1e293b !important;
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
    box-shadow:
        0 1px 3px rgba(0, 0, 0, 0.02),
        0 4px 12px -4px rgba(0, 0, 0, 0.06);
    transition: all 0.3s ease;
}

.architecture-card:hover {
    transform: translateY(-4px);
    border-color: rgba(203, 213, 225, 0.6);
    box-shadow:
        0 4px 12px -2px rgba(0, 0, 0, 0.06),
        0 12px 24px -8px rgba(0, 0, 0, 0.1);
}

.card-background {
    position: absolute;
    inset: 0;
    z-index: 1;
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
    z-index: 5;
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
    content: '';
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
    border: 1px solid #10b98130;
}

.trend-tag.stable {
    background: #f1f5f9;
    color: #64748b;
    border: 1px solid #e2e8f0;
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

.card-mid .subject {
    font-size: 0.8rem;
    font-weight: 900;
    color: #94a3b8;
    text-transform: uppercase;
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
    margin-right: 4px;
}

.card-footer .desc {
    font-size: 0.75rem;
    font-weight: 700;
    color: #64748b;
}

/* Intelligence Panels */
.intelligence-glass {
    background: rgba(255, 255, 255, 0.95);
    /* backdrop-filter: blur(12px); */
    /* -webkit-backdrop-filter: blur(12px); */
    border-radius: 24px;
    border: 1px solid rgba(255, 255, 255, 0.9);
    box-shadow:
        0 1px 2px rgba(0, 0, 0, 0.02),
        0 4px 16px -4px rgba(0, 0, 0, 0.08);
    overflow: hidden;
    transition: all 0.3s ease;
}

.intelligence-glass:hover {
    border-color: rgba(203, 213, 225, 0.6);
    box-shadow:
        0 1px 2px rgba(0, 0, 0, 0.02),
        0 8px 32px -8px rgba(0, 0, 0, 0.12);
    transform: translateY(-2px);
}

.title-accent {
    width: 5px;
    height: 32px;
    border-radius: 99px;
}

.title-accent.indigo {
    background: #6366f1;
}

.title-accent.emerald {
    background: #10b981;
}

.title-accent.amber {
    background: #f59e0b;
}

.title-accent.rose {
    background: #f43f5e;
}

.title-accent.violet {
    background: #8b5cf6;
}

.title-accent.sky {
    background: #0ea5e9;
}

/* Gender Stats */
.gender-stats-grid {
    padding: 0 10px;
}

.g-stat {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px;
    background: #fcfdfe;
    border-radius: 18px;
    border: 1px solid #f1f5f9;
}

.g-label {
    flex: 1;
    font-size: 13px;
    font-weight: 800;
    color: #64748b;
}

.g-val {
    font-weight: 900;
    color: #1e293b;
}

.g-perc {
    font-size: 11px;
    font-weight: 900;
    background: #f1f5f9;
    padding: 2px 8px;
    border-radius: 6px;
    color: #475569;
}

/* Performance Badge */
.avg-gpa-badge {
    background: #f5f3ff;
    border: 1px solid #ddd6fe;
    padding: 6px 16px;
    border-radius: 14px;
    text-align: center;
}

.avg-gpa-badge .g-lab {
    display: block;
    font-size: 10px;
    font-weight: 800;
    color: #7c3aed;
}

.avg-gpa-badge .g-num {
    font-size: 18px;
    font-weight: 900;
    color: #5b21b6;
}

/* KPI Cards */
.kpi-mega-card {
    background: white;
    border-radius: 28px;
    border: 1px solid #f1f5f9;
    padding: 24px;
    position: relative;
    overflow: hidden;
}

.kpi-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}

.k-label {
    font-size: 13px;
    font-weight: 800;
    color: #64748b;
}

.k-target {
    font-size: 10px;
    font-weight: 800;
    color: #94a3b8;
}

.kpi-values {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 20px;
}

.k-val {
    font-size: 2rem;
    font-weight: 900;
    color: #1e293b;
}

.k-indicator {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.k-indicator.good {
    background: #ecfdf5;
    color: #10b981;
}

.k-indicator.caution {
    background: #fff1f2;
    color: #f43f5e;
}

.kpi-track {
    height: 8px;
    background: #f1f5f9;
    border-radius: 4px;
    overflow: hidden;
}

.k-fill {
    height: 100%;
    border-radius: 4px;
    transition: width 1s ease;
}

/* Alert Banner */
.alerts-banner {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
}

/* Alerts Nerve Center */
.alerts-feed {
    display: flex;
    flex-direction: column-reverse;
}

.alert-item-pro {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 14px;
    background: #f8fafc;
    border-radius: 14px;
    border-right: 4px solid transparent;
    transition: transform 0.2s;
}

.alert-item-pro:hover {
    transform: translateX(-4px);
    background: white;
}

.alert-item-pro.danger {
    border-right-color: #f43f5e;
}

.alert-item-pro.warning {
    border-right-color: #f59e0b;
}

.alert-icon-pro {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: white;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
}

.danger .alert-icon-pro {
    color: #f43f5e;
}

.warning .alert-icon-pro {
    color: #f59e0b;
}

.alert-info-pro {
    flex-grow: 1;
}

.alert-title {
    font-weight: 800;
    color: #1e293b;
    font-size: 0.9rem;
}

.alert-msg {
    font-size: 0.75rem;
    color: #64748b;
    font-weight: 700;
}

.alert-count {
    background: #ffffff;
    padding: 2px 10px;
    border-radius: 8px;
    font-size: 0.8rem;
    font-weight: 900;
    color: #1e293b;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

/* Premium Alert Styles */
.alert-icon-header {
    width: 44px;
    height: 44px;
    background: linear-gradient(135deg, #f43f5e, #fb7185);
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 8px 16px -4px rgba(244, 63, 94, 0.3);
}

.kpi-icon-header {
    width: 44px;
    height: 44px;
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 8px 16px -4px rgba(99, 102, 241, 0.3);
}

.alerts-feed-pro {
    display: flex;
    flex-direction: column;
}

.alert-chart-mini {
    background: linear-gradient(135deg, #fef2f2 0%, #fff5f5 100%);
    border-radius: 16px;
    padding: 12px;
    border: 1px solid #fecaca;
}

.alert-card-pro {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 16px;
    background: linear-gradient(135deg, #fff8f8 0%, #fff 100%);
    border-radius: 16px;
    border: 1.5px solid #fef2f2;
    transition: all 0.3s ease;
}

.alert-card-pro:hover {
    transform: translateX(-4px);
    box-shadow: 0 8px 20px -8px rgba(244, 63, 94, 0.2);
}

.alert-card-pro.danger {
    border-color: #fecaca;
    background: linear-gradient(135deg, #fff5f5 0%, #fff 100%);
}

.alert-card-pro.warning {
    border-color: #fde68a;
    background: linear-gradient(135deg, #fffbeb 0%, #fff 100%);
}

.alert-badge-pro {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.danger .alert-badge-pro {
    background: linear-gradient(135deg, #f43f5e, #fb7185);
    color: white;
    box-shadow: 0 4px 12px -2px rgba(244, 63, 94, 0.4);
}

.warning .alert-badge-pro {
    background: linear-gradient(135deg, #f59e0b, #fbbf24);
    color: white;
    box-shadow: 0 4px 12px -2px rgba(245, 158, 11, 0.4);
}

.alert-center {
    flex: 1;
}

.alert-title-pro {
    font-size: 0.9rem;
    font-weight: 800;
    color: #1e293b;
    margin-bottom: 2px;
}

.alert-desc-pro {
    font-size: 0.75rem;
    font-weight: 700;
    color: #64748b;
}

.alert-right {
    text-align: center;
}

.alert-count-pro {
    font-size: 1.3rem;
    font-weight: 900;
    color: #1e293b;
    line-height: 1;
}

.alert-unit {
    font-size: 0.65rem;
    font-weight: 800;
    color: #94a3b8;
    text-transform: uppercase;
}

.empty-alerts-pro {
    min-height: 220px;
}

.safe-shield-icon {
    width: 64px;
    height: 64px;
    background: linear-gradient(135deg, #10b981, #34d399);
    border-radius: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 12px 24px -6px rgba(16, 185, 129, 0.4);
}

/* KPI Radial Cards */
.kpi-radial-card {
    background: #fcfdfe;
    border-radius: 24px;
    border: 1.5px solid #f1f5f9;
    padding: 16px;
    text-align: center;
    transition: all 0.3s ease;
}

.kpi-radial-card:hover {
    background: white;
    border-color: #e2e8f0;
    transform: translateY(-4px);
    box-shadow: 0 12px 24px -8px rgba(0, 0, 0, 0.1);
}

.kpi-meta-pro {
    margin-top: -8px;
}

.kpi-name {
    font-size: 0.85rem;
    font-weight: 800;
    color: #334155;
    margin-bottom: 4px;
}

.kpi-target {
    font-size: 0.7rem;
    font-weight: 700;
    color: #94a3b8;
}

/* KPI Micro Status Legacy */
.kpi-micro-status {
    background: #fcfdfe;
    border-radius: 20px;
    border: 1.5px solid #f8fafc;
    transition: all 0.3s ease;
}

.kpi-micro-status:hover {
    background: white;
    border-color: #cbd5e1;
    transform: translateY(-4px);
}

.kpi-micro-status .label {
    font-size: 0.8rem;
    font-weight: 800;
    color: #64748b;
}

.kpi-micro-status .val {
    font-size: 1.5rem;
    font-weight: 900;
    color: #1e293b;
}

.kpi-micro-status .unit {
    font-size: 0.8rem;
    font-weight: 900;
    color: #94a3b8;
}

.kpi-progress-bar {
    height: 6px;
    background: #f1f5f9;
    border-radius: 99px;
    overflow: hidden;
}

.kpi-progress-bar .fill {
    height: 100%;
    border-radius: 99px;
    transition: width 1s ease;
}

.target-val {
    font-size: 10px;
    font-weight: 800;
    color: #94a3b8;
    text-align: left;
}

/* Demographics & Study Distribution Modern UI */
.dist-container {
    min-height: 400px;
    display: flex;
    flex-direction: column;
}

.chart-wrapper-pro {
    position: relative;
    display: flex;
    justify-content: center;
    align-items: center;
}

.chart-center-nexus {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    text-align: center;
    display: flex;
    flex-direction: column;
    pointer-events: none;
}

.chart-center-nexus .center-label {
    font-size: 0.7rem;
    font-weight: 800;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.chart-center-nexus .center-value {
    font-size: 1.8rem;
    font-weight: 900;
    color: #1e293b;
    line-height: 1.1;
}

.theme-dark .chart-center-nexus .center-value {
    color: #f8fafc;
}

.simple-gender-stats {
    display: flex;
    flex-direction: column;
}

.s-gender-item {
    display: flex;
    align-items: center;
    padding: 14px 20px;
    border-radius: 16px;
    background: #f8fafc;
    border: 1px solid #f1f5f9;
}

.theme-dark .s-gender-item {
    background: rgba(255, 255, 255, 0.02);
    border-color: rgba(255, 255, 255, 0.05);
}

.s-gender-item .lab {
    font-size: 0.85rem;
    font-weight: 800;
    color: #475569;
}

.theme-dark .s-gender-item .lab {
    color: #94a3b8;
}

.s-gender-item .val {
    font-size: 1.1rem;
    font-weight: 900;
    color: #1e293b;
    margin-left: 12px;
}

.theme-dark .s-gender-item .val {
    color: #f8fafc;
}

.s-gender-item .perc {
    font-size: 0.75rem;
    font-weight: 900;
    padding: 4px 10px;
    border-radius: 8px;
    background: #fff;
    box-shadow: 0 2px 5px rgba(0, 0, 0, 0.03);
}

.theme-dark .s-gender-item .perc {
    background: #1e293b;
    color: #f1f5f9;
}

.s-gender-item.male .perc {
    color: #3b82f6;
}

.s-gender-item.female .perc {
    color: #f43f5e;
}

.type-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    margin-left: 12px;
}

.type-dot.general {
    background: #6366f1;
}

.type-dot.parallel {
    background: #10b981;
}

.type-dot.private {
    background: #f43f5e;
}

/* Study Architecture UI Restore */
.study-architecture {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.study-v-item {
    display: flex;
    flex-direction: column;
    padding: 4px 0;
}

.study-v-item .item-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.type-icon-box {
    width: 38px;
    height: 38px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.3s ease;
}

.type-icon-box.general {
    background: rgba(99, 102, 241, 0.1);
    color: #6366f1;
}

.type-icon-box.parallel {
    background: rgba(16, 185, 129, 0.1);
    color: #10b981;
}

.type-icon-box.private {
    background: rgba(244, 63, 94, 0.1);
    color: #f43f5e;
}

.theme-dark .type-icon-box {
    background: rgba(255, 255, 255, 0.05);
}

.type-name {
    font-size: 0.9rem;
    font-weight: 800;
    color: #475569;
}

.theme-dark .type-name {
    color: #94a3b8;
}

.type-val {
    font-size: 1rem;
    font-weight: 900;
    color: #1e293b;
}

.theme-dark .type-val {
    color: #f8fafc;
}


/* Dark Mode Support */
.theme-dark {
    background: #0f172a !important;
}

.theme-dark .official-glass-card {
    background: rgba(30, 41, 59, 0.9) !important;
    border-color: rgba(255, 255, 255, 0.1) !important;
}

.theme-dark .architecture-card,
.theme-dark .intelligence-glass,
.theme-dark .legend-item,
.theme-dark .stat-card,
.theme-dark .kpi-radial-card,
.theme-dark .alert-card-pro,
.theme-dark .g-stat,
.theme-dark .s-stat,
.theme-dark .avg-gpa-badge,
.theme-dark .gender-stats-grid,
.theme-dark .study-stats-grid,
.theme-dark .kpi-micro-status,
.theme-dark .alert-item-pro {
    background: #1e293b !important;
    border-color: rgba(255, 255, 255, 0.05) !important;
    box-shadow: 0 10px 30px -15px rgba(0, 0, 0, 0.5) !important;
}

.theme-dark .monogram-frame {
    background: #334155 !important;
    border-color: #475569 !important;
}

.theme-dark .frame-edge {
    border-color: rgba(99, 102, 241, 0.3) !important;
}

.theme-dark .header-title,
.theme-dark .text-slate-900,
.theme-dark .text-slate-800,
.theme-dark .value,
.theme-dark .g-val,
.theme-dark .s-val,
.theme-dark .val,
.theme-dark .alert-title-pro,
.theme-dark .alert-title,
.theme-dark .alert-count,
.theme-dark .alert-count-pro,
.theme-dark .kpi-name,
.theme-dark .avg-gpa-badge .g-num {
    color: #f8fafc !important;
}

.theme-dark .text-slate-400,
.theme-dark .text-slate-500,
.theme-dark .subject,
.theme-dark .desc,
.theme-dark .label,
.theme-dark .g-label,
.theme-dark .s-label,
.theme-dark .alert-desc-pro,
.theme-dark .alert-msg,
.theme-dark .kpi-target,
.theme-dark .avg-gpa-badge .g-lab {
    color: #94a3b8 !important;
}

.theme-dark .status-badge-official {
    background: rgba(99, 102, 241, 0.1) !important;
    border-color: rgba(99, 102, 241, 0.2) !important;
    color: #818cf8 !important;
}

.theme-dark .alert-icon-pro,
.theme-dark .alert-count {
    background: #334155 !important;
    box-shadow: none !important;
}

.theme-dark .alert-chart-mini {
    background: linear-gradient(135deg, rgba(244, 63, 94, 0.1), rgba(30, 41, 59, 1)) !important;
    border-color: rgba(244, 63, 94, 0.2) !important;
}

.theme-dark .kpi-progress-bar {
    background: #334155 !important;
}

/* Fix Icon Portals for Dark Mode */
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

.theme-dark .pro-linear-wrap {
    background: #334155 !important;
}

.theme-dark .official-command-dock {
    background: rgba(30, 41, 59, 0.8) !important;
    border-color: rgba(255, 255, 255, 0.1) !important;
}

.theme-dark .dock-date-input :deep(.v-field),
.theme-dark .dock-select-official :deep(.v-field) {
    background: #334155 !important;
}

.theme-dark .pro-toggle,
.theme-dark .pro-toggle-mini {
    background: rgba(30, 41, 59, 0.5) !important;
    border-color: rgba(255, 255, 255, 0.08) !important;
}

.theme-dark .pro-toggle .v-btn,
.theme-dark .pro-toggle-mini .v-btn {
    color: #94a3b8 !important;
}

.theme-dark .pro-toggle .v-btn--active,
.theme-dark .pro-toggle-mini .v-btn--active {
    background: #475569 !important;
    color: white !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3) !important;
}

.theme-dark .atmosphere {
    background:
        radial-gradient(circle at 50% 0%, rgba(15, 23, 42, 1) 0%, transparent 80%),
        radial-gradient(circle at 0% 0%, rgba(99, 102, 241, 0.1) 0%, transparent 40%),
        radial-gradient(circle at 100% 0%, rgba(16, 185, 129, 0.1) 0%, transparent 40%);
}

.theme-dark .grid-texture {
    opacity: 0.15;
}

/* Fix for Vuetify Components in Dark Mode */
.theme-dark :deep(.v-field__input),
.theme-dark :deep(.v-select__selection-text),
.theme-dark :deep(.v-label) {
    color: #f8fafc !important;
}

.theme-dark :deep(.v-icon) {
    color: #94a3b8;
}

.theme-dark .v-btn.v-btn--active {
    background: #475569 !important;
    color: white !important;
}

/* Tooltip Styles */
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

.theme-dark .pro-chart-tooltip {
    background: #1e293b;
    border-color: #334155;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.5);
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
    line-height: 1;
}

.theme-dark .pro-chart-tooltip .value {
    color: #f8fafc;
}

.pro-chart-tooltip .value small {
    font-size: 0.8rem;
    font-weight: 700;
    color: #64748b;
    margin-right: 2px;
}

/* Universal Dynamics */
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

/* Responsive Media Queries */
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
        padding: 20px !important;
    }

    .icon-portal {
        width: 44px !important;
        height: 44px !important;
    }

    .card-mid .value {
        font-size: 1.6rem !important;
    }

    .intelligence-glass {
        border-radius: 20px;
    }

    .panel-header-pro {
        padding: 20px 16px 0 !important;
    }

    .ga-8,
    .ga-10,
    .ga-6 {
        gap: 12px !important;
    }

    .mb-12,
    .mb-10 {
        margin-bottom: 20px !important;
    }

    .dist-container {
        min-height: auto;
    }

    .chart-wrapper-pro {
        height: 280px !important;
    }

    /* Fixed chart adjustments for mobile */
    .intelligence-glass .pa-6 apexchart,
    .intelligence-glass .pa-5 apexchart {
        height: 280px !important;
    }

    /* Target specific sections requested by user */
    #status-chart-wrap {
        height: auto !important;
        min-height: 350px !important;
    }

    #status-chart-wrap apexchart {
        height: 250px !important;
    }

    #alert-chart-wrap {
        height: 120px !important;
    }

    .btn-label-text {
        display: none !important;
    }

    .pro-toggle-mini .v-btn {
        padding: 0 12px !important;
        min-width: 44px !important;
    }
}

@media (max-width: 400px) {
    .header-title {
        font-size: 1.1rem !important;
    }

    .card-mid .value {
        font-size: 1.6rem;
    }
}
</style>
