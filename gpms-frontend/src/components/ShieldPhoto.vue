<template>
  <div
    class="shield-photo-wrapper"
    :style="{ width: `${width}px`, height: `${height}px` }"
  >
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 199 264"
      :width="width"
      :height="height"
      class="shield-photo-svg"
      shape-rendering="geometricPrecision"
    >
      <defs>
        <clipPath :id="clipId" clipPathUnits="userSpaceOnUse">
          <path :d="shieldPath" />
        </clipPath>
      </defs>

      <!-- 1. Background Fill -->
      <path :d="shieldPath" :fill="fillColor" />

      <!-- 2. Student Photo Clipped to Shield -->
      <g :clip-path="`url(#${clipId})`">
        <image
          v-if="validSrc && !hasError"
          :href="validSrc"
          x="0"
          y="0"
          width="199"
          height="264"
          preserveAspectRatio="xMidYMid slice"
          @error="handleImgError"
        />
        <!-- Clean Low-Opacity Minimalist Student Placeholder -->
        <g v-else>
          <!-- Clean Background -->
          <rect x="0" y="0" width="199" height="264" fill="#e8edf2" />

          <!-- Soft Low-Opacity Silhouette -->
          <g opacity="0.28" fill="#475569">
            <!-- Shoulders / Torso -->
            <path
              d="M 22 264 C 24 192, 48 146, 99.5 146 C 151 146, 175 192, 177 264 Z"
            />

            <!-- Head -->
            <circle cx="99.5" cy="86" r="38" />
          </g>
        </g>
      </g>

      <!-- 3. Shield Border Stroke -->
      <path
        v-if="numericBorderWidth > 0"
        :d="shieldPath"
        fill="none"
        :stroke="borderColor || '#FFFFFF'"
        :stroke-width="numericBorderWidth"
        stroke-linejoin="round"
        stroke-linecap="round"
      />
    </svg>
  </div>
</template>

<script>
let nextShieldUid = 1;
const SHIELD_SVG_PATH =
  "M 12 22 C 12 16, 30 13, 55 11 C 70 10, 85 10, 99 10 C 114 10, 129 10, 144 11 C 169 13, 187 16, 187 22 L 187 143 C 187 164, 181 178, 170 190 C 161 200, 151 207, 139 217 L 99 248 L 59 217 C 47 207, 37 200, 28 190 C 17 178, 12 164, 12 143 Z";

export default {
  name: "ShieldPhoto",
  props: {
    src: {
      type: [String, Object],
      default: null,
    },
    width: {
      type: [Number, String],
      default: 114,
    },
    height: {
      type: [Number, String],
      default: 151,
    },
    borderColor: {
      type: String,
      default: "#FFFFFF",
    },
    borderWidth: {
      type: [Number, String],
      default: 10,
    },
    fillColor: {
      type: String,
      default: "#FFFFFF",
    },
  },
  data() {
    return {
      clipId: `shield-clip-${nextShieldUid++}`,
      shieldPath: SHIELD_SVG_PATH,
      hasError: false,
    };
  },
  computed: {
    validSrc() {
      if (this.src && typeof this.src === "string" && this.src.trim() !== "") {
        return this.src.trim();
      }
      return null;
    },
    numericBorderWidth() {
      const n = Number(this.borderWidth);
      return !isNaN(n) ? n : 10;
    },
  },
  watch: {
    src() {
      this.hasError = false;
    },
  },
  methods: {
    handleImgError() {
      this.hasError = true;
    },
  },
};
</script>

<style scoped>
.shield-photo-wrapper {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: visible;
  line-height: 0;
  margin: 0 auto;
  filter: drop-shadow(0 4px 12px rgba(0, 0, 0, 0.15));
}

.shield-photo-svg {
  display: block;
  width: 100%;
  height: 100%;
}
</style>
