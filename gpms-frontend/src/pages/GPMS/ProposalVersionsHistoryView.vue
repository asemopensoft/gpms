<template>
  <ProposalReviewWorkflowView />
</template>

<script setup>
import { onMounted } from "vue";
import { useRouter } from "vue-router";
import ProposalReviewWorkflowView from "./ProposalReviewWorkflowView.vue";

// QA-019: الحفاظ على توافق المسار القديم مع إعادة التوجيه السلس إلى شاشة خطط المشاريع الموحدة
const router = useRouter();
onMounted(() => {
  if (router.hasRoute("gpms-proposals")) {
    router.replace({ name: "gpms-proposals" });
  }
});
</script>

