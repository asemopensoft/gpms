<template>
    <div class="services-elite-dashboard" :class="{ 'theme-dark': isDark }" :data-is-loaded="isLoaded">
        <!-- Premium Atmosphere Layer -->
        <div class="atmosphere">
            <div class="grid-texture"></div>
            <div class="noise-layer"></div>
        </div>

        <div class="scroll-container">
            <div class="dashboard-core">
                <!-- Strategic Executive Header (Services Edition) -->
                <header class="executive-header mb-10 mb-md-15" v-animate="'fade-down'">
                    <div class="official-glass-card">
                        <div
                            class="header-inner d-flex flex-column flex-lg-row align-center justify-space-between pa-4 pa-md-6 ga-6">

                            <!-- Left: Institutional Branding -->
                            <div class="branding-official d-flex align-center ga-5">
                                <div class="brand-monogram">
                                    <div class="monogram-frame">
                                        <v-icon color="indigo-darken-3" size="30">mdi-room-service-outline</v-icon>
                                    </div>
                                    <div class="frame-edge"></div>
                                </div>
                                <div class="title-block">
                                    <h1 class="header-title tracking-tight mb-0">لوحة شؤون الخدمات</h1>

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
                                    <div class="trend-tag"
                                        :class="card.trend > 0 ? (card.inverse ? 'down' : 'up') : 'stable'">
                                        <v-icon size="14">{{ card.trend > 0 ? 'mdi-trending-up' : 'mdi-check-decagram'
                                            }}</v-icon>
                                        <span>{{ card.trend > 0 ? '+' + card.trend + '%' : 'مستقر' }}</span>
                                    </div>
                                </div>

                                <div class="card-mid mt-8">
                                    <span class="subject text-uppercase">{{ card.label }}</span>
                                    <div class="d-flex align-baseline ga-2 mt-2">
                                        <h2 class="value tracking-tighter">{{ card.valueDisplay }}</h2>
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

                <!-- Main Workspace: Trends & Performance -->
                <v-row class="mb-12 g-8">
                    <v-col cols="12" lg="8">
                        <div class="intelligence-glass h-100" v-animate="'fade-up'">
                            <div class="panel-header d-flex justify-space-between align-center pa-6 pa-lg-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="accent-line indigo"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">تحليلات طلبات الخدمة</h3>
                                        <p class="text-caption text-slate-400 font-weight-bold">تتبع الكثافة الشهرية
                                            لطلبات الخدمات
                                            الجامعية</p>
                                    </div>
                                </div>
                                <div class="timeline-meta d-none d-md-flex ga-6">
                                    <div class="meta-item d-flex flex-column align-end">
                                        <span
                                            class="text-tiny font-weight-black text-slate-400 uppercase tracking-tighter">إجمالي
                                            طلبات
                                            الفترة</span>
                                        <span class="text-subtitle-2 font-weight-black text-indigo-darken-3">{{
                                            statistics?.requests?.in_period?.toLocaleString() ?? 0 }}</span>
                                    </div>
                                    <div class="meta-item d-flex flex-column align-end border-r-dashed pr-6">
                                        <span
                                            class="text-tiny font-weight-black text-slate-400 uppercase tracking-tighter">طلبات
                                            اليوم</span>
                                        <v-chip size="x-small" color="emerald-lighten-5"
                                            class="text-emerald-darken-4 font-weight-black">
                                            {{ statistics?.requests?.completed_today ?? 0 }} منجز اليوم
                                        </v-chip>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-4 pa-lg-10">
                                <apexchart v-if="isLoaded" type="area" height="400"
                                    :options="chartOptions.requestsTrend" :series="series.requestsTrend" />
                            </div>
                        </div>
                    </v-col>

                    <v-col cols="12" lg="4">
                        <div class="intelligence-glass h-100" v-animate="'fade-up-delay'">
                            <div class="panel-header pa-6 pa-lg-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="accent-line amber"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">نقاط كفاءة التشغيل</h3>
                                        <p class="text-caption text-slate-400 font-weight-bold">مؤشرات الأداء القياسية
                                            للخدمات</p>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-6 d-flex flex-column align-center">
                                <apexchart v-if="isLoaded" type="radialBar" height="400"
                                    :options="chartOptions.kpiRadial" :series="series.kpiRadial" />
                            </div>
                        </div>
                    </v-col>
                </v-row>

                <!-- Secondary Insights: Status, Services, Daily Activity -->
                <v-row class="mb-12 g-10">
                    <v-col cols="12" md="6" lg="6">
                        <div class="intelligence-glass h-100" v-animate="'fade-up'">
                            <div class="panel-header pa-6 pa-lg-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="accent-line indigo"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">فرز الحالات اللحظي</h3>
                                        <p class="text-caption text-slate-400 font-weight-black">توزيع الطلبات حسب حالة
                                            العمل</p>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-6">
                                <apexchart v-if="isLoaded" type="donut" height="300"
                                    :options="chartOptions.requestsByStatus" :series="series.requestsByStatus" />
                            </div>
                        </div>
                    </v-col>

                    <v-col cols="12" md="6" lg="6">
                        <div class="intelligence-glass h-100" v-animate="'fade-up-delay-1'">
                            <div class="panel-header pa-6 pa-lg-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="accent-line blue"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">الخدمات الأكثر طلباً</h3>
                                        <p class="text-caption text-slate-400 font-weight-black">ترتيب الخدمات حسب حجم
                                            الإقبال</p>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-6">
                                <apexchart v-if="isLoaded" type="bar" height="300"
                                    :options="chartOptions.popularServices" :series="series.popularServices" />
                            </div>
                        </div>
                    </v-col>

                    <v-col cols="12" lg="12">
                        <div class="intelligence-glass h-100" v-animate="'fade-up'">
                            <div class="panel-header pa-6 pa-lg-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="accent-line rose"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">النشاط اليومي</h3>
                                        <p class="text-caption text-slate-400 font-weight-black">رصد الحركة لآخر 14 يوم
                                        </p>
                                    </div>
                                </div>
                            </div>
                            <div class="pa-6">
                                <apexchart v-if="isLoaded" type="bar" height="300" :options="chartOptions.dailyRequests"
                                    :series="series.dailyRequests" />
                            </div>
                        </div>
                    </v-col>
                </v-row>

                <!-- Financial Health & Alerts -->
                <v-row class="mb-12 g-10">
                    <v-col cols="12" lg="8">
                        <div class="intelligence-glass h-100" v-animate="'fade-up-delay-2'">
                            <div class="panel-header pa-6 pa-lg-10 pb-0 d-flex justify-space-between align-center">
                                <div class="d-flex align-center ga-4">
                                    <div class="accent-line emerald"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">الأداء المالي والإيرادات
                                        </h3>
                                        <p class="text-caption text-slate-400 font-weight-black">مقارنة الرسوم المستحقة
                                            بالإيرادات
                                            الفعلية</p>
                                    </div>
                                </div>
                                <div class="d-none d-md-flex align-center ga-6">
                                    <div class="d-flex flex-column align-end">
                                        <span class="text-tiny text-slate-400 font-weight-bold uppercase">صافي
                                            التحصيل</span>
                                        <div class="d-flex align-center ga-2">
                                            <v-chip color="emerald-lighten-5"
                                                class="text-emerald-darken-4 font-weight-black h-auto py-0 px-2"
                                                size="x-small" style="height: 20px !important;">{{
                                                    statistics?.financial?.collection_rate ?? 0 }}%</v-chip>
                                            <span class="text-h6 text-emerald-600 font-weight-black">{{
                                                ((statistics?.financial?.collected || 0) / 1000000).toFixed(2)
                                            }}M</span>
                                        </div>
                                    </div>
                                    <div class="d-flex flex-column align-end border-r pr-6">
                                        <span class="text-tiny text-slate-400 font-weight-bold uppercase">الرسوم
                                            الكلية</span>
                                        <span class="text-h6 text-slate-700 font-weight-black">{{
                                            ((statistics?.financial?.total_fees || 0) /
                                                1000000).toFixed(2) }}M</span>
                                    </div>
                                </div>
                            </div>

                            <div class="pa-6 pa-lg-10 pt-4">
                                <!-- Featured Financial Chart -->
                                <apexchart v-if="isLoaded" type="line" height="380"
                                    :options="chartOptions.revenueRealization" :series="series.revenueRealization" />
                            </div>
                        </div>
                    </v-col>

                    <v-col cols="12" lg="4">
                        <div class="intelligence-glass h-100" v-animate="'fade-up-delay-1'">
                            <div class="panel-header d-flex justify-space-between align-center pa-6 pa-lg-10 pb-0">
                                <div class="d-flex align-center ga-4">
                                    <div class="accent-line rose"></div>
                                    <div>
                                        <h3 class="text-h6 font-weight-black text-slate-800">مركز التنبيهات</h3>
                                        <p class="text-caption text-slate-400 font-weight-black">إشعارات النظام اللحظية
                                        </p>
                                    </div>
                                </div>

                            </div>
                            <div class="pa-6">
                                <!-- Modern Alerts Feed -->
                                <div class="alerts-feed mb-6">
                                    <div v-for="(alert, i) in alerts" :key="i" class="alert-modern-item mb-3"
                                        :class="alert.type">
                                        <div class="alert-side-accent"></div>
                                        <div class="d-flex align-start ga-3 pa-4">
                                            <div class="alert-icon-box">
                                                <v-icon size="18" :color="getAlertColor(alert.type)">{{
                                                    getAlertIcon(alert.type)
                                                    }}</v-icon>
                                            </div>
                                            <div class="flex-grow-1">
                                                <div class="d-flex justify-space-between align-center mb-1">
                                                    <span class="alert-modern-title">{{ alert.title }}</span>
                                                    <span class="alert-time">منذ 15 دقيقة</span>
                                                </div>
                                                <p class="alert-modern-msg mb-0">{{ alert.message }}</p>
                                            </div>
                                        </div>
                                    </div>
                                </div>

                                <!-- Most Requested Summary Table -->
                                <div class="ops-grid ga-3 d-flex flex-column">
                                    <div v-for="(item, idx) in statistics?.services?.most_requested" :key="idx"
                                        class="ops-item-modern d-flex align-center pa-4">
                                        <div class="ops-icon" :style="{ backgroundColor: chartColors[idx % 5] + '15' }">
                                            <v-icon :color="chartColors[idx % 5]" size="22">mdi-star-outline</v-icon>
                                        </div>
                                        <div class="mx-4 flex-grow-1">
                                            <div class="text-subtitle-2 font-weight-black text-slate-800">{{ item.name
                                                }}</div>
                                            <div class="text-tiny text-slate-400 font-weight-bold">حجم الطلبات</div>
                                        </div>
                                        <div class="text-right">
                                            <span class="ops-value" :style="{ color: chartColors[idx % 5] }">{{
                                                item.count }}</span>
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
import { ref, onMounted, computed } from 'vue';
import VueApexCharts from "vue3-apexcharts";
import { state } from "@/store/state";
import shared from "external-components";

const apexchart = VueApexCharts;

// Configuration & State
const isLoaded = ref(false);
const loading = ref(false);
const isDark = computed(() => state.theme?.name_en === 'darkTheme' || state.theme?.name_en === 'dark');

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

const statistics = ref(null);
const charts = ref(null);
const kpis = ref([]);
const alerts = ref([]);

const fetchDashboardData = async () => {
    loading.value = true;
    try {
        const response = await shared.api.get("/system-management/dashboard/services/", {
            params: filters.value
        });
        const data = response.data.data;
        statistics.value = data.statistics;
        charts.value = data.charts;
        kpis.value = data.kpis;
        alerts.value = data.alerts;
        isLoaded.value = true;
    } catch (error) {
        console.error("Services Dashboard API Error:", error);
    } finally {
        loading.value = false;
    }
};

const getAlertIcon = (type) => {
    if (type === 'danger') return 'mdi-clock-alert-outline';
    if (type === 'warning') return 'mdi-alert-circle-outline';
    return 'mdi-information-slab-circle-outline';
};

const getAlertColor = (type) => {
    if (type === 'danger') return '#f43f5e';
    if (type === 'warning') return '#f59e0b';
    return '#3b82f6';
};

onMounted(() => fetchDashboardData());

const chartColors = ['#6366f1', '#10b981', '#f59e0b', '#f43f5e', '#3b82f6'];

// Computed Formatting
const masterStats = computed(() => {
    const stats = statistics.value;
    return [
        {
            label: 'إجمالي الطلبات',
            valueDisplay: (stats?.services?.total || 0).toLocaleString(),
            unit: 'طلب',
            icon: 'mdi-file-tree-outline',
            theme: 'indigo-theme',
            trend: 0,
            progress: Math.round(((stats?.services?.active || 0) / (stats?.services?.total || 1)) * 100),
            color: '#6366f1',
            desc: 'الطلبات النشطة: ' + (stats?.services?.active || 0)
        },
        {
            label: 'الإيرادات المحصلة',
            valueDisplay: ((stats?.financial?.collected || 0) / 1000000).toFixed(1),
            unit: '$',
            icon: 'mdi-cash-register',
            theme: 'emerald-theme',
            trend: 0,
            progress: Math.round(stats?.financial?.collection_rate || 0),
            color: '#10b981',
            desc: 'نسبة التحصيل المالي: ' + (stats?.financial?.total_fees || 0)
        },
        {
            label: 'طلبات الانتظار',
            valueDisplay: stats?.requests?.pending || 0,
            unit: 'طلب',
            icon: 'mdi-clock-alert-outline',
            theme: 'rose-theme',
            trend: 0,
            inverse: true, // trend up is red
            progress: Math.round(((stats?.requests?.pending || 0) / (stats?.requests?.total || 1)) * 100),
            color: '#f43f5e',
            desc: 'من إجمالي الطلبات: ' + (stats?.requests?.total || 0)
        },
        {
            label: 'نسبة الإنجاز',
            valueDisplay: (kpis.value?.find(k => k.name.includes('إنجاز'))?.value)?.toFixed(2) || 0,
            unit: '%',
            icon: 'mdi-check-all',
            theme: 'amber-theme',
            trend: 0,
            progress: kpis.value?.find(k => k.name.includes('إنجاز'))?.value || 0,
            color: '#f59e0b',
            desc: 'نسبة إنجاز الطلبات'
        }
    ];
});

const series = computed(() => ({
    requestsTrend: [{ name: 'طلبات الخدمات', data: charts.value?.requests_trend?.values || [] }],
    kpiRadial: kpis.value?.map(k => k.value) || [],
    requestsByStatus: charts.value?.requests_by_status?.values || [],
    popularServices: [{
            data: (charts.value?.popular_services?.labels || []).map((label, index) => ({
                x: label,
                y: charts.value?.popular_services?.values[index] || 0
            }))
        }],
        revenueRealization: [{
            data: (charts.value?.payment_by_status?.labels || []).map((label, index) => ({
                x: label,
                y: charts.value?.payment_by_status?.values[index] || 0
            }))
        }],
    // revenueRealization: [
    //     { name: 'الإيرادات المحصلة', type: 'area', data: charts.value?.payment_by_status?.values?.map(v => v * 0.9) || [] }
    // ],
    dailyRequests: [{ name: 'النشاط', data: charts.value?.daily_requests?.values || [] }]
}));

const chartOptions = computed(() => {
    const base = {
        chart: {
            fontFamily: 'Plus Jakarta Sans, Noto Kufi Arabic, sans-serif',
            toolbar: { show: false },
            parentHeightOffset: 0
        },
        grid: { show: true, borderColor: '#f1f5f9', strokeDashArray: 4 },
        tooltip: {
            theme: 'light',
            style: { fontSize: '12px' },
            y: { formatter: (val) => val.toLocaleString() }
        }
    };
    return {
        requestsTrend: {
            ...base,
            colors: ['#6366f1'],
            stroke: { curve: 'smooth', width: 4 },
            fill: { type: 'gradient', gradient: { opacityFrom: 0.4, opacityTo: 0.05 } },
            xaxis: {
                categories: charts.value?.requests_trend?.labels || [],
                labels: { style: { fontWeight: 600 } }
            }
        },
        kpiRadial: {
            ...base,
            labels: kpis.value?.map(k => k.name) || [],
            colors: chartColors,
            legend: {
                show: true,
                position: 'bottom',
                fontSize: '13px',
                fontWeight: 600,
                markers: { radius: 12 },
                itemMargin: { horizontal: 10, vertical: 5 }
            },
            plotOptions: {
                radialBar: {
                    hollow: { size: '50%' },
                    track: { margin: 10 },
                    dataLabels: {
                        name: { show: true, fontSize: '12px', fontWeight: 900 },
                        value: { show: true, fontSize: '20px', fontWeight: 900 },
                        total: {
                            show: true,
                            label: 'الكفاءة',
                            formatter: () => {
                                const total = kpis.value?.reduce((acc, k) => acc + (k.value || 0), 0) || 0;
                                return Math.round(total / (kpis.value?.length || 1)) + '%';
                            },
                            fontSize: '14px',
                            fontWeight: 900
                        }
                    }
                }
            }
        },
        requestsByStatus: {
            ...base,
            labels: charts.value?.requests_by_status?.labels || [],
            colors: chartColors,
            stroke: { width: 0 },
            legend: {
                show: true,
                position: 'bottom',
                fontSize: '12px',
                fontWeight: 700,
                markers: { radius: 12 }
            },
            dataLabels: {
                enabled: true,
                style: { fontSize: '11px', fontWeight: 900 },
                dropShadow: { enabled: false }
            },
            plotOptions: {
                pie: {
                    donut: {
                        size: '65%',
                        labels: {
                            show: true,
                            total: { show: true, label: 'الإجمالي', fontSize: '14px', fontWeight: 900 }
                        }
                    }
                }
            }
        },
        popularServices: {
            ...base,
            colors: ['#3b82f6'],
            plotOptions: {
                bar: {
                    borderRadius: 4,
                    horizontal: true,
                    barHeight: '55%',
                    dataLabels: { position: 'top' }
                }
            },
            dataLabels: {
                enabled: true,
                offsetX: 20,
                style: { fontSize: '10px', colors: ['#475569'], fontWeight: 800 }
            },
            xaxis: { categories: charts.value?.top_services?.labels || [] },
        },
        revenueRealization: {
            ...base,
            stroke: { width: [0, 4], curve: 'smooth' },
            colors: ['#cbd5e1', '#10b981'],
            fill: { opacity: [1, 0.15], type: ['solid', 'gradient'] },
            labels: charts.value?.requests_trend?.labels || [],
            legend: { show: true, position: 'top', horizontalAlign: 'right' },
            dataLabels: { enabled: false },
            plotOptions: {
                bar: { columnWidth: '40%', borderRadius: 6 }
            },
            yaxis: {
                title: { text: 'القيمة', style: { fontFamily: 'Noto Kufi Arabic' } }
            },
            tooltip: {
                shared: true,
                intersect: false
            }
        },
        dailyRequests: {
            ...base,
            colors: ['#f43f5e'],
            plotOptions: {
                bar: {
                    borderRadius: 4,
                    columnWidth: '70%',
                    dataLabels: { position: 'top' }
                }
            },
            dataLabels: { enabled: false },
            xaxis: {
                categories: charts.value?.requests_trend?.labels || [],
                labels: { show: false }
            }
        }
    };
});
</script>

<style scoped>

.services-elite-dashboard {
    min-height: 100vh;
    background: #f8fafc;
    font-family: 'Plus Jakarta Sans', 'Noto Kufi Arabic', sans-serif;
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
    background-image: linear-gradient(rgba(99, 102, 241, 0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(99, 102, 241, 0.03) 1px, transparent 1px);
    background-size: 40px 40px;
}

.noise-layer {
    position: absolute;
    inset: 0;
    background: url('https://grainy-gradients.vercel.app/noise.svg');
    opacity: 0.03;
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
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 10px 15px -3px rgba(0, 0, 0, 0.02);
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
}

.dock-action-btn {
    height: 44px !important;
    border-radius: 12px !important;
    font-size: 0.85rem !important;
    transition: all 0.3s ease !important;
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
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02), 0 4px 12px -4px rgba(0, 0, 0, 0.06);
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
    transition: 0.3s;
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

.trend-tag.down {
    background: #fff1f2;
    color: #f43f5e;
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

.indigo-theme {
    --card-accent: #6366f1;
    color: #6366f1;
}

.indigo-theme .icon-portal {
    background: #eef2ff;
    color: #6366f1;
}

.emerald-theme {
    --card-accent: #10b981;
    color: #10b981;
}

.emerald-theme .icon-portal {
    background: #ecfdf5;
    color: #10b981;
}

.rose-theme {
    --card-accent: #f43f5e;
    color: #f43f5e;
}

.rose-theme .icon-portal {
    background: #fff1f2;
    color: #f43f5e;
}

.amber-theme {
    --card-accent: #f59e0b;
    color: #f59e0b;
}

.amber-theme .icon-portal {
    background: #fffbeb;
    color: #f59e0b;
}

/* Intelligence Hub */
.intelligence-glass {
    background: rgba(255, 255, 255, 0.95);
    /* backdrop-filter: blur(12px); */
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

.accent-line.emerald {
    background: #10b981;
}

.accent-line.rose {
    background: #f43f5e;
}

.accent-line.blue {
    background: #3b82f6;
}

/* Financial Micro-UI */
.fin-metric-official {
    background: #fcfdfe;
    border: 1px solid #f1f5f9;
    border-radius: 18px;
    transition: all 0.2s;
}

.fin-metric-official:hover {
    transform: translateX(-8px);
    background: white;
    border-color: #cbd5e1;
}

.fin-icon-wrap {
    width: 44px;
    height: 44px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
}

/* Financial New Design */
.fin-key-metric .label {
    font-size: 0.75rem;
    font-weight: 800;
    color: #94a3b8;
    display: block;
    margin-bottom: 4px;
}

.fin-key-metric .value {
    font-size: 1.5rem;
    font-weight: 900;
    line-height: 1;
}

.border-t-dashed {
    border-top: 1px dashed #e2e8f0;
}

/* Modern Alerts */
.alert-modern-item {
    background: white;
    border: 1px solid #f1f5f9;
    border-radius: 12px;
    position: relative;
    overflow: hidden;
    transition: all 0.2s;
}

.alert-modern-item:hover {
    transform: translateX(-4px);
    border-color: #cbd5e1;
    box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.05);
}

.alert-side-accent {
    position: absolute;
    top: 0;
    bottom: 0;
    right: 0;
    width: 4px;
}

.alert-modern-item.danger .alert-side-accent {
    background: #f43f5e;
}

.alert-modern-item.warning .alert-side-accent {
    background: #f59e0b;
}

.alert-modern-item.info .alert-side-accent {
    background: #3b82f6;
}

.alert-icon-box {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    background: #f8fafc;
    display: flex;
    align-items: center;
    justify-content: center;
}

.alert-modern-item.danger .alert-icon-box {
    background: #fff1f2;
}

.alert-modern-item.warning .alert-icon-box {
    background: #fffbeb;
}

.alert-modern-title {
    font-size: 0.85rem;
    font-weight: 900;
    color: #1e293b;
}

.alert-time {
    font-size: 0.7rem;
    color: #94a3b8;
    font-weight: 600;
}

.alert-modern-msg {
    font-size: 0.75rem;
    color: #64748b;
    line-height: 1.4;
}

/* Ops Items Modern */
.ops-item-modern {
    background: white;
    border: 1px solid #f1f5f9;
    border-radius: 16px;
    transition: all 0.2s;
}

.ops-item-modern:hover {
    border-color: #e2e8f0;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.02);
}

.ops-icon {
    width: 44px;
    height: 44px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.ops-icon.blue-ops {
    background: #eff6ff;
}

.ops-icon.amber-ops {
    background: #fffbeb;
}

.ops-value {
    font-size: 1.25rem;
    font-weight: 900;
}

.live-indicator {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(244, 63, 94, 0.05);
    padding: 4px 12px;
    border-radius: 20px;
}

.pulse-dot {
    width: 8px;
    height: 8px;
    background: #f43f5e;
    border-radius: 50%;
    box-shadow: 0 0 10px #f43f5e;
    animation: pulse 1.5s infinite;
}

@keyframes pulse {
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

/* Responsive */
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

@media (max-width: 600px) {
    .scroll-container {
        padding: 1rem;
    }

    .branding-official {
        flex-direction: column;
        text-align: center;
    }

    .header-title {
        font-size: 1.35rem;
    }

    .official-command-dock {
        flex-direction: column;
        width: 100%;
        gap: 12px !important;
    }

    .filter-item,
    .date-dock-group,
    .dock-action-btn {
        width: 100% !important;
    }

    .intelligence-glass .pa-6,
    .intelligence-glass .pa-10 {
        padding: 16px !important;
    }
}

/* Theme Dark Overrides */
.theme-dark {
    background: #0f172a;
}

.theme-dark .official-glass-card,
.theme-dark .architecture-card,
.theme-dark .intelligence-glass,
.theme-dark .fin-metric-official,
.theme-dark .alert-icon-wrap {
    background: #1e293b;
    border-color: rgba(255, 255, 255, 0.05);
}

.theme-dark .header-title,
.theme-dark .value,
.theme-dark .text-slate-800,
.theme-dark .text-slate-700 {
    color: white !important;
}

.theme-dark .bg-slate-50 {
    background: rgba(255, 255, 255, 0.05) !important;
}
</style>
