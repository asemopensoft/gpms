<template>
  <custom-btn type="print" print="certificate" class="my-16"
    >طباعة الشهادة</custom-btn
  >
  <v-card
    id="certificate"
    class="pa-10"
    style="
      border: 1px solid black;
      background-color: rgb(255 254 243);
      overflow: hidden;
    "
  >
    <div class="watermark">
      <v-img :src="acadmiclogo" style="width: 100%" />
    </div>
    <!-- العنوان العلوي بثلاث أعمدة -->
    <v-row class="text-center mb-6" align="center">
      <!-- الجهة اليمنى (عربي) -->
      <v-col cols="4" class="text-center">
        <div class="font-weight-bold custom-font-head">الجمهورية اليمنية</div>
        <div class="font-weight-bold custom-font-head">جامعة صنعاء</div>
        <div class="font-weight-bold custom-font-head">
          نيابة رئاسة الجامعة لشؤون الطلاب
        </div>
        <div class="font-weight-bold custom-font-head">
          <span>رقم الشهادة: {{ items.certificate_no }}</span
          ><br />
          <span>رقم الطالب: {{ items.academic_no }}</span>
        </div>
      </v-col>

      <!-- الشعار (في المنتصف) -->
      <v-col cols="4" class="text-center">
        <v-img :src="acadmiclogo" max-width="120" contain class="mx-auto" />
        <div
          class="font-weight-bold"
          style="font-family: 'Diwani Letter', serif; font-size: 40px"
        >
          شهادة تخرج
        </div>
        <div class="font-italic">Graduation Certificate</div>
      </v-col>

      <!-- الجهة اليسرى (إنجليزي) -->
      <v-col cols="4" class="text-center">
        <div class="font-weight-bold custom-font-head">
          The Republic of Yemen
        </div>
        <div class="font-weight-bold custom-font-head">Sanaa University</div>
        <div class="font-weight-bold custom-font-head">
          Vice Rector For Students' Affairs
        </div>
      </v-col>
    </v-row>

    <!-- محتوى الشهادة -->
    <v-row>
      <!-- الجهة اليمنى (عربي) -->
      <v-col cols="6" class="text-right custom-font-p" dir="rtl">
        <div class="d-flex py-1">
          <h2 class="custom-font-type">تشهد جامعة العلوم والتقنية كلية:</h2>
          <div class="dotted-line">
            {{ items.name_ar || "sssssssss" }}
          </div>
        </div>
        <div class="d-flex py-1">
          <h2 class="custom-font-type">بان الطالب:</h2>
          <div class="dotted-line">
            {{ items.name_ar || "sssssssss" }}
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">المولود في:</h2>
          <div class="dotted-line">
            {{ items.DOB }}
          </div>

          <h2 class="custom-font-type">بتاريخ:</h2>
          <div class="dotted-line">
            {{ items.POB_ar }}
          </div>
        </div>

        <div class="d-flex py-1"></div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">الجنسية:</h2>
          <div class="dotted-line">
            {{ items.nationality_ar }}
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">الدرجة العلمية:</h2>
          <div class="dotted-line">
            {{ items.degree }}
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">التخصص:</h2>
          <div class="dotted-line">
            {{ items.section_ar }}
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">تاريخ التخرج:</h2>
          <div class="dotted-line">
            <span class="pl-4">هجري {{ items.graduation_year_h }}</span>
            <span>ميلادي {{ items.graduation_year_m }}</span>
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">المعدل:</h2>
          <div class="dotted-line">
            <p class="pr-15">
              <span>%{{ items.cumulative_gpa }}</span>
              <span class="pr-4">
                المعدل التراكمي: {{ items.cumulative_total }}</span
              >
            </p>
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">التقدير:</h2>
          <div class="dotted-line">
            <p class="pr-15">
              جيد جداً
              <span class="pr-4" v-if="items.with_honour == true"
                >مع مرتبة الشرف</span
              >
            </p>
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">تاريخ الإصدار:</h2>
          <div class="dotted-line">
            <p class="pr-15">{{ items.certificate_issue_date }}</p>
          </div>
        </div>
      </v-col>

      <!-- الجهة اليسرى (إنجليزي) -->
      <v-col cols="6" class="text-left custom-font-p" dir="ltr">
        <div class="d-flex py-1">
          <h2 class="custom-font-type">Name:</h2>
          <div class="dotted-line">
            <p class="pl-15">{{ items.name_en }}</p>
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">Date of Birth:</h2>
          <div class="dotted-line">
            <p class="pl-15">{{ items.DOB }}</p>
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">Place of Birth:</h2>
          <div class="dotted-line">
            <p class="pl-15">{{ items.POB_en }}</p>
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">Nationality:</h2>
          <div class="dotted-line">
            <p class="pl-15">{{ items.nationality_en }}</p>
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">Degree:</h2>
          <div class="dotted-line">
            <p class="pl-15">{{ items.degree }}</p>
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">Major:</h2>
          <div class="dotted-line">
            <p class="pl-15">{{ items.section_en }}</p>
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">Graduation Year:</h2>
          <div class="dotted-line">
            <p class="pl-15">
              <span class="pr-4">Hijri {{ items.graduation_year_h }}</span>
              <span>Gregorian {{ items.graduation_year_m }}</span>
            </p>
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">Overall Grade:</h2>
          <div class="dotted-line">
            <p class="pl-15">{{ items.cumulative_gpa }}%</p>
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">Grade:</h2>
          <div class="dotted-line">
            <p class="pl-15">
              Very Good
              <span class="pl-4" v-if="items.with_honour == true"
                >With honors</span
              >
            </p>
          </div>
        </div>

        <div class="d-flex py-1">
          <h2 class="custom-font-type">Date of Issue:</h2>
          <div class="dotted-line">
            <p class="pl-15">{{ items.certificate_issue_date }}</p>
          </div>
        </div>
      </v-col>
    </v-row>

    <!-- التواقيع -->
    <v-row class="text-center pt-10">
      <v-col cols="3"
        ><strong class="custom-font-type" style="font-size: 20px"
          >مسجل الكلية<br />Faculty Registrar</strong
        ></v-col
      >
      <v-col cols="3"
        ><strong class="custom-font-type" style="font-size: 20px"
          >عميد الكلية<br />Dean of the Faculty</strong
        ></v-col
      >
      <v-col cols="3"
        ><strong class="custom-font-type" style="font-size: 20px"
          >المسجل العام<br />Registrar General</strong
        ></v-col
      >
      <v-col cols="3"
        ><strong class="custom-font-type" style="font-size: 20px"
          >نائب رئيس الجامعة لشؤون الطلاب<br />Vice Rector for Students'
          Affairs</strong
        ></v-col
      >
    </v-row>
  </v-card>
</template>

<script>
export default {
  data() {
    return {
      acadmiclogo: "./images/logoUds.png",
      // acadmiclogo: new URL("@/assets/acadmic-logo.png", import.meta.url).href,
      items: {},
      fk_student: this.$route.params.fk_student,
      academic_no: this.$route.params.academic_no,
    };
  },
  created() {
    this.getData();
  },
  methods: {
    async getData(params = this.$params) {
      return await this.$axios(
        "control/graduate/get_graduate_certificate/",
        {
          params: {
            fk_student: this.fk_student,
            academic_no: this.academic_no,
          },
        },
        params
      ).then((response) => (this.items = response.data));
    },
    printCertificate() {
      window.print();
    },
  },
};
</script>

<style scoped>
.custom-font-head {
  font-size: 20px;
  font-family: "Diwani Letter", serif;
}
.custom-font-p {
  font-size: 16px;
}
.dotted-line {
  position: relative;
  width: 100%;
  padding-block: 5px;
}

.dotted-line::after {
  content: "";
  position: absolute;
  inset: 0;
  bottom: 5px;
  width: 100%;
  border-bottom: 2px dotted black;
}
.custom-font-type {
  font-family: "Diwani Letter", serif;
  min-width: fit-content;
}
.watermark {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  opacity: 0.05;
  z-index: 0;
  width: 63%;
  max-width: 100%;
  height: auto;
  pointer-events: none;
}

@media print {
  #certificate {
    width: 100% !important;
    height: auto !important;
    page-break-after: avoid;
    page-break-inside: avoid;
    background-color: rgb(255, 254, 243) !important;
  }

  .watermark {
    font-size: 100px !important;
    max-width: 100%;
    word-wrap: break-word;
    white-space: normal;
    text-align: center;
  }

  body,
  html {
    width: 100%;
    height: 100%;
    margin: 0;
    padding: 0;
    background-color: rgb(255, 254, 243) !important;
  }

  .v-application {
    background: rgb(255, 254, 243) !important;
  }

  .v-card {
    box-shadow: red !important;
    border: 2px solid #000 !important;
  }

  * {
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
}
</style>
