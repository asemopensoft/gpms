<template>
  <!-- added by samer -->
  <!--  بداية التطبيق -->
  <v-app :theme="state?.theme?.name_en">
    <v-locale-provider :rtl="$i18n.locale === 'ar' ? true : false">
      <div id="appViews">
        <router-view />
      </div>
      <v-theme-provider class="pa-5" theme="lightTheme" style="z-index: 10000">
        <div class="print-continer" style="backgroundcolor: red !important">
          <table class="page-report">
            <thead>
              <tr>
                <td>
                  <div class="page-header">
                    <preview-content-html :items="header_page" />
                  </div>
                </td>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>
                  <div class="page-body">
                    <div id="printView"></div>
                  </div>
                </td>
              </tr>
            </tbody>
            <tfoot>
              <tr>
                <td>
                  <div class="page-footer">
                    <preview-content-html :items="footer_page" />
                  </div>
                </td>
              </tr>
            </tfoot>
          </table>
        </div>
        <!-- <div class="only-print">
          <div class="page-report">
            <div class="header-report">
              <preview-content-html :items="header_page" />
            </div>
            <div class="body" id="printView"></div>
            <div class="footer-report">
              <preview-content-html :items="footer_page" />
            </div>
          </div> -->
        <!-- <table class="print-layout-table">
            <thead>
              <tr>
                <td>
                  <header>
                    <preview-content-html :items="header_page" />
                  </header>
                </td>
              </tr>
            </thead>

            <tbody>
              <tr>
                <td>
                  <main class="main-report">
                    <div id="printView"></div>
                  </main>
                </td>
              </tr>
            </tbody>

            <tfoot>
              <tr>
                <td>
                  <div class="footer-spacer-block">
                    <preview-content-html :items="footer_page" />
                  </div>
                </td>
              </tr>
            </tfoot>
          </table> -->
        <!-- <footer class="report-footer text-center align-center justify-center">
            
          </footer> -->
      </v-theme-provider>
    </v-locale-provider>
  </v-app>
  <alert
    v-if="state.alert"
    v-model="state.alert"
    :details="state.alert_details"
    class="text-white"
  />
</template>
<script setup>
import { ref, computed, onMounted, watch } from "vue";
import { state } from "@/../src/store/state";

import { useHeaderFooterStore } from "./stores/headerFooterStore";

const headerFooterStore = useHeaderFooterStore();

const header_page = computed(() => {
  return JSON.parse(headerFooterStore?.headerFooterData?.header || "[]");
});
const footer_page = computed(() => {
  return JSON.parse(headerFooterStore?.headerFooterData?.footer || "[]");
});
</script>

<style>
html {
  overflow: hidden;
}

@media print {
  @page {
    size: auto;
    margin: 0mm;
  }
  #printView {
    z-index: 999999;
  }

  #appViews,
  .v-overlay-container,
  .v-overlay,
  .v-dialog {
    display: none !important;
    visibility: hidden !important;
  }

  html,
  body,
  .print-continer {
    height: auto !important;
    overflow: visible !important;
    /* max-height: none !important; */
    margin: 0;
    padding: 0;
    width: 100% !important;
    box-sizing: border-box;
  }
  .page-report {
    width: 100% !important;
    max-width: 100% !important;
    table-layout: fixed;
    border-collapse: collapse;
    padding: 5px;
  }
  .page-header {
    border-bottom: 0.5px solid;
  }
  .page-body {
    padding: 2px;
  }
  .page-report thead td,
  .page-report tbody td,
  .page-report tfoot td {
    width: 100% !important;
    box-sizing: border-box;
  }
  thead {
    display: table-header-group;
  }
  tfoot {
    display: table-header-group;
  }
  tbody tr,
  .prevent-split {
    page-break-inside: avoid;
    break-inside: avoid;
  }
}

.page-header {
  width: 100% !important;
}
</style>
