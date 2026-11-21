import { reactive, computed } from 'vue'

export const state = reactive({
    selectedGroupId: 1, // Default selected group
    globalScreens: [
        { id: 1, name: 'Login Screen', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 15, lastSyncDuration: 300, errorCount: 2, successRate: 86.6, status: 'synced' },
        { id: 2, name: 'Dashboard Main', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 50, lastSyncDuration: 120, errorCount: 1, successRate: 98.0, status: 'synced' },
        { id: 3, name: 'User Settings', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 5, lastSyncDuration: 600, errorCount: 0, successRate: 100, status: 'pending' },
        { id: 4, name: 'Bulk Data Upload', type: 'upload', is_active: true, lastSyncTimestamp: null, totalSyncCount: 10, lastSyncDuration: 1500, errorCount: 5, successRate: 50.0, status: 'failed' },
        { id: 5, name: 'Analytics Report', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 25, lastSyncDuration: 400, errorCount: 2, successRate: 92.0, status: 'synced' },
        { id: 6, name: 'System Logs', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 100, lastSyncDuration: 50, errorCount: 0, successRate: 100, status: 'synced' },
        { id: 7, name: 'Inventory Monitor', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 0, lastSyncDuration: 0, errorCount: 0, successRate: 100, status: 'pending' },
        { id: 8, name: 'Security Gateway', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 0, lastSyncDuration: 0, errorCount: 0, successRate: 100, status: 'pending' },
        { id: 9, name: 'Media Asset Lib', type: 'upload', is_active: true, lastSyncTimestamp: null, totalSyncCount: 0, lastSyncDuration: 0, errorCount: 0, successRate: 100, status: 'pending' },
        { id: 10, name: 'Notification Hub', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 0, lastSyncDuration: 0, errorCount: 0, successRate: 100, status: 'pending' },
        { id: 11, name: 'Payment Bridge', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 0, lastSyncDuration: 0, errorCount: 0, successRate: 100, status: 'pending' },
        { id: 12, name: 'External API Proxy', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 0, lastSyncDuration: 0, errorCount: 0, successRate: 100, status: 'pending' },
        { id: 13, name: 'Backup Central', type: 'upload', is_active: true, lastSyncTimestamp: null, totalSyncCount: 0, lastSyncDuration: 0, errorCount: 0, successRate: 100, status: 'pending' },
        { id: 14, name: 'Customer Portal', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 0, lastSyncDuration: 0, errorCount: 0, successRate: 100, status: 'pending' },
        { id: 15, name: 'Internal Wiki', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 0, lastSyncDuration: 0, errorCount: 0, successRate: 100, status: 'pending' },
        { id: 16, name: 'HR Admin Panel', type: 'request', is_active: true, lastSyncTimestamp: null, totalSyncCount: 0, lastSyncDuration: 0, errorCount: 0, successRate: 100, status: 'pending' },
    ],
    groups: [
        {
            id: 1,
            name: 'Main Workflow',
            screens: [
                { screen_id: 1, order: 1, depends_on: null, status: 'pending' },
                { screen_id: 2, order: 2, depends_on: 1, status: 'pending' },
            ]
        },
        {
            id: 2,
            name: 'Maintenance Group',
            screens: [
                { screen_id: 6, order: 1, depends_on: null, status: 'pending' },
                { screen_id: 4, order: 2, depends_on: null, status: 'pending' },
            ]
        },
        {
            id: 3,
            name: 'Analytics Batch',
            screens: [
                { screen_id: 5, order: 1, depends_on: null, status: 'pending' },
            ]
        }
    ],
    logs: [
        { id: 1, type: 'info', message: 'System initialized and ecosystem modules are online.', timestamp: new Date().toISOString() }
    ]
})

export const getters = {
    selectedGroup: computed(() => state.groups.find(g => g.id === state.selectedGroupId)),
    availableScreensForGroup: computed(() => {
        const currentGroup = state.groups.find(g => g.id === state.selectedGroupId)
        if (!currentGroup) return []
        const assignedIds = currentGroup.screens.map(s => s.screen_id)
        return state.globalScreens.filter(s => !assignedIds.includes(s.id))
    }),
    statistics: computed(() => {
        const total = state.globalScreens.length
        const totalSyncs = state.globalScreens.reduce((acc, s) => acc + s.totalSyncCount, 0)
        const totalErrors = state.globalScreens.reduce((acc, s) => acc + s.errorCount, 0)
        let avgSuccessRate = 0
        if (total > 0) {
            avgSuccessRate = (state.globalScreens.reduce((acc, s) => acc + s.successRate, 0) / total).toFixed(1)
        }
        const failedScreens = state.globalScreens.filter(s => s.status === 'failed').length
        const unsyncedCount = state.globalScreens.filter(s => s.lastSyncTimestamp === null).length
        return { total, totalSyncs, totalErrors, avgSuccessRate, failedScreens, unsyncedCount }
    })
}

export const actions = {
    selectGroup(id) {
        state.selectedGroupId = id
    },
    addGroup(name) {
        const newId = state.groups.length ? Math.max(...state.groups.map(g => g.id)) + 1 : 1
        state.groups.push({
            id: newId,
            name,
            screens: []
        })
        state.selectedGroupId = newId
    },
    deleteGroup(id) {
        state.groups = state.groups.filter(g => g.id !== id)
        if (state.selectedGroupId === id) {
            state.selectedGroupId = state.groups.length ? state.groups[0].id : null
        }
    },
    addScreen(name, type) {
        const newId = state.globalScreens.length ? Math.max(...state.globalScreens.map(s => s.id)) + 1 : 1
        state.globalScreens.push({
            id: newId,
            name,
            type,
            is_active: true,
            lastSyncTimestamp: null,
            totalSyncCount: 0,
            lastSyncDuration: 0,
            errorCount: 0,
            successRate: 100,
            status: 'pending'
        })
        return newId
    },
    updateScreen(id, updates) {
        const index = state.globalScreens.findIndex(s => s.id === id)
        if (index !== -1) {
            state.globalScreens[index] = { ...state.globalScreens[index], ...updates }
        }
    },
    deleteScreen(id) {
        state.globalScreens = state.globalScreens.filter(s => s.id !== id)
        state.groups.forEach(g => {
            g.screens = g.screens.filter(s => s.screen_id !== id)
        })
    },
    addScreenToGroup(groupId, screenData) {
        const group = state.groups.find(g => g.id === groupId)
        if (group) {
            if (group.screens.some(s => s.screen_id === screenData.id)) return

            group.screens.push({
                screen_id: screenData.id,
                order: screenData.order || (group.screens.length + 1),
                depends_on: screenData.depends_on || null,
                status: 'pending'
            })
            group.screens.sort((a, b) => a.order - b.order)
        }
    },
    removeScreenFromGroup(groupId, screenId) {
        const group = state.groups.find(g => g.id === groupId)
        if (group) {
            group.screens = group.screens.filter(s => s.screen_id !== screenId)
            group.screens.sort((a, b) => a.order - b.order).forEach((s, idx) => {
                s.order = idx + 1
            })
            group.screens.forEach(s => {
                if (s.depends_on === screenId) s.depends_on = null
            })
        }
    },
    updateGroupScreensOrder(groupId, reorderedScreens) {
        const group = state.groups.find(g => g.id === groupId)
        if (group) {
            group.screens = reorderedScreens.map((s, idx) => ({ ...s, order: idx + 1 }))
        }
    },
    async runScreen(screenId, groupId = null, actionType = 'download') {
        const screen = state.globalScreens.find(s => s.id === screenId)
        if (!screen) return

        screen.status = 'pending'

        state.groups.forEach(g => {
            const gs = g.screens.find(s => s.screen_id === screenId)
            if (gs) {
                // If a specific groupId is provided, only set status to 'running' for that group.
                // Otherwise (for global sync), set it for all groups.
                if (!groupId || g.id === groupId) {
                    gs.status = actionType === 'upload' ? 'uploading' : 'downloading'
                }
            }
        })

        // Log the start of the action
        state.logs.unshift({
            id: Date.now(),
            type: actionType === 'upload' ? 'upload' : 'download',
            message: `Initiating ${actionType} for ${screen.name}${groupId ? ' in Pipeline ' + groupId : ''}`,
            timestamp: new Date().toISOString()
        })

        const startTime = Date.now()
        await new Promise(resolve => setTimeout(resolve, 500 + Math.random() * 1500))

        const duration = Date.now() - startTime
        screen.lastSyncDuration = duration
        screen.lastSyncTimestamp = new Date().toISOString()
        screen.totalSyncCount += 1

        const isSuccess = Math.random() > 0.15

        if (!isSuccess) {
            screen.errorCount += 1
            screen.status = 'failed'
        } else {
            screen.status = 'synced'
        }

        screen.successRate = parseFloat((((screen.totalSyncCount - screen.errorCount) / screen.totalSyncCount) * 100).toFixed(1))

        // Log the completion of the action
        state.logs.unshift({
            id: Date.now() + 1,
            type: isSuccess ? 'success' : 'error',
            message: `${isSuccess ? 'Successfully completed' : 'Failed'} ${actionType} for ${screen.name}`,
            timestamp: new Date().toISOString(),
            duration: duration
        })

        if (state.logs.length > 50) state.logs.pop() // Keep last 50 logs

        state.groups.forEach(g => {
            const gs = g.screens.find(s => s.screen_id === screenId)
            if (gs) {
                // Only update the final status for the specific group if a groupId is provided.
                // This ensures separate statuses for the same screen in different pipelines.
                if (!groupId || g.id === groupId) {
                    gs.status = screen.status
                }
            }
        })
    },
    async requestData(screenId, groupId = null) {
        await this.runScreen(screenId, groupId, 'download')
    },
    async uploadData(screenId, groupId = null) {
        await this.runScreen(screenId, groupId, 'upload')
    },
    getGroupsForScreen(screenId) {
        return state.groups.filter(g => g.screens.some(s => s.screen_id === screenId))
    }
}
