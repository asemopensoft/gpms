<template>
  <!-- added by samer -->

  <v-card class="h-100" elevation="0" color="transparent">
    <!-- Search Section -->
    <div class="sidebar-search-container">
      <div class="sidebar-search-wrapper">
        <v-icon size="18" class="search-icon">mdi-magnify</v-icon>
        <input
          v-model="search"
          type="text"
          :placeholder="$i18n.locale == 'ar' ? 'بحث سريع...' : 'Quick search...'"
          class="sidebar-search-input"
        />
      </div>
    </div>

    <!-- Loading Skeleton -->
    <template v-if="loading">
      <div class="sidebar-skeleton">
        <v-skeleton-loader v-for="item in 7" :key="item" type="heading" />
      </div>
    </template>

    <!-- Navigation Tree (Search Mode) -->
    <v-list
      v-else-if="search"
      v-model:opened="open"
      density="compact"
      :slim="true"
      class="sidebar-nav sidebar-tree-sneat"
    >
      <template v-for="item in filterdItems" :key="item.id">
        <tree-node :node="item" :search="search" />
      </template>

      <!-- Empty Search State -->
      <div v-if="filterdItems.length === 0" class="sidebar-empty-state">
        <v-icon size="28" class="mb-2" style="opacity: 0.25">mdi-magnify-close</v-icon>
        <span class="text-caption" style="opacity: 0.4">لا توجد نتائج</span>
      </div>
    </v-list>

    <!-- Navigation Tree (Default) -->
    <v-list
      v-else
      v-model:opened="open"
      density="compact"
      :slim="true"
      class="sidebar-nav sidebar-tree-sneat"
    >
      <template v-for="item in filterdItems" :key="item.id">
        <tree-node :node="item" :search="search" />
      </template>
    </v-list>
  </v-card>
</template>
<script setup>
import { ref, onMounted, computed, watch } from "vue";
import TreeNode from "./component/TreeNode.vue";
import { primaryStore } from "../../store/state";
import { state } from "@/store/state";

const props = defineProps({
  items: {
    type: Array,
    default: () => [],
  },
  loading: {
    type: Boolean,
    default: false,
  },
});

const storeItems = computed(() =>
  (primaryStore.addedRoutes || []).filter((f) => f.screen_type !== 2)
);
let itemsTree = ref([]);
const search = ref("");
const searchInput = ref("");
const open = ref([]);

function updateSearch() {
  if (!searchInput.value) search.value = "";
}

function buildItems(system) {
  if (!system) {
    itemsTree.value = [];
    return [];
  }

  const rawItems = storeItems.value || [];
  const filterItems = [
    ...rawItems.filter((f) => Number(f.fk_default_system) === Number(system)),
  ];
  itemsTree.value = buildTree(filterItems);
}

function buildTree(items) {
  const map = {};
  const tree = [];
  items.forEach((item) => {
    map[item.id] = { ...item, children: [] };
  });
  items.forEach((item) => {
    const node = map[item.id];
    const parentId = item.fk_parent_screen;
    if (parentId && map[parentId]) map[parentId].children.push(node);
    else tree.push(node);
  });

  return tree;
}

function filterTree(nodes, keyword) {
  if (!nodes || !nodes.length) return [];
  if (!keyword) return nodes;

  const k = keyword.toLowerCase();
  const result = [];
  for (const node of nodes) {
    const name = (node.name_ar || node.name || node.name_en || "").toLowerCase();
    const isMatch = name.includes(k);

    const childrenList = node.children_for_sidebar || node.children || [];
    let filteredChildren = [];

    if (childrenList.length) {
      filteredChildren = filterTree(childrenList, keyword);
    }

    if (isMatch || filteredChildren.length) {
      result.push({
        ...node,
        children: filteredChildren.length ? filteredChildren : (node.children || []),
        children_for_sidebar: filteredChildren.length
          ? filteredChildren
          : (node.children_for_sidebar || []),
      });
    }
  }

  return result;
}

const currentSystem = computed(() => {
  return state.current_system || 1;
});

const activeTree = computed(() => {
  if (props.items && props.items.length > 0) {
    return props.items;
  }
  return itemsTree.value;
});

const filterdItems = computed(() => {
  return filterTree(activeTree.value, search.value);
});

watch(
  [currentSystem, () => primaryStore.addedRoutes, () => props.items],
  ([sys]) => {
    const targetSys = sys || state.current_system || 1;
    if (!props.items || props.items.length === 0) {
      buildItems(targetSys);
    }
  },
  { immediate: true, deep: true }
);

onMounted(async () => {
  const sys = state.current_system || 1;
  if (!primaryStore.addedRoutes || primaryStore.addedRoutes.length === 0) {
    try {
      const dynamicRoutes = (await import("../utils/Route")).default;
      const modules = import.meta.glob("@/pages/**/*.vue");
      const routes = await dynamicRoutes(modules);
      const routerModule = await import("@/router");
      const router = routerModule.default;
      if (router && Array.isArray(routes)) {
        routes.forEach((route) => {
          if (route?.name && !router.hasRoute(route.name)) {
            router.addRoute("home", route);
          }
        });
      }
    } catch (e) {
      console.warn("Failed to dynamically load routes in SideBar:", e);
    }
  }
  if (!props.items || props.items.length === 0) {
    buildItems(sys);
  }
});
</script>
<style>
/* Clean Hierarchy */
.sidebar-tree-sneat .v-list-group {
  position: relative;
}
.sidebar-tree-sneat .tree-child {
  position: relative;
  padding-inline-start: var(--space-xl);
}

/* Empty search state */
.sidebar-empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 16px;
  color: rgba(var(--v-theme-on-surface), 0.4);
}
</style>
