<template>
    <div class="exam-elite-dashboard" :class="{ 'theme-dark': isDark }" :data-is-loaded="isLoaded">
        <!-- Premium Atmosphere Layer -->
        <div class="atmosphere">
            <div class="grid-texture"></div>
            <div class="noise-layer"></div>
        </div>

        <div class="scroll-container">
            <div class="dashboard-core">
                <!-- Strategic Executive Header (Exam Edition) -->
                <header class="executive-header mb-10 mb-md-15" v-animate="'fade-down'">
                    <div class="official-glass-card">
                        <div
                            class="header-inner d-flex flex-column flex-lg-row align-center justify-space-between pa-4 pa-md-6 ga-6">

                            <!-- Left: Institutional Branding -->
                            <div class="branding-official d-flex align-center ga-5">
                                <div class="brand-monogram">
                                    <div class="monogram-frame">
                                        <v-icon color="indigo-darken-3" size="30">mdi-file-edit-outline</v-icon>
                                    </div>
                                    <div class="frame-edge"></div>
                                </div>
                                <div class="title-block">
                                    <h1 class="header-title tracking-tight mb-0">لوحة مراقبة الامتحانات</h1>
                                    <!-- <div class="d-flex align-center ga-2 mt-1">
                                        <v-chip color="indigo-lighten-5" class="text-indigo-darken-4 font-weight-black"
                                            size="x-small">نظام إدارة الامتحانات</v-chip>
                                        <v-chip color="emerald-lighten-5"
                                            class="text-emerald-darken-4 font-weight-black" size="x-small">مباشر
                                            الآن</v-chip>
                                    </div> -->
                                </div>
                            </div>

                            <!-- Right: Professional Tools & Command Dock -->
                            <div class="tools-official">
                                <div class="official-command-dock d-flex align-center ga-2 pa-2">
                                    <!-- Filter Select -->
                                    <div class="filter-item pl-2">
                                        <v-select v-model="filters.period" :items="periodOptions" variant="solo" flat
                                            density="compact" hide-details class="dock-select-official"
                                            @update:model-value="fetchDashboardData">
                                            <template v-slot:prepend-inner>
                                                <v-icon size="16" color="indigo">mdi-filter-variant</v-icon>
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
                                        <v-icon size="18" class="ml-2">mdi-refresh</v-icon>
                                        <span class="font-weight-black">تحديث البيانات</span>
                                    </v-btn>
                                </div>
                            </div>

                        </div>
                    </div>
                </header>

                <!-- Architecture Matrix Stats (Exam Stats) -->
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
                                        <span>{{ card.trend > 0 ? '+' + card.trend + '%' : 'مستقر' }}</span>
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

                <!-- Main Pulse Hub: Operations & Calendar -->
                <!-- Main Pulse Hub -->
                <!-- Main Pulse Hub: Operations & Calendar -->
                <v-row class="mb-12 g-8">
                    <v-col cols="12" lg="8">
                        <div class="intelligence-glass" v-animate="'fade-up'">
                            <div class="panel-header d-flex justify-space-between align-center pa-6 pa-lg-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="accent-line indigo"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">التدفق التشغيلي للامتحانات
                                        </h3>
                                        <p class="text-caption text-slate-400 font-weight-bold">تحليل استشرافي لكثافة
                                            العمليات خلال الـ
                                            14 يوماً القادمة</p>
                                    </div>
                                </div>
                                <div class="timeline-meta d-none d-md-flex ga-6">
                                    <div class="meta-item d-flex flex-column align-end">
                                        <span
                                            class="text-tiny font-weight-black text-slate-400 uppercase tracking-tighter">إجمالي
                                            التسجيلات</span>
                                        <span class="text-subtitle-2 font-weight-black text-indigo-darken-3">{{
                                            statistics?.registrations?.total?.toLocaleString() ?? 0 }}</span>
                                    </div>
                                    <div class="meta-item d-flex flex-column align-end border-r-dashed pr-6">
                                        <span
                                            class="text-tiny font-weight-black text-slate-400 uppercase tracking-tighter">التأكيدات</span>
                                        <v-chip size="x-small" color="emerald-lighten-5"
                                            class="text-emerald-darken-4 font-weight-black">
                                            {{ statistics?.registrations?.total ?
                                                Math.round((statistics.registrations.confirmed /
                                                    statistics.registrations.total) * 100) : 0
                                            }}% مؤكد
                                        </v-chip>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-4 pa-lg-10">
                                <apexchart v-if="isLoaded" type="area" height="400" :options="chartOptions.dailyExams"
                                    :series="series.dailyExams">
                                </apexchart>
                            </div>
                        </div>
                    </v-col>

                    <v-col cols="12" lg="4">
                        <div class="intelligence-glass h-100" v-animate="'fade-up'">
                            <div class="panel-header pa-6 pa-lg-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="accent-line amber"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">حيوية النظام</h3>
                                        <p class="text-caption text-slate-400 font-weight-bold">مؤشرات الأداء القياسية
                                        </p>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-6 d-flex flex-column align-center">
                                <apexchart v-if="isLoaded" type="radialBar" height="380"
                                    :options="chartOptions.kpiRadial" :series="series.kpiRadial"></apexchart>
                                <div class="kpi-mini-grid w-100 px-4 mt-n4">
                                    <div v-for="(kpi, i) in kpis" :key="i" class="kpi-micro-box mb-3">
                                        <div class="d-flex flex-column">
                                            <span class="label text-truncate">{{ kpi.name }}</span>
                                            <span class="val font-weight-black text-slate-800">{{ kpi.value }}%</span>
                                        </div>
                                        <v-progress-circular :model-value="kpi.value"
                                            :color="chartOptions.kpiRadial.colors[i]" size="32"
                                            width="4"></v-progress-circular>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </v-col>
                </v-row>

                <!-- Strategic Analysis Layer -->
                <v-row class="mb-12 g-8">
                    <v-col cols="12" md="6">
                        <div class="intelligence-glass h-100" v-animate="'fade-up-delay-2'">
                            <div class="panel-header pa-6 pa-lg-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="accent-line emerald"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">هيكلية الامتحانات</h3>
                                        <p class="text-caption text-slate-400 font-weight-bold">توزيع الكتل حسب التصنيف
                                        </p>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-4 pa-lg-10">
                                <apexchart v-if="isLoaded" type="treemap" height="340"
                                    :options="chartOptions.examsByType" :series="series.examsByType">
                                </apexchart>
                            </div>
                        </div>
                    </v-col>

                    <v-col cols="12" md="6">
                        <div class="intelligence-glass h-100" v-animate="'fade-up-delay-2'">
                            <div class="panel-header pa-6 pa-lg-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="accent-line purple"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">طوبولوجيا القاعات</h3>
                                        <p class="text-caption text-slate-400 font-weight-bold">توزيع القوة الاستيعابية
                                        </p>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-4 pa-lg-10 d-flex flex-column align-center">
                                <apexchart v-if="isLoaded" type="polarArea" height="380"
                                    :options="chartOptions.venuesByType" :series="series.venuesByType">
                                </apexchart>
                            </div>
                        </div>
                    </v-col>
                </v-row>

                <!-- Operations & Security -->
                <v-row class="mb-12 g-8">
                    <v-col cols="12" md="6">
                        <div class="intelligence-glass h-100" v-animate="'fade-up'">
                            <div class="panel-header pa-6 pa-lg-10 pb-0">
                                <div class="d-flex align-center justify-space-between w-100">
                                    <div class="d-flex align-center ga-4">
                                        <div class="accent-line rose"></div>
                                        <div>
                                            <h3 class="text-h6 font-weight-black text-slate-800">مصفوفة توازن التعارضات
                                            </h3>
                                            <p class="text-caption text-slate-400 font-weight-bold">تحليل محاور النزاع
                                                في الجدولة</p>
                                        </div>
                                    </div>
                                    <v-badge color="rose" :content="statistics?.conflicts?.pending ?? 0" overlap
                                        class="ml-4">
                                        <v-chip size="small" variant="tonal" color="rose"
                                            class="font-weight-black">معلق</v-chip>
                                    </v-badge>
                                </div>
                            </div>
                            <div class="pa-4 pa-lg-10">
                                <v-row align="center">
                                    <v-col cols="12">
                                        <apexchart v-if="isLoaded" type="bar" height="360"
                                            :options="chartOptions.conflictsByStatus"
                                            :series="series.conflictsByStatus">
                                        </apexchart>
                                    </v-col>
                                </v-row>
                            </div>
                        </div>
                    </v-col>

                    <v-col cols="12" md="6">
                        <div class="intelligence-glass h-100" v-animate="'fade-up-delay'">
                            <div class="panel-header pa-6 pa-lg-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="status-radar">
                                        <v-icon color="white" size="20">mdi-pulse</v-icon>
                                    </div>
                                    <h3 class="text-h6 font-weight-black text-slate-800">الواقع التشغيلي</h3>
                                </div>
                            </div>
                            <div class="pa-4 pt-4 px-6 px-lg-10">
                                <apexchart v-if="isLoaded" type="donut" height="280"
                                    :options="chartOptions.examsByStatus" :series="series.examsByStatus">
                                </apexchart>

                                <div class="alerts-feed-mini mt-10">
                                    <div v-for="(alert, i) in alerts" :key="i"
                                        class="mini-alert-item pa-4 mb-3 border-r-4" :class="alert.type">
                                        <div class="d-flex align-center justify-space-between">
                                            <span class="text-caption font-weight-black text-slate-800 text-truncate">{{
                                                alert.title_ar
                                                || alert.title }}</span>
                                            <span class="text-tiny text-slate-400 shrink-0">الآن</span>
                                        </div>
                                        <p class="text-tiny text-slate-500 mb-0 mt-1 line-clamp-1 text-truncate">{{
                                            alert.message }}</p>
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
import VueApexCharts from "vue3-apexcharts";
import { state } from "@/store/state";
import shared from "external-components";

const apexchart = VueApexCharts;

const isLoaded = ref(false);
const loading = ref(false);
const isDark = computed(() => state.theme?.name_en === 'darkTheme' || state.theme?.name_en === 'dark');

const filters = ref({
    period: 'شهري',
    start_date: '',
    end_date: ''
});

const periodOptions = [
    { title: 'يومي', value: 'يومي' },
    { title: 'أسبوعي', value: 'أسبوعي' },
    { title: 'شهري', value: 'شهري' },
    { title: 'فصلي', value: 'فصلي' }
];

// API Data Variables
const statistics = ref(null);
const charts = ref(null);
const kpis = ref([]);
const alerts = ref([]);

const fetchDashboardData = async () => {
    loading.value = true;
    try {
        const response = await shared.api.get("/system-management/dashboard/exam/", {
            params: filters.value
        });
        const data = response.data.data;
        statistics.value = data.statistics;
        charts.value = data.charts;
        kpis.value = data.kpis;
        alerts.value = data.alerts;
        isLoaded.value = true;
    } catch (error) {
        console.error("Exam Dashboard API Error:", error);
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
            label: 'إجمالي الامتحانات',
            value: (statistics.value?.exams?.total || 0).toLocaleString(),
            unit: 'امتحان',
            icon: 'mdi-file-edit',
            theme: 'indigo-theme',
            trend: 0,
            progress: Math.round(((statistics.value?.exams?.completed || 0) / (statistics.value?.exams?.total || 1)) * 100) || 0,
            color: '#6366f1',
            desc: 'نسبة الإكمال: ' + (Math.round(((statistics.value?.exams?.completed || 0) / (statistics.value?.exams?.total || 1)) * 100) || 0) + '%'
        },
        {
            label: 'امتحانات اليوم',
            value: statistics.value?.exams?.today || 0,
            unit: 'امتحان',
            icon: 'mdi-calendar-today',
            theme: 'amber-theme',
            trend: 0,
            progress: Math.round(((statistics.value?.exams?.today || 0) / (statistics.value?.exams?.this_week || 1)) * 100) || 0,
            color: '#f59e0b',
            desc: 'نسبة من إجمالي الأسبوع'
        },
        {
            label: 'مراكز الامتحانات',
            value: statistics.value?.venues?.total || 0,
            unit: 'مركز',
            icon: 'mdi-office-building-marker',
            theme: 'emerald-theme',
            trend: 0,
            progress: Math.round(((statistics.value?.venues?.total_capacity || 0) / 10000) * 100) || 0,
            color: '#10b981',
            desc: 'السعة: ' + (statistics.value?.venues?.total_capacity?.toLocaleString() || 0)
        },
        {
            label: 'قوة المراقبة',
            value: statistics.value?.invigilators?.total || 0,
            unit: 'مراقب',
            icon: 'mdi-account-supervisor',
            theme: 'rose-theme',
            trend: 0,
            progress: Math.round(((statistics.value?.invigilators?.with_duties || 0) / (statistics.value?.invigilators?.total || 1)) * 100) || 0,
            color: '#f43f5e',
            desc: 'المكلفون: ' + (statistics.value?.invigilators?.with_duties || 0)
        }
    ];
});

const series = computed(() => {
    // Map conflicts stats to chart series if not provided in charts
    const conflictValues = statistics.value?.conflicts?.by_status ? [
        statistics.value.conflicts.by_status.pending || 0,
        statistics.value.conflicts.by_status.resolved || 0
    ] : [];

    return {
        dailyExams: [{
            name: 'عدد الامتحانات المجدولة',
            data: charts.value?.daily_exams?.values || []
        }],
        kpiRadial: kpis.value?.map(k => k.value) || [],
        examsByType: [{
            data: (charts.value?.exams_by_type?.labels || []).map((label, index) => ({
                x: label,
                y: charts.value?.exams_by_type?.values[index] || 0
            }))
        }],
        examsByStatus: charts.value?.exams_by_status?.values || [],
        venuesByType: charts.value?.venues_by_type?.values || [],
        conflictsByStatus: [{
            name: 'كثافة التعارضات',
            data: conflictValues
        }]
    };
});

const chartOptions = computed(() => {
    const sharedConfig = {
        chart: {
            fontFamily: 'Noto Sans Arabic, sans-serif',
            toolbar: { show: false },
            animations: { enabled: true, easing: 'easeinout', speed: 1000 }
        },
        grid: { show: true, borderColor: '#f1f5f9', strokeDashArray: 4 },
        tooltip: { theme: 'light' }
    };

    return {
        dailyExams: {
            ...sharedConfig,
            colors: ['#6366f1'],
            stroke: { curve: 'smooth', width: 4 },
            fill: {
                type: 'gradient',
                gradient: { shadeIntensity: 1, opacityFrom: 0.45, opacityTo: 0.05, stops: [20, 100] }
            },
            dataLabels: { enabled: false },
            xaxis: {
                categories: charts.value?.daily_exams?.labels || [],
                axisBorder: { show: false },
                labels: { style: { colors: '#94a3b8', fontWeight: 700 } }
            },
            yaxis: { labels: { style: { colors: '#94a3b8' } } },
            markers: { size: 5, colors: ['#6366f1'], strokeColors: '#fff', strokeWidth: 3 }
        },
        kpiRadial: {
            ...sharedConfig,
            labels: kpis.value?.map(k => k.name) || [],
            colors: ['#6366f1', '#10b981', '#f59e0b'],
            plotOptions: {
                radialBar: {
                    startAngle: -135,
                    endAngle: 135,
                    hollow: { size: '60%' },
                    dataLabels: {
                        name: { fontSize: '14px', fontWeight: 900, color: '#1e293b' },
                        value: { fontSize: '22px', fontWeight: 900, color: '#0f172a' },
                        total: {
                            show: true,
                            label: 'الحيوية العامة',
                            formatter: () => {
                                const kpiList = kpis.value || [];
                                const total = kpiList.reduce((acc, k) => acc + (k?.value || 0), 0);
                                const avg = kpiList.length ? total / kpiList.length : 0;
                                return Math.round(avg) + '%';
                            }
                        }
                    }
                }
            }
        },
        examsByType: {
            ...sharedConfig,
            colors: ['#6366f1', '#8b5cf6', '#a855f7', '#d946ef', '#ec4899'],
            plotOptions: {
                treemap: {
                    distributed: true,
                    enableShades: false,
                    useFillColorAsStroke: true
                }
            },
            dataLabels: {
                enabled: true,
                style: {
                    fontSize: '14px',
                    fontWeight: 900,
                    colors: ['#fff']
                },
                formatter: function (text, op) {
                    return [text, op.value]
                },
                offsetY: -4
            },
            legend: { show: false },
            grid: { show: false },
            xaxis: { show: false },
            yaxis: { show: false }
        },
        examsByStatus: {
            ...sharedConfig,
            labels: charts.value?.exams_by_status?.labels || [],
            colors: ['#3b82f6', '#10b981', '#6366f1', '#94a3b8'],
            legend: { position: 'bottom', horizontalAlign: 'center', fontSize: '12px' },
            stroke: { width: 0 },
            plotOptions: {
                pie: {
                    startAngle: -90,
                    endAngle: 90,
                    offsetY: 10,
                    donut: {
                        size: '75%',
                        labels: {
                            show: true,
                            name: { show: true, offsetY: -10 },
                            value: { show: true, offsetY: -2, fontSize: '24px', fontWeight: 800 },
                            total: {
                                show: true,
                                label: 'العمليات',
                                fontSize: '14px',
                                fontWeight: 900,
                                color: '#64748b',
                                formatter: (w) => {
                                    return w.globals.seriesTotals.reduce((a, b) => a + b, 0)
                                }
                            }
                        }
                    }
                }
            },
            grid: { padding: { bottom: -80 } }
        },
        venuesByType: {
            ...sharedConfig,
            labels: charts.value?.venues_by_type?.labels || [],
            colors: ['#6366f1', '#10b981', '#f59e0b', '#f43f5e'],
            legend: {
                show: true,
                position: 'bottom',
                horizontalAlign: 'center',
                fontSize: '11px',
                fontWeight: 900,
                itemMargin: { horizontal: 10, vertical: 5 },
                markers: { radius: 12 }
            },
            plotOptions: {
                polarArea: {
                    rings: { strokeWidth: 1, strokeColor: '#f1f5f9' },
                    spokes: { strokeWidth: 1, strokeColor: '#f1f5f9' }
                }
            },
            fill: { opacity: 0.8 },
            stroke: { width: 3, colors: ['#fff'] }
        },
        conflictsByStatus: {
            ...sharedConfig,
            colors: ['#f43f5e', '#10b981'],
            plotOptions: {
                bar: {
                    borderRadius: 6,
                    horizontal: true,
                    distributed: true,
                    barHeight: '40%',
                    dataLabels: { position: 'right' }
                }
            },
            dataLabels: {
                enabled: true,
                textAnchor: 'start',
                style: { colors: ['#334155'], fontWeight: 800 },
                formatter: function (val, opt) {
                    return val + " حالة"
                },
                offsetX: 0,
            },
            xaxis: {
                categories: ['معلقة', 'محلولة'],
                labels: { style: { fontSize: '12px', fontWeight: 700, colors: '#64748b' } }
            },
            yaxis: { labels: { show: true, style: { fontSize: '12px', fontWeight: 700, cssClass: 'font-family: inherit' } } },
            grid: { show: false }
        }
    };
});
</script>

<style scoped>
/* @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@200;300;400;500;600;700;800;900&family=Noto+Sans+Arabic:wght@100;200;300;400;500;600;700;800;900&display=swap'); */

.exam-elite-dashboard {
    min-height: 100vh;
    background: #f8fafc;
    font-family: 'Plus Jakarta Sans', 'Noto Sans Arabic', sans-serif;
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
    background-image:
        linear-gradient(rgba(99, 102, 241, 0.03) 1px, transparent 1px),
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

/* Strategic Executive Header */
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
    background: radial-gradient(circle at center, var(--card-accent, #6366f1) 0%, transparent 70%);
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

/* Intelligence Glass Panels */
.intelligence-glass {
    background: rgba(255, 255, 255, 0.95);
    /* backdrop-filter: blur(12px); */
    /* -webkit-backdrop-filter: blur(12px); */
    border-radius: 24px;
    border: 1px solid rgba(255, 255, 255, 0.9);
    box-shadow: 0 4px 16px -4px rgba(0, 0, 0, 0.08);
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

/* Registration Metrics */
.reg-metric-card {
    border-radius: 20px;
    background: #f8fafc;
    border: 1px solid #f1f5f9;
    transition: all 0.3s ease;
}

.reg-metric-card.success {
    border-bottom: 4px solid #10b981;
}

.reg-metric-card.info {
    border-bottom: 4px solid #6366f1;
}

.reg-metric-card:hover {
    transform: translateY(-4px);
    background: white;
    box-shadow: 0 10px 20px -5px rgba(0, 0, 0, 0.05);
}

.indicator-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
}

/* Operational Pulse Elements */
.heartbeat {
    animation: hPulse 2s infinite;
}

@keyframes hPulse {
    0% {
        box-shadow: 0 0 0 0 rgba(244, 63, 94, 0.4);
    }

    70% {
        box-shadow: 0 0 0 10px rgba(244, 63, 94, 0);
    }

    100% {
        box-shadow: 0 0 0 0 rgba(244, 63, 94, 0);
    }
}

.mini-alert-item {
    background: #fdfdfd;
    border-radius: 12px;
    border: 1px solid #f1f5f9;
    transition: all 0.2s;
}

.mini-alert-item:hover {
    transform: translateX(-5px);
    background: white;
    border-color: #cbd5e1;
}

.mini-alert-item.danger {
    border-right-color: #f43f5e !important;
}

.mini-alert-item.info {
    border-right-color: #3b82f6 !important;
}

.accent-line.purple {
    background: #7c3aed;
}

.max-w-150 {
    max-width: 150px;
}

/* Status Distribution Hub Custom */
.status-distribution-hub {
    border: 1px solid #f1f5f9;
    box-shadow: inset 0 2px 10px rgba(0, 0, 0, 0.02);
}

/* Treemap Label Styling Override */
:deep(.apexcharts-treemap-rect) {
    stroke: #fff;
    stroke-width: 2px;
}

:deep(.apexcharts-datalabel-label) {
    font-weight: 800 !important;
    font-size: 14px !important;
}

/* Utilities */
.border-l-dashed {
    border-left: 1px dashed #e2e8f0;
}

.bg-slate-50 {
    background-color: #f8fafc;
}

.border-t-white-10 {
    border-top: 1px dashed rgba(255, 255, 255, 0.1);
}

/* Conflicts Metrics */
.conflict-metric-card {
    border-radius: 16px;
    border-right: 4px solid;
    background: #f8fafc;
}

.conflict-metric-card.pending {
    border-color: #f43f5e;
}

.conflict-metric-card.resolved {
    border-color: #10b981;
}

/* Alert Radar Design */
.status-radar {
    width: 44px;
    height: 44px;
    background: #f43f5e;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    box-shadow: 0 8px 16px -4px rgba(244, 63, 94, 0.4);
}

.premium-feed-item {
    background: white;
    border: 1px solid #f1f5f9;
    border-radius: 20px;
    transition: all 0.3s ease;
}

.premium-feed-item:hover {
    transform: translateX(-5px);
    box-shadow: 0 10px 25px -10px rgba(0, 0, 0, 0.05);
}

.feed-icon-shell {
    width: 44px;
    height: 44px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.danger .feed-icon-shell {
    background: #fff1f2;
    color: #f43f5e;
}

.info .feed-icon-shell {
    background: #f0f9ff;
    color: #3b82f6;
}

/* Elite Invigilators Card */
.elite-invigilators-card {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    border-radius: 32px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 20px 40px -10px rgba(15, 23, 42, 0.4);
}

.prestige-symbol {
    width: 64px;
    height: 64px;
    background: rgba(255, 255, 255, 0.1);
    /* backdrop-filter: blur(10px); */
    border-radius: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid rgba(255, 255, 255, 0.1);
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
        /* Align with text top */
    }

    .timeline-meta {
        display: none !important;
        /* Force hide on mobile to be sure */
    }

    .status-radar {
        display: none;
        /* Hide decorative icon on mobile to save space */
    }
}
</style>
