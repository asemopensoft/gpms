<template>
  <!-- ----By MrAly---- -->
  <svg width="0" height="0">
    <defs>
      <clipPath id="shield-shape" clipPathUnits="objectBoundingBox">
        <path
          d="M 0,0.1 Q 0,0 0.1,0 L 0.9,0 Q 1,0 1,0.1 L 1,0.75 Q 1,.9 0.5 ,1 Q 0,0.9 0,.75 Z"
        ></path>
      </clipPath>
    </defs>
  </svg>
  <div
    class="all-cards-container d-flex flex-wrap justify-center"
    style="gap: 4rem"
  >
    <div
      v-for="card_data in card_data"
      :key="card_data?.student_id"
      class="card-scene"
    >
      <div
        class="card-container d-flex"
        :class="{ 'is-flipped': is_flipped }"
        style="gap: 1rem"
      >
        <!-- @click="is_flipped = !is_flipped" -->
        <!-- Front Card -->
        <v-card
          v-if="print_side == 2 || print_side == 1"
          class="student-card front text-center overflow-hidden"
          dark
          rounded="xl"
          elevation="10"
        >
          <div class="back-shield-shape">
            <div></div>
          </div>
          <v-card-text
            class="pt-10 pb-5 position-relative h-100 d-flex flex-column"
            style="z-index: 2"
          >
            <div class="mb-3 shield-shape">
              <v-img
                :src="
                  card_data?.student_image
                    ? this.setting.url + card_data?.student_image
                    : $logo
                "
                alt="صورة الطالب"
                cover
              >
              </v-img>
            </div>
            <div>
              <div class="text-h6 font-weight-bold mb-2">
                {{ card_data?.student_name }}
              </div>
              <h4 class="mb-2">
                {{ card_data?.collage_name_ar }}
                <v-icon icon="mdi-circle-small"></v-icon>
                {{ card_data?.specialization_name_ar }}
              </h4>
              <h4 class="mb-2">
                {{ card_data?.level }}
              </h4>
            </div>
            <v-sheet
              color="white"
              class="d-flex align-center justify-center mx-auto mt-auto mb-2"
              rounded="lg"
              height="45"
              width="85%"
            >
              <div class="dic_line"></div>
              <span class="student-id-text">
                {{ card_data?.student_academic_no }}</span
              >
            </v-sheet>
          </v-card-text>
        </v-card>
        <!-- Back Card -->
        <v-card
          v-if="print_side == 3 || print_side == 1"
          class="student-card back text-center overflow-hidden"
          dark
          rounded="xl"
          elevation="10"
        >
          <div class="back-shield-shape">
            <div></div>
          </div>
          <div class="card-top-section">
            <v-img :src="$logo" alt="شعار الجامعه" class="uni-logo" />
            <div class="uni-name">{{ card_data?.branch_name_ar }}</div>
            <!-- <p class="uni-subtitle">تتطور العلم</p> -->
          </div>
          <div class="qr-code-container">
            <v-img :src="$logo" alt="" class="qr-code" />
          </div>
          <div class="card-bottom-section">
            <ul class="info-list">
              <li>
                <span class="label">العام الجامعي</span>
                <span class="value"
                  >هـ {{ card_data?.academic_year_h }}
                  <v-icon icon="mdi-circle-small"></v-icon>
                  {{ card_data?.academic_year_m }} م</span
                >
              </li>
              <li>
                <span class="label">تاريخ الاصدار</span>
                <span class="value">{{
                  $moment()?.format("DD-MMM-YYYY")
                }}</span>
              </li>
            </ul>
          </div>

          <div class="mini-title d-flex justify-center mb-0">
            <div class="mini-shield"></div>
            <h4 class="label">uds.edu.ye</h4>
          </div>
        </v-card>
      </div>
    </div>
  </div>
</template>
<script>
// import shared from "external-components";`

export default {
  props: {
    card_data: { type: Array, default: [{}] },
    print_side: {
      type: String,
      default: "1",
    },
    vertical_cards: {
      type: Boolean,
      default: false,
    },
  },
  data() {
    return {
      items: {},
      url: "common/company-settings/",

      is_flipped: false,
    };
  },
  async created() {
    this.$moment?.locale("ar");
    // await this.getData();
  },
  methods: {
    async getData() {
      return await this.$axios(this.url)
        .then((response) => (this.items = response.data?.results[0]))
        .catch(() => {});
    },
    // الطباعة
    printInvoice() {
      //   shared.printReport("student_cards");
    },
  },
  computed: {},
};
</script>
<style>
:root {
  --front-student-card-color: #0e9ea6;
  --back-student-card-color: white;
  --back-shield-border-size: 18px;
}
</style>
<style scoped>
.card-scene {
  perspective: 1000px;
  display: flex;
  flex-wrap: wrap;
}
.card-container {
  width: 100%;
  height: 100%;
  position: relative;
  transition: transform 0.8s;
  transform-style: preserve-3d;

  flex-wrap: nowrap;
}
.is-flipped {
  transform: rotateY(180deg);
}
.student-card {
  background-color: var(--front-student-card-color) !important;
  color: #fff;
  width: 22rem;
  height: 31rem;

}

.back-shield-shape {
  content: "";
  position: absolute;
  width: 170px;
  height: 220px;
  clip-path: url(#shield-shape);
  opacity: 0.6;
  z-index: 1;
  display: grid;
  place-items: center;
}
.front .back-shield-shape > div {
  width: 100%;
  height: 100%;
  background-color: var(--front-student-card-color) !important;
  clip-path: url(#shield-shape) !important;
  z-index: 5;
}
.front .back-shield-shape {
  top: -80px;
  left: -100px;
  border: var(--back-shield-border-size) solid var(--back-student-card-color);
  background-color: var(--back-student-card-color);
}

.back .back-shield-shape > div {
  width: 100%;
  height: 100%;
  background-color: var(--back-student-card-color) !important;
  clip-path: url(#shield-shape) !important;
  z-index: 5;
}
.back .back-shield-shape {
  top: -80px;
  right: -100px;
  border: var(--back-shield-border-size) solid var(--front-student-card-color);
  background-color: var(--front-student-card-color);
  opacity: 0.4;
}
.shield-shape {
  width: 110px;
  height: 130px;
  margin: 0 auto 25px auto;
  background-color: white;
  display: flex;
  justify-content: center;
  align-items: center;
  position: relative;
  z-index: 2;
  clip-path: url(#shield-shape);
  padding: 8px;
  box-sizing: border-box;
}
.shield-shape .v-img {
  clip-path: url(#shield-shape);
  height: 100%;
}
.student-id-text {
  color: var(--front-student-card-color);
  font-weight: 700;
  font-size: 25px;
  letter-spacing: 2px;
}

/* card Back Style */
.student-card.back {
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.card-top-section {
  background-color: #ffffff;
  height: 330px;
  padding: 25px;
  text-align: center;
  position: relative;
  border-bottom-left-radius: 60px;
}
.uni-logo {
  width: 90px;
  height: 90px;
  margin-inline: auto;
  margin-bottom: 10px;
}
.uni-logo :deep(img) {
  object-fit: contain;
}
.uni-name {
  font-size: 23px;
  font-weight: 900;
  color: #2d508a;
  line-height: 1.2;
}
.qr-code-container {
  position: absolute;
  bottom: 100px;
  left: 50%;
  transform: translateX(-50%);
  background-color: white;
  padding: 8px;
  border-radius: 12px;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
  z-index: 2;
}
.qr-code {
  width: 70px;
  height: 70px;
  display: block;
}
.card-bottom-section {
  flex-grow: 1;
  padding: 20px;
  padding-top: 40px;
  padding-bottom: 10px;
  color: white;
  display: flex;
  flex-direction: column;
  justify-content: end;
  align-items: center;
}
.info-list {
  list-style: none;
  padding: 0;
  margin: 0;
  width: 100%;
  text-align: center;
}
.info-list li {
  display: flex;
  justify-content: space-between;
  font-weight: 700;
  margin-bottom: 10px;
  padding: 0 5px;
}

.info-list li .label {
  font-size: 11px !important;
  opacity: 0.9;
}
.info-list li .value {
  font-size: 11px !important;
  direction: ltr;
  text-align: right;
}

.mini-title {
  opacity: 0.7;
}
.mini-shield {
  width: 12px;
  height: 13px;
  margin-block: auto;
  margin-inline-end: 3px;
  background-color: var(--back-student-card-color);
  clip-path: url(#shield-shape);
  box-sizing: border-box;
  border-radius: 2px;
}
</style>
