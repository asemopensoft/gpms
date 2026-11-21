<!-- added by samer -->

<template>
  <VListGroup v-if="hasChildren" no-action class="tree-node">
    <template v-slot:activator="{ props }">
      <VListItem
        v-bind="props"
        :prepend-icon="formatIcon(node.icon)"
      >
        <span>
          <span
            v-for="(part, i) in highlight(
              $i18n.locale == 'ar'
                ? (node.name_ar || node.name || node.name_en)
                : (node.name_en || node.name || node.name_ar)
            )"
            :key="i"
            :class="{ highlight: part.toLowerCase() === (search || '').toLowerCase() }"
          >
            {{ part }}
          </span>
        </span>
      </VListItem>
    </template>
    <div>
      <tree-node
        v-for="(child, index) in childrenList"
        :key="child.id || index"
        :node="child"
        class="child-item"
        :search="search"
      />
    </div>
  </VListGroup>
  <template v-else-if="node.screen_type === 3 && childrenList.length === 0"></template>
  <template v-else>
    <VListItem
      density="compact"
      :prepend-icon="formatIcon(node.icon)"
      color="primary"
      :to="getSafeRoute(node.route)"
    >
      <span>
        <span
          v-for="(part, i) in highlight(
            $i18n.locale == 'ar'
              ? (node.name_ar || node.name || node.name_en)
              : (node.name_en || node.name || node.name_ar)
          )"
          :key="i"
          :class="{ highlight: part.toLowerCase() === (search || '').toLowerCase() }"
        >
          {{ part }}
        </span>
      </span>
    </VListItem>
  </template>
</template>
<script>
export default {
  props: {
    node: {
      type: Object,
      required: true,
    },
    children_name: {
      type: String,
      default: "children",
    },
    search: {
      type: String,
      default: "",
    },
  },
  methods: {
    formatIcon(icon) {
      if (!icon) return "mdi-apps";
      return icon.startsWith("mdi-") ? icon : `mdi-${icon}`;
    },

    getSafeRoute(routeName) {
      if (!routeName) return { name: "dash-board" };
      try {
        if (this.$router.hasRoute(routeName)) return { name: routeName };
        const clean = routeName.replace(/^\//, "");
        if (this.$router.hasRoute(clean)) return { name: clean };
        return { path: `/${clean}` };
      } catch {
        return { name: "NotFound" };
      }
    },

    highlight(text) {
      if (!text) return [""];
      if (!this.search) return [text];
      const regex = new RegExp(`(${this.search})`, "gi");
      return text.split(regex);
    },
  },
  computed: {
    childrenList() {
      return (
        this.node.children_for_sidebar ||
        this.node[this.children_name] ||
        this.node.children ||
        []
      );
    },
    hasChildren() {
      return this.childrenList && this.childrenList.length > 0;
    },
  },
};
</script>
<style>
.highlight {
  background: #ffeb3b;
  font-weight: bold;
  padding: 0 2px;
  border-radius: 3px;
}
/* TreeNode — Ultra-Clean Hierarchy */
.tree-node {
  position: relative;
}

/* No messy lines, just clean spatial hierarchy with hover hints */
.child-item {
  font-size: var(--font-size-sm);
  border-inline-start: 2px solid transparent !important;
  padding-inline-start: var(--space-sm);
  margin-inline-start: var(--space-xs);
  transition: border-color 0.2s ease, background 0.2s ease !important;
}

.child-item:hover {
  border-inline-start-color: rgba(var(--v-border-color), 0.15) !important;
}

.child-item.v-list-item--active {
  border-inline-start-color: rgb(var(--v-theme-primary)) !important;
}
</style>
