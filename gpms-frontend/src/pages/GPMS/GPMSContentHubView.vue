<template>
  <div class="gpms-content-hub-view gpms-page" :dir="$i18n.locale === 'ar' ? 'rtl' : 'ltr'">
    <GPMSPageHeader
      :title="$t('gpms.contentHub.title')"
      :description="$t('gpms.contentHub.description')"
      icon="mdi-bulletin-board"
      show-refresh
      :loading="loading"
      @refresh="fetchActiveTabData"
    >
      <v-tabs
        v-model="activeTab"
        color="primary"
        align-tabs="start"
        show-arrows="always"
        density="compact"
        class="gpms-hub-tabs"
        @update:model-value="onTabChange"
      >
        <v-tab value="announcements" class="font-weight-bold">
          <v-icon start size="17">mdi-bullhorn-outline</v-icon>
          {{ $t('gpms.contentHub.tabs.announcements') }}
        </v-tab>
        <v-tab value="inquiries" class="font-weight-bold">
          <v-icon start size="17">mdi-email-outline</v-icon>
          {{ $t('gpms.contentHub.tabs.inquiries') }}
          <v-chip
            v-if="pendingInquiriesCount > 0"
            size="x-small"
            color="warning"
            variant="tonal"
            label
            class="ms-2 font-weight-bold"
          >
            {{ pendingInquiriesCount }}
          </v-chip>
        </v-tab>
        <v-tab value="pages" class="font-weight-bold">
          <v-icon start size="17">mdi-file-document-edit-outline</v-icon>
          {{ $t('gpms.contentHub.tabs.pages') }}
        </v-tab>
        <v-tab value="roadmap" class="font-weight-bold">
          <v-icon start size="17">mdi-timeline-text-outline</v-icon>
          {{ $t('gpms.contentHub.tabs.roadmap') }}
        </v-tab>
        <v-tab value="faqCategories" class="font-weight-bold">
          <v-icon start size="17">mdi-frequently-asked-questions</v-icon>
          {{ $t('gpms.contentHub.tabs.faqCategories') }}
        </v-tab>
        <v-tab value="servicesEcosystem" class="font-weight-bold">
          <v-icon start size="17">mdi-hubspot</v-icon>
          {{ $t('gpms.contentHub.tabs.servicesEcosystem') }}
        </v-tab>
        <v-tab value="trackSpecs" class="font-weight-bold">
          <v-icon start size="17">mdi-link-variant</v-icon>
          {{ $t('gpms.contentHub.tabs.trackSpecs') }}
        </v-tab>
      </v-tabs>
    </GPMSPageHeader>

    <GPMSErrorState
      v-if="loadError"
      :title="$t('gpms.contentHub.fetchError')"
      :loading="loading"
      @retry="fetchActiveTabData"
    />

    <v-row v-else-if="loading && !initializedTabs[activeTab]">
      <v-col v-for="i in 2" :key="i" cols="12">
        <v-skeleton-loader type="article" class="rounded-lg border" />
      </v-col>
    </v-row>

    <!-- TAB 1: ANNOUNCEMENTS -->
    <v-card v-else-if="activeTab === 'announcements'" class="gpms-card pa-4" elevation="0">
      <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-4">
        <span class="gpms-section-heading">
          <v-icon size="18">mdi-bullhorn-outline</v-icon>
          {{ $t('gpms.contentHub.tabs.announcements') }} ({{ announcements.length }})
        </span>
        <v-btn color="primary" variant="flat" size="small" rounded="lg" prepend-icon="mdi-plus" class="font-weight-bold" @click="openAnnouncementDialog()">
          {{ $t('gpms.contentHub.addAnnouncementBtn') }}
        </v-btn>
      </div>

      <div v-if="announcements.length === 0" class="gpms-inner-panel text-center py-8 text-medium-emphasis">
        {{ $t('gpms.common.noData') }}
      </div>
      <div v-else class="gpms-table-scroll border rounded-lg">
        <v-table density="comfortable">
          <thead>
            <tr>
              <th>{{ $t('gpms.contentHub.colTitle') }}</th>
              <th>{{ $t('gpms.common.status') }}</th>
              <th>{{ $t('gpms.contentHub.colExpiresAt') }}</th>
              <th class="text-end">{{ $t('gpms.common.actions') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in announcements" :key="item.id">
              <td>
                <div class="font-weight-bold">{{ pickLocalized(item, 'title', $i18n.locale) }}</div>
                <div class="text-caption text-medium-emphasis text-truncate" style="max-width: 420px;">
                  {{ pickLocalized(item, 'body', $i18n.locale) }}
                </div>
              </td>
              <td>
                <v-chip size="x-small" :color="item.is_published ? 'success' : 'secondary'" variant="tonal" label class="font-weight-bold">
                  {{ item.is_published ? $t('gpms.common.published') : $t('gpms.common.draft') }}
                </v-chip>
              </td>
              <td class="gpms-date">{{ formatStandardDate(item.expires_at) }}</td>
              <td class="text-end">
                <v-btn icon="mdi-pencil-outline" size="x-small" variant="text" color="primary" :aria-label="$t('gpms.common.edit')" @click="openAnnouncementDialog(item)" />
                <v-btn icon="mdi-delete-outline" size="x-small" variant="text" color="error" :aria-label="$t('gpms.common.delete')" @click="confirmDelete('gpms/announcement/', item.id, fetchAnnouncements)" />
              </td>
            </tr>
          </tbody>
        </v-table>
      </div>
    </v-card>

    <!-- TAB 2: CONTACT INQUIRIES INBOX -->
    <v-card v-else-if="activeTab === 'inquiries'" class="gpms-card pa-4" elevation="0">
      <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-4">
        <span class="gpms-section-heading">
          <v-icon size="18">mdi-email-outline</v-icon>
          {{ $t('gpms.contentHub.tabs.inquiries') }} ({{ inquiries.length }})
        </span>
      </div>

      <div v-if="inquiries.length === 0" class="gpms-inner-panel text-center py-8 text-medium-emphasis">
        {{ $t('gpms.common.noData') }}
      </div>
      <v-row v-else dense>
        <v-col v-for="inq in inquiries" :key="inq.id" cols="12" lg="6">
          <v-card class="gpms-card h-100 d-flex flex-column pa-4" elevation="0">
            <div class="gpms-card-header mb-2">
              <div class="min-w-0">
                <div class="font-weight-bold text-body-1">{{ inq.name }}</div>
                <div class="text-caption text-medium-emphasis gpms-ltr-token">{{ inq.email }}</div>
              </div>
              <v-chip
                size="x-small"
                :color="inq.status === 'replied' ? 'success' : 'warning'"
                variant="tonal"
                label
                class="font-weight-bold"
              >
                {{ inq.status === 'replied' ? $t('gpms.contentHub.inquiryReplied') : $t('gpms.contentHub.inquiryPending') }}
              </v-chip>
            </div>
            <div class="text-caption text-medium-emphasis mb-2">
              <span v-if="inq.university">{{ inq.university }} · </span>
              <span>{{ inq.inquiry_type }}</span>
              <span> · {{ formatStandardDate(inq.created_at) }}</span>
            </div>
            <div class="gpms-inner-panel text-body-2 mb-3">{{ inq.message }}</div>
            <div v-if="inq.reply" class="gpms-review-record gpms-review-record--success mb-3">
              <v-icon size="16" color="success" class="flex-shrink-0 mt-1">mdi-reply</v-icon>
              <div class="min-w-0">
                <div class="text-caption font-weight-bold text-success">
                  {{ inq.replied_by_name || $t('gpms.common.system') }} · {{ formatStandardDate(inq.replied_at) }}
                </div>
                <div class="text-body-2">{{ inq.reply }}</div>
              </div>
            </div>
            <div class="mt-auto d-flex justify-end">
              <v-btn
                color="primary"
                variant="tonal"
                size="small"
                rounded="lg"
                prepend-icon="mdi-reply-outline"
                class="font-weight-bold"
                @click="openReplyDialog(inq)"
              >
                {{ inq.reply ? $t('gpms.contentHub.updateReplyBtn') : $t('gpms.contentHub.replyBtn') }}
              </v-btn>
            </div>
          </v-card>
        </v-col>
      </v-row>
    </v-card>

    <!-- TAB 3: CONTENT PAGES -->
    <v-card v-else-if="activeTab === 'pages'" class="gpms-card pa-4" elevation="0">
      <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-4">
        <span class="gpms-section-heading">
          <v-icon size="18">mdi-file-document-edit-outline</v-icon>
          {{ $t('gpms.contentHub.tabs.pages') }} ({{ contentPages.length }})
        </span>
        <v-btn color="primary" variant="flat" size="small" rounded="lg" prepend-icon="mdi-plus" class="font-weight-bold" @click="openPageDialog()">
          {{ $t('gpms.contentHub.addPageBtn') }}
        </v-btn>
      </div>

      <div v-if="contentPages.length === 0" class="gpms-inner-panel text-center py-8 text-medium-emphasis">
        {{ $t('gpms.common.noData') }}
      </div>
      <div v-else class="gpms-table-scroll border rounded-lg">
        <v-table density="comfortable">
          <thead>
            <tr>
              <th>{{ $t('gpms.contentHub.colSlug') }}</th>
              <th>{{ $t('gpms.contentHub.colTitle') }}</th>
              <th>{{ $t('gpms.common.status') }}</th>
              <th class="text-end">{{ $t('gpms.common.actions') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in contentPages" :key="p.id">
              <td class="font-mono gpms-ltr-token">{{ p.slug }}</td>
              <td class="font-weight-bold">{{ pickLocalized(p, 'title', $i18n.locale) }}</td>
              <td>
                <v-chip size="x-small" :color="p.is_published ? 'success' : 'secondary'" variant="tonal" label class="font-weight-bold">
                  {{ p.is_published ? $t('gpms.common.published') : $t('gpms.common.draft') }}
                </v-chip>
              </td>
              <td class="text-end">
                <v-btn icon="mdi-pencil-outline" size="x-small" variant="text" color="primary" :aria-label="$t('gpms.common.edit')" @click="openPageDialog(p)" />
                <v-btn icon="mdi-delete-outline" size="x-small" variant="text" color="error" :aria-label="$t('gpms.common.delete')" @click="confirmDelete('gpms/content-page/', p.id, fetchContentPages)" />
              </td>
            </tr>
          </tbody>
        </v-table>
      </div>
    </v-card>

    <!-- TAB 4: ROADMAP TEMPLATES, MASTER PHASES & YEARLY PHASE DATES -->
    <div v-else-if="activeTab === 'roadmap'" class="d-flex flex-column ga-4">
      <!-- 4A. Templates -->
      <v-card class="gpms-card pa-4" elevation="0">
        <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-3">
          <span class="gpms-section-heading">
            <v-icon size="18">mdi-file-tree-outline</v-icon>
            {{ $t('gpms.contentHub.roadmapTemplatesTitle') }} ({{ roadmapTemplates.length }})
          </span>
          <v-btn color="primary" variant="flat" size="small" rounded="lg" prepend-icon="mdi-plus" class="font-weight-bold" @click="openTemplateDialog()">
            {{ $t('gpms.contentHub.addTemplateBtn') }}
          </v-btn>
        </div>
        <div v-if="roadmapTemplates.length === 0" class="gpms-inner-panel text-center py-6 text-medium-emphasis">
          {{ $t('gpms.common.noData') }}
        </div>
        <div v-else class="gpms-table-scroll border rounded-lg">
          <v-table density="compact">
            <thead>
              <tr>
                <th>{{ $t('gpms.contentHub.colTitle') }}</th>
                <th>{{ $t('gpms.contentHub.colOutputType') }}</th>
                <th>{{ $t('gpms.contentHub.colTrack') }}</th>
                <th class="text-center">{{ $t('gpms.contentHub.colDefault') }}</th>
                <th class="text-end">{{ $t('gpms.common.actions') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="tpl in roadmapTemplates" :key="tpl.id">
                <td class="font-weight-bold">{{ tpl.title_ar }}</td>
                <td>{{ tpl.output_type_name || $t('gpms.common.general') }}</td>
                <td>{{ tpl.track_name || $t('gpms.common.general') }}</td>
                <td class="text-center">
                  <v-chip v-if="tpl.is_default" size="x-small" color="success" variant="tonal" label>{{ $t('gpms.contentHub.defaultBadge') }}</v-chip>
                  <span v-else class="text-medium-emphasis">—</span>
                </td>
                <td class="text-end">
                  <v-btn icon="mdi-pencil-outline" size="x-small" variant="text" color="primary" :aria-label="$t('gpms.common.edit')" @click="openTemplateDialog(tpl)" />
                  <v-btn icon="mdi-delete-outline" size="x-small" variant="text" color="error" :aria-label="$t('gpms.common.delete')" @click="confirmDelete('gpms/roadmap-template/', tpl.id, fetchRoadmapData)" />
                </td>
              </tr>
            </tbody>
          </v-table>
        </div>
      </v-card>

      <!-- 4B. Master Phases -->
      <v-card class="gpms-card pa-4" elevation="0">
        <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-3">
          <span class="gpms-section-heading">
            <v-icon size="18">mdi-format-list-numbered</v-icon>
            {{ $t('gpms.contentHub.masterPhasesTitle') }} ({{ masterPhases.length }})
          </span>
          <v-btn color="primary" variant="tonal" size="small" rounded="lg" prepend-icon="mdi-plus" class="font-weight-bold" @click="openMasterPhaseDialog()">
            {{ $t('gpms.contentHub.addMasterPhaseBtn') }}
          </v-btn>
        </div>
        <div v-if="masterPhases.length === 0" class="gpms-inner-panel text-center py-6 text-medium-emphasis">
          {{ $t('gpms.common.noData') }}
        </div>
        <div v-else class="gpms-table-scroll border rounded-lg">
          <v-table density="compact">
            <thead>
              <tr>
                <th>{{ $t('gpms.common.orderLabel') }}</th>
                <th>{{ $t('gpms.contentHub.colPhaseLabel') }}</th>
                <th>{{ $t('gpms.contentHub.colTitle') }}</th>
                <th>{{ $t('gpms.contentHub.colGoal') }}</th>
                <th class="text-end">{{ $t('gpms.common.actions') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="ph in masterPhases" :key="ph.id">
                <td class="font-weight-bold">{{ ph.order }}</td>
                <td><v-chip size="x-small" color="primary" variant="tonal" label>{{ ph.phase_label }}</v-chip></td>
                <td class="font-weight-bold">{{ ph.title_ar }}</td>
                <td class="text-caption text-medium-emphasis">{{ ph.goal || '—' }}</td>
                <td class="text-end">
                  <v-btn icon="mdi-pencil-outline" size="x-small" variant="text" color="primary" :aria-label="$t('gpms.common.edit')" @click="openMasterPhaseDialog(ph)" />
                  <v-btn icon="mdi-delete-outline" size="x-small" variant="text" color="error" :aria-label="$t('gpms.common.delete')" @click="confirmDelete('gpms/roadmap-phase/', ph.id, fetchRoadmapData)" />
                </td>
              </tr>
            </tbody>
          </v-table>
        </div>
      </v-card>

      <!-- 4C. Yearly Phase Dates -->
      <v-card class="gpms-card pa-4" elevation="0">
        <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-3">
          <span class="gpms-section-heading">
            <v-icon size="18">mdi-calendar-range</v-icon>
            {{ $t('gpms.contentHub.yearlyPhasesTitle') }} ({{ yearlyPhases.length }})
          </span>
        </div>
        <div v-if="yearlyPhases.length === 0" class="gpms-inner-panel text-center py-6 text-medium-emphasis">
          {{ $t('gpms.common.noData') }}
        </div>
        <div v-else class="gpms-table-scroll border rounded-lg">
          <v-table density="compact">
            <thead>
              <tr>
                <th>{{ $t('gpms.contentHub.colPhaseLabel') }}</th>
                <th>{{ $t('gpms.contentHub.colTitle') }}</th>
                <th>{{ $t('gpms.contentHub.colStartDate') }}</th>
                <th>{{ $t('gpms.contentHub.colEndDate') }}</th>
                <th class="text-end">{{ $t('gpms.common.actions') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="yp in yearlyPhases" :key="yp.id">
                <td><v-chip size="x-small" color="info" variant="tonal" label>{{ yp.phase_label }}</v-chip></td>
                <td class="font-weight-bold">{{ yp.title_ar }}</td>
                <td class="gpms-date">{{ formatStandardDate(yp.start_date) }}</td>
                <td class="gpms-date">{{ formatStandardDate(yp.end_date) }}</td>
                <td class="text-end">
                  <v-btn
                    size="x-small"
                    variant="tonal"
                    color="primary"
                    prepend-icon="mdi-calendar-edit"
                    rounded="lg"
                    @click="openYearlyPhaseDialog(yp)"
                  >
                    {{ $t('gpms.common.edit') }}
                  </v-btn>
                </td>
              </tr>
            </tbody>
          </v-table>
        </div>
      </v-card>
    </div>

    <!-- TAB 5: FAQ CATEGORIES -->
    <v-card v-else-if="activeTab === 'faqCategories'" class="gpms-card pa-4" elevation="0">
      <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-4">
        <span class="gpms-section-heading">
          <v-icon size="18">mdi-frequently-asked-questions</v-icon>
          {{ $t('gpms.contentHub.tabs.faqCategories') }} ({{ faqCategories.length }})
        </span>
        <v-btn color="primary" variant="flat" size="small" rounded="lg" prepend-icon="mdi-plus" class="font-weight-bold" @click="openFaqCatDialog()">
          {{ $t('gpms.contentHub.addFaqCatBtn') }}
        </v-btn>
      </div>
      <div v-if="faqCategories.length === 0" class="gpms-inner-panel text-center py-8 text-medium-emphasis">
        {{ $t('gpms.common.noData') }}
      </div>
      <div v-else class="gpms-table-scroll border rounded-lg">
        <v-table density="comfortable">
          <thead>
            <tr>
              <th>{{ $t('gpms.common.orderLabel') }}</th>
              <th>{{ $t('gpms.contentHub.colNameAr') }}</th>
              <th>{{ $t('gpms.contentHub.colNameEn') }}</th>
              <th class="text-end">{{ $t('gpms.common.actions') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="cat in faqCategories" :key="cat.id">
              <td class="font-weight-bold">{{ cat.order }}</td>
              <td class="font-weight-bold">{{ cat.name_ar }}</td>
              <td>{{ cat.name_en || '—' }}</td>
              <td class="text-end">
                <v-btn icon="mdi-pencil-outline" size="x-small" variant="text" color="primary" :aria-label="$t('gpms.common.edit')" @click="openFaqCatDialog(cat)" />
                <v-btn icon="mdi-delete-outline" size="x-small" variant="text" color="error" :aria-label="$t('gpms.common.delete')" @click="confirmDelete('gpms/faq-category/', cat.id, fetchFaqCategories)" />
              </td>
            </tr>
          </tbody>
        </v-table>
      </div>
    </v-card>

    <!-- TAB 6: SHARED SERVICES & ECOSYSTEM NODES -->
    <div v-else-if="activeTab === 'servicesEcosystem'" class="d-flex flex-column ga-4">
      <!-- 6A. Shared Services -->
      <v-card class="gpms-card pa-4" elevation="0">
        <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-3">
          <span class="gpms-section-heading">
            <v-icon size="18">mdi-briefcase-outline</v-icon>
            {{ $t('gpms.contentHub.sharedServicesTitle') }} ({{ sharedServices.length }})
          </span>
          <v-btn color="primary" variant="flat" size="small" rounded="lg" prepend-icon="mdi-plus" class="font-weight-bold" @click="openServiceDialog()">
            {{ $t('gpms.contentHub.addServiceBtn') }}
          </v-btn>
        </div>
        <div v-if="sharedServices.length === 0" class="gpms-inner-panel text-center py-6 text-medium-emphasis">
          {{ $t('gpms.common.noData') }}
        </div>
        <div v-else class="gpms-table-scroll border rounded-lg">
          <v-table density="compact">
            <thead>
              <tr>
                <th>{{ $t('gpms.common.orderLabel') }}</th>
                <th>{{ $t('gpms.contentHub.colTitle') }}</th>
                <th>{{ $t('gpms.contentHub.colType') }}</th>
                <th class="text-end">{{ $t('gpms.common.actions') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="srv in sharedServices" :key="srv.id">
                <td class="font-weight-bold">{{ srv.order }}</td>
                <td>
                  <div class="font-weight-bold">{{ pickLocalized(srv, 'name', $i18n.locale) }}</div>
                  <div class="text-caption text-medium-emphasis">{{ srv.description || '' }}</div>
                </td>
                <td>
                  <v-chip size="x-small" :color="srv.is_future ? 'info' : 'success'" variant="tonal" label>
                    {{ srv.is_future ? $t('gpms.contentHub.futureServiceBadge') : $t('gpms.contentHub.currentServiceBadge') }}
                  </v-chip>
                </td>
                <td class="text-end">
                  <v-btn icon="mdi-pencil-outline" size="x-small" variant="text" color="primary" :aria-label="$t('gpms.common.edit')" @click="openServiceDialog(srv)" />
                  <v-btn icon="mdi-delete-outline" size="x-small" variant="text" color="error" :aria-label="$t('gpms.common.delete')" @click="confirmDelete('gpms/shared-service/', srv.id, fetchServicesEcosystem)" />
                </td>
              </tr>
            </tbody>
          </v-table>
        </div>
      </v-card>

      <!-- 6B. Ecosystem Nodes -->
      <v-card class="gpms-card pa-4" elevation="0">
        <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-3">
          <span class="gpms-section-heading">
            <v-icon size="18">mdi-hubspot</v-icon>
            {{ $t('gpms.contentHub.ecosystemNodesTitle') }} ({{ ecosystemNodes.length }})
          </span>
          <v-btn color="primary" variant="tonal" size="small" rounded="lg" prepend-icon="mdi-plus" class="font-weight-bold" @click="openNodeDialog()">
            {{ $t('gpms.contentHub.addNodeBtn') }}
          </v-btn>
        </div>
        <div v-if="ecosystemNodes.length === 0" class="gpms-inner-panel text-center py-6 text-medium-emphasis">
          {{ $t('gpms.common.noData') }}
        </div>
        <div v-else class="gpms-table-scroll border rounded-lg">
          <v-table density="compact">
            <thead>
              <tr>
                <th>{{ $t('gpms.common.orderLabel') }}</th>
                <th>{{ $t('gpms.contentHub.colTitle') }}</th>
                <th>{{ $t('gpms.contentHub.colType') }}</th>
                <th class="text-end">{{ $t('gpms.common.actions') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="node in ecosystemNodes" :key="node.id">
                <td class="font-weight-bold">{{ node.order }}</td>
                <td>
                  <div class="font-weight-bold">{{ node.name }}</div>
                  <div class="text-caption text-medium-emphasis">{{ node.description || '' }}</div>
                </td>
                <td><v-chip size="x-small" color="primary" variant="tonal" label>{{ node.node_type }}</v-chip></td>
                <td class="text-end">
                  <v-btn icon="mdi-pencil-outline" size="x-small" variant="text" color="primary" :aria-label="$t('gpms.common.edit')" @click="openNodeDialog(node)" />
                  <v-btn icon="mdi-delete-outline" size="x-small" variant="text" color="error" :aria-label="$t('gpms.common.delete')" @click="confirmDelete('gpms/ecosystem-node/', node.id, fetchServicesEcosystem)" />
                </td>
              </tr>
            </tbody>
          </v-table>
        </div>
      </v-card>
    </div>

    <!-- TAB 7: TRACK SPECIALIZATIONS -->
    <v-card v-else class="gpms-card pa-4" elevation="0">
      <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-4">
        <span class="gpms-section-heading">
          <v-icon size="18">mdi-link-variant</v-icon>
          {{ $t('gpms.contentHub.tabs.trackSpecs') }} ({{ trackSpecs.length }})
        </span>
        <v-btn color="primary" variant="flat" size="small" rounded="lg" prepend-icon="mdi-plus" class="font-weight-bold" @click="openTrackSpecDialog()">
          {{ $t('gpms.contentHub.addTrackSpecBtn') }}
        </v-btn>
      </div>
      <div v-if="trackSpecs.length === 0" class="gpms-inner-panel text-center py-8 text-medium-emphasis">
        {{ $t('gpms.common.noData') }}
      </div>
      <div v-else class="gpms-table-scroll border rounded-lg">
        <v-table density="comfortable">
          <thead>
            <tr>
              <th>{{ $t('gpms.contentHub.colTrack') }}</th>
              <th>{{ $t('gpms.contentHub.colSpecialization') }}</th>
              <th class="text-center">{{ $t('gpms.contentHub.colPrimary') }}</th>
              <th class="text-end">{{ $t('gpms.common.actions') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="ts in trackSpecs" :key="ts.id">
              <td class="font-weight-bold">{{ getTrackName(ts.fk_track) }}</td>
              <td>{{ ts.specialization_name_ar || getSpecName(ts.fk_ums_specialization_id) }}</td>
              <td class="text-center">
                <v-chip size="x-small" :color="ts.is_primary ? 'success' : 'secondary'" variant="tonal" label>
                  {{ ts.is_primary ? $t('gpms.contentHub.primaryBadge') : $t('gpms.contentHub.secondaryBadge') }}
                </v-chip>
              </td>
              <td class="text-end">
                <v-btn icon="mdi-delete-outline" size="x-small" variant="text" color="error" :aria-label="$t('gpms.common.delete')" @click="confirmDelete('gpms/track-specialization/', ts.id, fetchTrackSpecs)" />
              </td>
            </tr>
          </tbody>
        </v-table>
      </div>
    </v-card>

    <!-- SHARED CRUD DIALOGS (OpenSoft Core CustomDialog) -->
    <!-- 1. Announcement -->
    <custom-dialog v-model="announcementDialog" :title="$t('gpms.contentHub.announcementDialogTitle')" width="620" height="auto">
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">{{ dialogError }}</v-alert>
      <v-text-field v-model="announcementForm.title_ar" :label="$t('gpms.contentHub.titleArLabel')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-text-field v-model="announcementForm.title_en" :label="$t('gpms.contentHub.titleEnLabel')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-textarea v-model="announcementForm.body_ar" :label="$t('gpms.contentHub.bodyArLabel')" variant="outlined" density="compact" rows="3" rounded="lg" class="mb-3" />
      <v-textarea v-model="announcementForm.body_en" :label="$t('gpms.contentHub.bodyEnLabel')" variant="outlined" density="compact" rows="2" rounded="lg" class="mb-3" />
      <v-row dense align="center">
        <v-col cols="12" sm="6">
          <v-text-field v-model="announcementForm.expires_at" :label="$t('gpms.contentHub.colExpiresAt')" type="date" variant="outlined" density="compact" rounded="lg" />
        </v-col>
        <v-col cols="12" sm="6">
          <v-switch v-model="announcementForm.is_published" :label="$t('gpms.common.published')" color="success" hide-details inset />
        </v-col>
      </v-row>
      <template #actions>
        <v-btn variant="text" @click="announcementDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="saveAnnouncement">{{ $t('gpms.common.save') }}</v-btn>
      </template>
    </custom-dialog>

    <!-- 2. Reply Inquiry -->
    <custom-dialog v-model="replyDialog" :title="$t('gpms.contentHub.replyDialogTitle')" width="560" height="auto">
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">{{ dialogError }}</v-alert>
      <div v-if="selectedInquiry" class="gpms-inner-panel mb-3 text-body-2">
        <div class="font-weight-bold mb-1">{{ selectedInquiry.name }} ({{ selectedInquiry.email }})</div>
        <div>{{ selectedInquiry.message }}</div>
      </div>
      <v-textarea v-model="replyText" :label="$t('gpms.contentHub.replyTextLabel')" variant="outlined" density="compact" rows="4" rounded="lg" />
      <template #actions>
        <v-btn variant="text" @click="replyDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="submitInquiryReply">{{ $t('gpms.contentHub.sendReplyBtn') }}</v-btn>
      </template>
    </custom-dialog>

    <!-- 3. Content Page -->
    <custom-dialog v-model="pageDialog" :title="$t('gpms.contentHub.pageDialogTitle')" width="660" height="auto">
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">{{ dialogError }}</v-alert>
      <v-row dense>
        <v-col cols="12" sm="6">
          <v-text-field v-model="pageForm.slug" :label="$t('gpms.contentHub.colSlug')" placeholder="about-gpms" variant="outlined" density="compact" rounded="lg" class="mb-3" />
        </v-col>
        <v-col cols="12" sm="6">
          <v-switch v-model="pageForm.is_published" :label="$t('gpms.common.published')" color="success" hide-details inset />
        </v-col>
      </v-row>
      <v-text-field v-model="pageForm.title_ar" :label="$t('gpms.contentHub.titleArLabel')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-text-field v-model="pageForm.title_en" :label="$t('gpms.contentHub.titleEnLabel')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-textarea v-model="pageForm.content_ar" :label="$t('gpms.contentHub.contentArLabel')" variant="outlined" density="compact" rows="4" rounded="lg" class="mb-3" />
      <v-textarea v-model="pageForm.content_en" :label="$t('gpms.contentHub.contentEnLabel')" variant="outlined" density="compact" rows="3" rounded="lg" />
      <template #actions>
        <v-btn variant="text" @click="pageDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="saveContentPage">{{ $t('gpms.common.save') }}</v-btn>
      </template>
    </custom-dialog>

    <!-- 4A. Roadmap Template -->
    <custom-dialog v-model="templateDialog" :title="$t('gpms.contentHub.roadmapTemplatesTitle')" width="560" height="auto">
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">{{ dialogError }}</v-alert>
      <v-text-field v-model="templateForm.title_ar" :label="$t('gpms.contentHub.titleArLabel')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-select v-model="templateForm.fk_output_type" :items="outputTypes" :item-title="(o) => pickLocalized(o, 'name', $i18n.locale)" item-value="id" :label="$t('gpms.contentHub.colOutputType')" clearable variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-select v-model="templateForm.fk_track" :items="projectTracks" :item-title="(t) => pickLocalized(t, 'name', $i18n.locale)" item-value="id" :label="$t('gpms.contentHub.colTrack')" clearable variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-switch v-model="templateForm.is_default" :label="$t('gpms.contentHub.colDefault')" color="success" hide-details inset />
      <template #actions>
        <v-btn variant="text" @click="templateDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="saveTemplate">{{ $t('gpms.common.save') }}</v-btn>
      </template>
    </custom-dialog>

    <!-- 4B. Master Phase -->
    <custom-dialog v-model="masterPhaseDialog" :title="$t('gpms.contentHub.masterPhasesTitle')" width="600" height="auto">
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">{{ dialogError }}</v-alert>
      <v-select v-model="masterPhaseForm.fk_template" :items="roadmapTemplates" item-title="title_ar" item-value="id" :label="$t('gpms.contentHub.roadmapTemplatesTitle')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-row dense>
        <v-col cols="8">
          <v-text-field v-model="masterPhaseForm.phase_label" :label="$t('gpms.contentHub.colPhaseLabel')" placeholder="P1" variant="outlined" density="compact" rounded="lg" class="mb-3" />
        </v-col>
        <v-col cols="4">
          <v-text-field v-model.number="masterPhaseForm.order" :label="$t('gpms.common.orderLabel')" type="number" min="0" variant="outlined" density="compact" rounded="lg" class="mb-3" />
        </v-col>
      </v-row>
      <v-text-field v-model="masterPhaseForm.title_ar" :label="$t('gpms.contentHub.titleArLabel')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-textarea v-model="masterPhaseForm.goal" :label="$t('gpms.contentHub.colGoal')" variant="outlined" density="compact" rows="2" rounded="lg" />
      <template #actions>
        <v-btn variant="text" @click="masterPhaseDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="saveMasterPhase">{{ $t('gpms.common.save') }}</v-btn>
      </template>
    </custom-dialog>

    <!-- 4C. Yearly Phase Dates -->
    <custom-dialog v-model="yearlyPhaseDialog" :title="$t('gpms.contentHub.yearlyPhasesTitle')" width="560" height="auto">
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">{{ dialogError }}</v-alert>
      <v-text-field v-model="yearlyPhaseForm.title_ar" :label="$t('gpms.contentHub.titleArLabel')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-row dense>
        <v-col cols="12" sm="6">
          <v-text-field v-model="yearlyPhaseForm.start_date" :label="$t('gpms.contentHub.colStartDate')" type="date" variant="outlined" density="compact" rounded="lg" class="mb-3" />
        </v-col>
        <v-col cols="12" sm="6">
          <v-text-field v-model="yearlyPhaseForm.end_date" :label="$t('gpms.contentHub.colEndDate')" type="date" variant="outlined" density="compact" rounded="lg" class="mb-3" />
        </v-col>
      </v-row>
      <v-textarea v-model="yearlyPhaseForm.goal" :label="$t('gpms.contentHub.colGoal')" variant="outlined" density="compact" rows="3" rounded="lg" />
      <template #actions>
        <v-btn variant="text" @click="yearlyPhaseDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="saveYearlyPhase">{{ $t('gpms.common.save') }}</v-btn>
      </template>
    </custom-dialog>

    <!-- 5. FAQ Category -->
    <custom-dialog v-model="faqCatDialog" :title="$t('gpms.contentHub.tabs.faqCategories')" width="520" height="auto">
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">{{ dialogError }}</v-alert>
      <v-text-field v-model="faqCatForm.name_ar" :label="$t('gpms.contentHub.colNameAr')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-text-field v-model="faqCatForm.name_en" :label="$t('gpms.contentHub.colNameEn')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-text-field v-model.number="faqCatForm.order" :label="$t('gpms.common.orderLabel')" type="number" min="0" variant="outlined" density="compact" rounded="lg" />
      <template #actions>
        <v-btn variant="text" @click="faqCatDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="saveFaqCat">{{ $t('gpms.common.save') }}</v-btn>
      </template>
    </custom-dialog>

    <!-- 6A. Shared Service -->
    <custom-dialog v-model="serviceDialog" :title="$t('gpms.contentHub.sharedServicesTitle')" width="560" height="auto">
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">{{ dialogError }}</v-alert>
      <v-text-field v-model="serviceForm.name_ar" :label="$t('gpms.contentHub.colNameAr')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-text-field v-model="serviceForm.name_en" :label="$t('gpms.contentHub.colNameEn')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-textarea v-model="serviceForm.description" :label="$t('gpms.contentHub.descriptionLabel')" variant="outlined" density="compact" rows="2" rounded="lg" class="mb-3" />
      <v-row dense align="center">
        <v-col cols="6">
          <v-text-field v-model.number="serviceForm.order" :label="$t('gpms.common.orderLabel')" type="number" min="0" variant="outlined" density="compact" rounded="lg" />
        </v-col>
        <v-col cols="6">
          <v-switch v-model="serviceForm.is_future" :label="$t('gpms.contentHub.futureServiceBadge')" color="info" hide-details inset />
        </v-col>
      </v-row>
      <template #actions>
        <v-btn variant="text" @click="serviceDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="saveService">{{ $t('gpms.common.save') }}</v-btn>
      </template>
    </custom-dialog>

    <!-- 6B. Ecosystem Node -->
    <custom-dialog v-model="nodeDialog" :title="$t('gpms.contentHub.ecosystemNodesTitle')" width="560" height="auto">
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">{{ dialogError }}</v-alert>
      <v-text-field v-model="nodeForm.name" :label="$t('gpms.contentHub.colNameAr')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-row dense>
        <v-col cols="8">
          <v-text-field v-model="nodeForm.node_type" :label="$t('gpms.contentHub.colType')" placeholder="service" variant="outlined" density="compact" rounded="lg" class="mb-3" />
        </v-col>
        <v-col cols="4">
          <v-text-field v-model.number="nodeForm.order" :label="$t('gpms.common.orderLabel')" type="number" min="0" variant="outlined" density="compact" rounded="lg" class="mb-3" />
        </v-col>
      </v-row>
      <v-textarea v-model="nodeForm.description" :label="$t('gpms.contentHub.descriptionLabel')" variant="outlined" density="compact" rows="2" rounded="lg" />
      <template #actions>
        <v-btn variant="text" @click="nodeDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="saveNode">{{ $t('gpms.common.save') }}</v-btn>
      </template>
    </custom-dialog>

    <!-- 7. Track Specialization -->
    <custom-dialog v-model="trackSpecDialog" :title="$t('gpms.contentHub.addTrackSpecBtn')" width="560" height="auto">
      <v-alert v-if="dialogError" type="error" variant="tonal" density="compact" rounded="lg" class="mb-3 text-body-2">{{ dialogError }}</v-alert>
      <v-select v-model="trackSpecForm.fk_track" :items="projectTracks" :item-title="(t) => pickLocalized(t, 'name', $i18n.locale)" item-value="id" :label="$t('gpms.contentHub.colTrack')" variant="outlined" density="compact" rounded="lg" class="mb-3" />
      <v-select
        v-model="trackSpecForm.fk_ums_specialization_id"
        :items="umsSpecializations"
        :item-title="(s) => pickLocalized(s, 'name', $i18n.locale)"
        item-value="id"
        :label="$t('gpms.contentHub.colSpecialization')"
        variant="outlined"
        density="compact"
        rounded="lg"
        class="mb-3"
      />
      <v-switch v-model="trackSpecForm.is_primary" :label="$t('gpms.contentHub.colPrimary')" color="success" hide-details inset />
      <template #actions>
        <v-btn variant="text" @click="trackSpecDialog = false">{{ $t('gpms.common.cancel') }}</v-btn>
        <v-btn color="primary" variant="flat" rounded="lg" class="font-weight-bold px-6" :loading="actionLoading" @click="saveTrackSpec">{{ $t('gpms.common.save') }}</v-btn>
      </template>
    </custom-dialog>

    <ConfirmDialog
      v-model="confirmDialog"
      :type="confirmConfig.type"
      :title="confirmConfig.title"
      :message="confirmConfig.message"
      :confirmBtn="executeConfirmedAction"
    />
  </div>
</template>

<script>
import GPMSErrorState from "@/components/gpms/GPMSErrorState.vue";
import GPMSPageHeader from "@/components/gpms/GPMSPageHeader.vue";
import { formatStandardDate, notifyToast, pickLocalized } from "@/utils/gpmsI18n";
import shared from "external-components";

export default {
  name: "GPMSContentHubView",
  components: { GPMSErrorState, GPMSPageHeader },
  data() {
    return {
      activeTab: "announcements",
      loading: false,
      loadError: false,
      actionLoading: false,
      dialogError: "",
      initializedTabs: {},
      announcements: [],
      inquiries: [],
      contentPages: [],
      roadmapTemplates: [],
      masterPhases: [],
      yearlyPhases: [],
      faqCategories: [],
      sharedServices: [],
      ecosystemNodes: [],
      trackSpecs: [],
      outputTypes: [],
      projectTracks: [],
      umsSpecializations: [],

      announcementDialog: false,
      editingId: null,
      announcementForm: { title_ar: "", title_en: "", body_ar: "", body_en: "", is_published: true, expires_at: "" },
      replyDialog: false,
      selectedInquiry: null,
      replyText: "",
      pageDialog: false,
      pageForm: { slug: "", title_ar: "", title_en: "", content_ar: "", content_en: "", is_published: true },
      templateDialog: false,
      templateForm: { title_ar: "", fk_output_type: null, fk_track: null, is_default: false },
      masterPhaseDialog: false,
      masterPhaseForm: { fk_template: null, phase_label: "", title_ar: "", goal: "", order: 1 },
      yearlyPhaseDialog: false,
      yearlyPhaseForm: { title_ar: "", start_date: "", end_date: "", goal: "" },
      faqCatDialog: false,
      faqCatForm: { name_ar: "", name_en: "", order: 0 },
      serviceDialog: false,
      serviceForm: { name_ar: "", name_en: "", description: "", is_future: false, order: 0 },
      nodeDialog: false,
      nodeForm: { name: "", node_type: "service", description: "", order: 0 },
      trackSpecDialog: false,
      trackSpecForm: { fk_track: null, fk_ums_specialization_id: null, is_primary: false },

      confirmDialog: false,
      confirmConfig: { type: "error", title: "", message: "", action: null },
    };
  },
  computed: {
    pendingInquiriesCount() {
      return (this.inquiries || []).filter((i) => i.status !== "replied").length;
    },
  },
  mounted() {
    this.fetchLookups();
    this.fetchActiveTabData();
  },
  methods: {
    pickLocalized,
    formatStandardDate,
    unwrap(res) {
      const items = res?.data?.data || res?.data?.results || res?.data || [];
      return Array.isArray(items) ? items : [];
    },
    extractApiError(err, fallback) {
      const data = err?.response?.data;
      if (!data) return fallback;
      if (typeof data === "string") return data;
      if (typeof data.message === "string" && data.message.trim()) return data.message;
      if (typeof data.detail === "string" && data.detail.trim()) return data.detail;
      const errObj = data.errors && typeof data.errors === "object" ? data.errors : data;
      if (errObj && typeof errObj === "object") {
        for (const val of Object.values(errObj)) {
          if (Array.isArray(val) && typeof val[0] === "string") return val[0];
          if (typeof val === "string" && val.trim()) return val;
        }
      }
      return fallback;
    },
    getTrackName(trackId) {
      const found = (this.projectTracks || []).find((t) => Number(t.id) === Number(trackId));
      return found ? pickLocalized(found, "name", this.$i18n.locale) : `#${trackId}`;
    },
    getSpecName(specId) {
      const found = (this.umsSpecializations || []).find((s) => Number(s.id) === Number(specId));
      return found ? pickLocalized(found, "name", this.$i18n.locale) : `#${specId}`;
    },
    async fetchLookups() {
      const [outRes, trackRes, lookRes] = await Promise.all([
        shared.api.get("gpms/output-type/").catch(() => null),
        shared.api.get("gpms/project-track/").catch(() => null),
        shared.api.get("gpms/ums-lookups/").catch(() => null),
      ]);
      this.outputTypes = this.unwrap(outRes);
      this.projectTracks = this.unwrap(trackRes);
      this.umsSpecializations = lookRes?.data?.data?.specializations || [];
    },
    onTabChange() {
      this.loadError = false;
      this.fetchActiveTabData();
    },
    async fetchActiveTabData() {
      this.loading = true;
      this.loadError = false;
      try {
        if (this.activeTab === "announcements") await this.fetchAnnouncements();
        else if (this.activeTab === "inquiries") await this.fetchInquiries();
        else if (this.activeTab === "pages") await this.fetchContentPages();
        else if (this.activeTab === "roadmap") await this.fetchRoadmapData();
        else if (this.activeTab === "faqCategories") await this.fetchFaqCategories();
        else if (this.activeTab === "servicesEcosystem") await this.fetchServicesEcosystem();
        else if (this.activeTab === "trackSpecs") await this.fetchTrackSpecs();
        this.initializedTabs = { ...this.initializedTabs, [this.activeTab]: true };
      } catch (err) {
        console.error("Content hub fetch error", err);
        this.loadError = true;
      } finally {
        this.loading = false;
      }
    },
    async fetchAnnouncements() {
      this.announcements = this.unwrap(await shared.api.get("gpms/announcement/"));
    },
    async fetchInquiries() {
      this.inquiries = this.unwrap(await shared.api.get("gpms/contact-inquiry/"));
    },
    async fetchContentPages() {
      this.contentPages = this.unwrap(await shared.api.get("gpms/content-page/"));
    },
    async fetchRoadmapData() {
      const [tRes, mRes, yRes] = await Promise.all([
        shared.api.get("gpms/roadmap-template/"),
        shared.api.get("gpms/roadmap-phase/"),
        shared.api.get("gpms/yearly-roadmap-phase/"),
      ]);
      this.roadmapTemplates = this.unwrap(tRes);
      this.masterPhases = this.unwrap(mRes);
      this.yearlyPhases = this.unwrap(yRes);
    },
    async fetchFaqCategories() {
      this.faqCategories = this.unwrap(await shared.api.get("gpms/faq-category/"));
    },
    async fetchServicesEcosystem() {
      const [sRes, nRes] = await Promise.all([
        shared.api.get("gpms/shared-service/"),
        shared.api.get("gpms/ecosystem-node/"),
      ]);
      this.sharedServices = this.unwrap(sRes);
      this.ecosystemNodes = this.unwrap(nRes);
    },
    async fetchTrackSpecs() {
      this.trackSpecs = this.unwrap(await shared.api.get("gpms/track-specialization/"));
    },

    // Announcements CRUD
    openAnnouncementDialog(item = null) {
      this.dialogError = "";
      this.editingId = item?.id || null;
      this.announcementForm = {
        title_ar: item?.title_ar || "",
        title_en: item?.title_en || "",
        body_ar: item?.body_ar || "",
        body_en: item?.body_en || "",
        is_published: item ? !!item.is_published : true,
        expires_at: item?.expires_at ? formatStandardDate(item.expires_at) : "",
      };
      this.announcementDialog = true;
    },
    async saveAnnouncement() {
      if (!this.announcementForm.title_ar.trim() || !this.announcementForm.body_ar.trim()) {
        this.dialogError = this.$t("gpms.contentHub.requiredFieldsError");
        return;
      }
      await this.runSave(
        "gpms/announcement/",
        {
          ...this.announcementForm,
          expires_at: this.announcementForm.expires_at ? `${this.announcementForm.expires_at}T23:59:59Z` : null,
        },
        () => { this.announcementDialog = false; },
        this.fetchAnnouncements
      );
    },

    // Contact Inquiries Reply
    openReplyDialog(inq) {
      this.dialogError = "";
      this.selectedInquiry = inq;
      this.replyText = inq.reply || "";
      this.replyDialog = true;
    },
    async submitInquiryReply() {
      if (!this.selectedInquiry || !this.replyText.trim()) {
        this.dialogError = this.$t("gpms.contentHub.requiredFieldsError");
        return;
      }
      this.actionLoading = true;
      this.dialogError = "";
      try {
        await shared.api.post(`gpms/contact-inquiry/${this.selectedInquiry.id}/reply/`, {
          reply: this.replyText.trim(),
        });
        notifyToast(this.$t("gpms.contentHub.replySentSuccess"), "success");
        this.replyDialog = false;
        await this.fetchInquiries();
      } catch (err) {
        this.dialogError = this.extractApiError(err, this.$t("gpms.common.saveError"));
      } finally {
        this.actionLoading = false;
      }
    },

    // Content Pages CRUD
    openPageDialog(item = null) {
      this.dialogError = "";
      this.editingId = item?.id || null;
      this.pageForm = {
        slug: item?.slug || "",
        title_ar: item?.title_ar || "",
        title_en: item?.title_en || "",
        content_ar: item?.content_ar || "",
        content_en: item?.content_en || "",
        is_published: item ? !!item.is_published : true,
      };
      this.pageDialog = true;
    },
    async saveContentPage() {
      if (!this.pageForm.slug.trim() || !this.pageForm.title_ar.trim() || !this.pageForm.content_ar.trim()) {
        this.dialogError = this.$t("gpms.contentHub.requiredFieldsError");
        return;
      }
      await this.runSave("gpms/content-page/", this.pageForm, () => { this.pageDialog = false; }, this.fetchContentPages);
    },

    // Roadmap Templates / Master Phases / Yearly Phases
    openTemplateDialog(item = null) {
      this.dialogError = "";
      this.editingId = item?.id || null;
      this.templateForm = {
        title_ar: item?.title_ar || "",
        fk_output_type: item?.fk_output_type || null,
        fk_track: item?.fk_track || null,
        is_default: !!item?.is_default,
      };
      this.templateDialog = true;
    },
    async saveTemplate() {
      if (!this.templateForm.title_ar.trim()) {
        this.dialogError = this.$t("gpms.contentHub.requiredFieldsError");
        return;
      }
      await this.runSave("gpms/roadmap-template/", this.templateForm, () => { this.templateDialog = false; }, this.fetchRoadmapData);
    },
    openMasterPhaseDialog(item = null) {
      this.dialogError = "";
      this.editingId = item?.id || null;
      this.masterPhaseForm = {
        fk_template: item?.fk_template || this.roadmapTemplates[0]?.id || null,
        phase_label: item?.phase_label || "",
        title_ar: item?.title_ar || "",
        goal: item?.goal || "",
        order: item?.order ?? this.masterPhases.length + 1,
      };
      this.masterPhaseDialog = true;
    },
    async saveMasterPhase() {
      if (!this.masterPhaseForm.fk_template || !this.masterPhaseForm.phase_label.trim() || !this.masterPhaseForm.title_ar.trim()) {
        this.dialogError = this.$t("gpms.contentHub.requiredFieldsError");
        return;
      }
      await this.runSave("gpms/roadmap-phase/", this.masterPhaseForm, () => { this.masterPhaseDialog = false; }, this.fetchRoadmapData);
    },
    openYearlyPhaseDialog(item) {
      this.dialogError = "";
      this.editingId = item.id;
      this.yearlyPhaseForm = {
        title_ar: item.title_ar || "",
        start_date: item.start_date ? formatStandardDate(item.start_date) : "",
        end_date: item.end_date ? formatStandardDate(item.end_date) : "",
        goal: item.goal || "",
      };
      this.yearlyPhaseDialog = true;
    },
    async saveYearlyPhase() {
      await this.runSave(
        "gpms/yearly-roadmap-phase/",
        {
          title_ar: this.yearlyPhaseForm.title_ar,
          start_date: this.yearlyPhaseForm.start_date || null,
          end_date: this.yearlyPhaseForm.end_date || null,
          goal: this.yearlyPhaseForm.goal,
        },
        () => { this.yearlyPhaseDialog = false; },
        this.fetchRoadmapData
      );
    },

    // FAQ Categories
    openFaqCatDialog(item = null) {
      this.dialogError = "";
      this.editingId = item?.id || null;
      this.faqCatForm = { name_ar: item?.name_ar || "", name_en: item?.name_en || "", order: item?.order ?? 0 };
      this.faqCatDialog = true;
    },
    async saveFaqCat() {
      if (!this.faqCatForm.name_ar.trim()) {
        this.dialogError = this.$t("gpms.contentHub.requiredFieldsError");
        return;
      }
      await this.runSave("gpms/faq-category/", this.faqCatForm, () => { this.faqCatDialog = false; }, this.fetchFaqCategories);
    },

    // Shared Services & Ecosystem Nodes
    openServiceDialog(item = null) {
      this.dialogError = "";
      this.editingId = item?.id || null;
      this.serviceForm = {
        name_ar: item?.name_ar || "",
        name_en: item?.name_en || "",
        description: item?.description || "",
        is_future: !!item?.is_future,
        order: item?.order ?? 0,
      };
      this.serviceDialog = true;
    },
    async saveService() {
      if (!this.serviceForm.name_ar.trim()) {
        this.dialogError = this.$t("gpms.contentHub.requiredFieldsError");
        return;
      }
      await this.runSave("gpms/shared-service/", this.serviceForm, () => { this.serviceDialog = false; }, this.fetchServicesEcosystem);
    },
    openNodeDialog(item = null) {
      this.dialogError = "";
      this.editingId = item?.id || null;
      this.nodeForm = {
        name: item?.name || "",
        node_type: item?.node_type || "service",
        description: item?.description || "",
        order: item?.order ?? 0,
      };
      this.nodeDialog = true;
    },
    async saveNode() {
      if (!this.nodeForm.name.trim() || !this.nodeForm.node_type.trim()) {
        this.dialogError = this.$t("gpms.contentHub.requiredFieldsError");
        return;
      }
      await this.runSave("gpms/ecosystem-node/", this.nodeForm, () => { this.nodeDialog = false; }, this.fetchServicesEcosystem);
    },

    // Track Specializations
    openTrackSpecDialog() {
      this.dialogError = "";
      this.editingId = null;
      this.trackSpecForm = {
        fk_track: this.projectTracks[0]?.id || null,
        fk_ums_specialization_id: this.umsSpecializations[0]?.id || null,
        is_primary: false,
      };
      this.trackSpecDialog = true;
    },
    async saveTrackSpec() {
      if (!this.trackSpecForm.fk_track || !this.trackSpecForm.fk_ums_specialization_id) {
        this.dialogError = this.$t("gpms.contentHub.requiredFieldsError");
        return;
      }
      const specObj = this.umsSpecializations.find((s) => Number(s.id) === Number(this.trackSpecForm.fk_ums_specialization_id));
      await this.runSave(
        "gpms/track-specialization/",
        {
          fk_track: this.trackSpecForm.fk_track,
          fk_ums_specialization_id: this.trackSpecForm.fk_ums_specialization_id,
          specialization_name_ar: specObj?.name_ar || "",
          is_primary: !!this.trackSpecForm.is_primary,
        },
        () => { this.trackSpecDialog = false; },
        this.fetchTrackSpecs
      );
    },

    async runSave(endpoint, payload, closeFn, refreshFn) {
      this.actionLoading = true;
      this.dialogError = "";
      try {
        if (this.editingId) {
          await shared.api.patch(`${endpoint}${this.editingId}/`, payload);
        } else {
          await shared.api.post(endpoint, payload);
        }
        notifyToast(this.$t("gpms.common.savedSuccess"), "success");
        closeFn();
        await refreshFn();
      } catch (err) {
        this.dialogError = this.extractApiError(err, this.$t("gpms.common.saveError"));
      } finally {
        this.actionLoading = false;
      }
    },
    confirmDelete(endpoint, id, refreshFn) {
      this.confirmConfig = {
        type: "error",
        title: this.$t("gpms.common.confirmDeleteTitle"),
        message: this.$t("gpms.common.confirmDeleteIrreversible"),
        action: async () => {
          this.actionLoading = true;
          try {
            await shared.api.delete(`${endpoint}${id}/`);
            notifyToast(this.$t("gpms.contentHub.deletedSuccess"), "info");
            await refreshFn();
          } catch (err) {
            notifyToast(this.extractApiError(err, this.$t("gpms.common.saveError")), "error");
          } finally {
            this.actionLoading = false;
          }
        },
      };
      this.confirmDialog = true;
    },
    async executeConfirmedAction() {
      if (typeof this.confirmConfig.action === "function") {
        await this.confirmConfig.action();
      }
    },
  },
};
</script>

<style scoped>
.gpms-table-scroll {
  width: 100%;
  overflow-x: auto;
}

.min-w-0 {
  min-width: 0;
}
</style>
