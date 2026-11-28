# دليل تسليم مزامنة وتضمين GPMS لبوابة الطالب والمشرف (Portal Handoff)

**الهدف:** تمكين مسؤول نظام البوابة (`portals-system-backend` + `portal_system_frontend`) من تضمين شاشات الطالب (`R07`) والمشرف الأكاديمي (`R06`) ومزامنة بيانات مشاريع التخرج مع نظام الجامعات (`نظام الجامعات` — UMS) عبر آلية المزامنة القياسية في النواة (`OpenSoftCoreV41.gate_sync`) باستخدام معرّفات `ex_id` (UUID)، دون أي تعديل على `OpenSoftCoreV41`.

---

## 1. ملخص توزيع الأدوار والمسؤوليات

| النظام | الأدوار المستضافة | المسؤولية |
|---|---|---|
| **نظام الجامعات (UMS — Master)** | `R01` مدير النظام، `R02` مسؤول الوزارة، `R03` مدخل البيانات، `R04` مسؤول الجامعة/الكلية، `R05` رئيس القسم | المصدر الرسمي لكافة جداول GPMS (52 جدولاً)، اعتماد النشر، اعتماد الفرق وتعيين المشرفين، قرارات رئيس القسم على الخطط، تشكيل وجدولة لجان المناقشة، واعتماد الدرجات النهائية. |
| **البوابة (Portal — عبر `gate_sync`)** | `R07` الطالب، `R06` المشرف الأكاديمي | العمليات اليومية المتواصلة: استعراض بنك المشاريع، تكوين الفرق والدعوات وطلبات الانضمام/الانسحاب، تقديم البروبوزل ومراجعة المشرف، متابعة الخارطة السنوية وتحديثات التقدم، اجتماعات الإشراف والحضور، وإدخال درجة المشرف قبل الاعتماد النهائي. |

---

## 2. خطوات التضمين السريع في البوابة (Backend)

1. **إضافة تطبيق `gpms`** إلى `INSTALLED_APPS` في `portals-system-backend/core/settings.py` وتضمين مساراته تحت `/api/gpms/` في `urls.py`:
   ```python
   path('api/gpms/', include('gpms.urls')),
   ```
2. **تشغيل الترحيلات (Migrations):**
   ```bash
   python manage.py migrate gpms
   ```
   > **ملاحظة:** جميع موديلات GPMS الـ 52 تحتوي على الحقل القياسي `ex_id` (UUIDField مفهرس)، بما في ذلك `ProjectTrackSpecialization` بعد الترحيل `0017_add_ex_id_to_project_track_specialization`.
3. **بذر شاشات البوابة فقط (طالب R07 + مشرف R06) دون التأثير على شاشات البوابة الحالية:**
   ```bash
   python manage.py seed_gpms_screens --target=portal
   ```
   - يربط الأمر النظام والشاشات حصراً عبر `System.name_en='GPMS System'` و`Screen.route` (لا يعتمد على أي `id` ثابت ولا يحذف أو يعدّل أي شاشة تابعة لأنظمة البوابة الأخرى).
4. **تفعيل مصانع المزامنة من جهة نظام الجامعات (UMS):**
   في `نظام الجامعات/sync/factories/default.py`:
   ```python
   from gpms.sync_factories import register_gpms_sync_factories
   register_gpms_sync_factories()
   ```
   - تُسجَّل كافة الجداول الـ 44 ضمن مجموعة مزامنة مستقلة `group='gpms'` مرتّبة طوبولوجياً بالأولوية (`priority: 10 → 470`) لضمان إنشاء الجداول الأب قبل الجداول الابن.

---

## 3. خريطة ربط المعرفات الخارجية (`ex_id` Cross-System Mapping)

تعتمد المزامنة على `ex_id` بدلاً من أرقام `id` المحلية التي تختلف بين قاعدة UMS وقاعدة البوابة.

### أ. العلاقات المباشرة (`ForeignKey` / `OneToOneField`)
تُترجم تلقائياً عبر `RelationMapType(model=..., field='ex_id')` داخل `gpms/sync_factories.py`، وتشمل:
- `fk_branch` / `fk_created_by_org` ↔ `OpenSoftCoreV41.common.Organization.ex_id`
- `fk_created_by` / `fk_approved_by` / `fk_reviewed_by` / `fk_invited_by` / `fk_actor` / `fk_recipient` / `fk_ratified_by` / `fk_replied_by` ↔ `OpenSoftCoreV41.usermanager.User.ex_id`
- كافة العلاقات الداخلية بين جداول GPMS ↔ `ex_id` للجدول المرتبط.

### ب. المراجع الأكاديمية الخارجية (`Soft Integer Refs` عبر `EXTERNAL_UMS_REF_MAP`)
يُصدر `GPMSSyncBaseSerializer` تلقائياً حقول `*_ex_id` المرافقة عند الإرسال ويُترجمها للمعرف المحلي عند الاستقبال:

| الحقل في GPMS | جدول UMS (المصدر) | جدول البوابة (الهدف) | الحقل المُصدَّر بالمزامنة |
|---|---|---|---|
| `fk_student_id`, `fk_invited_student_id`, `fk_submitted_by_id`, `fk_submitted_by_student_id` | `student_affairs_student` | `students_student` (`students.Student`) | `*_ex_id` |
| `fk_student_batch_id` | `student_affairs_studentbatch` | `students_studentacademic` (`students.StudentAcademic`) | `fk_student_batch_ex_id` |
| `fk_supervisor_employee_id`, `fk_employee_id`, `fk_reviewer_employee_id`, `fk_reviewed_by_employee_id` | `employee_affairs_employee` | `courses_instructor` (`courses.Instructor`) | `*_ex_id` |
| `fk_academic_year_id` | `system_management_academicyear` | `students_academicyear` (`students.AcademicYear`) | `fk_academic_year_ex_id` |
| `fk_section_id` | `system_management_section` | `coordination_acceptance_section` (`Section`) | `fk_section_ex_id` |
| `fk_specialization_id`, `fk_ums_specialization_id` | `system_management_specialization` | `coordination_acceptance_major` (`Major`) | `*_ex_id` |

> **توافق تلقائي في الجسر (`gpms/services/ums_bridge.py`):** تم تحديث الجسر ليتعرف تلقائياً على جداول البوابة (`students_student`, `students_studentacademic`, `courses_instructor`, `coordination_acceptance_section`, `coordination_acceptance_major`, `students_academicyear`) بالإضافة إلى جداول UMS الفعلية على PostgreSQL (`BOOLEAN = FALSE/TRUE` و`is_cournt`).

---

## 4. جدول الجداول المشمولة بالمزامنة (44 جدولاً) وترتيبها

### أ. مزامنة باتجاه واحد: `UMS → Portal` (`can_pull=False` — 28 جدولاً)

| الأولوية | الموديل | نطاق الفرع (`branch_field`) | مرفقات ملفات | الغرض في البوابة |
|---:|---|---|---|---|
| 10 | `OutputType` | عام | — | تصنيف أنواع المخرجات |
| 20 | `ProjectTrack` | عام | — | المسارات الإرشادية |
| 30 | `ProjectTrackSpecialization` | عام | — | ربط المسارات بالتخصصات |
| 40 | `DifficultyLevel` | عام | — | مستويات الصعوبة |
| 50 | `TargetSector` | عام | — | القطاعات المستهدفة |
| 60 | `Tag` | عام | — | وسوم المشاريع |
| 70 | `SuggestedProject` | عام | — | بنك المشاريع المعتمدة والمنشورة |
| 80 | `SuggestedProjectSpecialization` | عام | — | التخصصات المؤهلة للمشروع |
| 90 | `SuggestedProjectLevel` | عام | — | المستويات المؤهلة للمشروع |
| 100 | `SuggestedProjectUniversity` | `fk_branch` | — | الجامعات المتاح لها المشروع |
| 110 | `ProjectTag` | عام | — | ربط الوسوم بالمشاريع |
| 120 | `JourneyStep` | عام | `attachment` | دليل رحلة الطالب الأكاديمية |
| 130 | `CriteriaSet` | `fk_branch` | — | مجموعات معايير تقييم المشرف |
| 140 | `SelectionCriterion` | `fk_set__fk_branch` | — | بنود وأوزان معايير التقييم |
| 150 | `RoadmapTemplate` | عام | — | قالب الخارطة (مرجع إلزامي لـ `YearlyRoadmap`) |
| 160 | `MasterRoadmapPhase` | عام | — | مراحل القالب الرئيسي |
| 170 | `YearlyRoadmap` | `fk_branch` | — | الخارطة السنوية المعتمدة للجامعة |
| 180 | `YearlyRoadmapPhase` | `fk_yearly_roadmap__fk_branch` | — | مراحل وتواريخ الخارطة السنوية |
| 190 | `SharedService` | عام | — | الخدمات المشتركة للطالب |
| 200 | `FAQCategory` | عام | — | تصنيفات الأسئلة الشائعة |
| 210 | `FAQ` | عام | — | الأسئلة الشائعة المنشورة |
| 220 | `EcosystemNode` | عام | — | خريطة النظام البيئي |
| 230 | `GradeScheme` | `fk_branch` | — | أوزان الدرجات المعتمدة (مرجع إلزامي لـ `TeamGradeRecord`) |
| 410 | `ProposalChairDecision` | `fk_proposal__fk_team__fk_branch` | — | قرار رئيس القسم النهائي على البروبوزل |
| 420 | `DefenseCommittee` | `fk_branch` | — | تشكيل لجنة المناقشة المعتمد في UMS |
| 430 | `DefenseCommitteeMember` | `fk_committee__fk_branch` | — | أعضاء لجنة المناقشة |
| 440 | `DefenseSession` | `fk_branch` | — | مواعيد وجلسات ومحاضر المناقشة |
| 450 | `ExecutedProject` | `fk_branch` | `summary_file` | أرشيف المشاريع المنفذة |

### ب. مزامنة ثنائية الاتجاه: `Portal ↔ UMS` (`can_pull=True` — 16 جدولاً)

| الأولوية | الموديل | نطاق الفرع (`branch_field`) | مرفقات | قاعدة فضّ التعارض (Authority Rule) |
|---:|---|---|---|---|
| 250 | `ProjectTeam` | `fk_branch` | — | البوابة تملك الإنشاء والتعديل أثناء `FORMING/PENDING_APPROVAL`؛ وUMS يملك حصراً الاعتماد وتعيين المشرف (`status >= APPROVED`, `fk_supervisor_employee_id`). |
| 260 | `TeamMember` | `fk_team__fk_branch` | — | البوابة تدير العضوية أثناء التكوين؛ وUMS هو المرجع بعد الاعتماد. |
| 270 | `TeamInvitation` | `fk_team__fk_branch` | — | البوابة تدير الدعوات وردود الطلاب أثناء التكوين. |
| 280 | `TeamJoinRequest` | `fk_team__fk_branch` | — | الطالب ينشئ الطلب في البوابة؛ الإدارة تعتمد/ترفض في UMS. |
| 290 | `TeamWithdrawalRequest` | `fk_team__fk_branch` | — | الطالب ينشئ طلب الانسحاب في البوابة؛ الإدارة تبتّ فيه في UMS. |
| 300 | `StudentSuggestion` | عام | — | الطالب يرفع الفكرة في البوابة؛ الإدارة تراجعها وتحوّلها لمشروع في UMS. |
| 310 | `StudentProposal` | `fk_team__fk_branch` | — | البوابة تحدّث التقديم ومراجعة المشرف؛ UMS يملك القرار النهائي لرئيس القسم. |
| 320 | `ProposalVersion` | `fk_proposal__fk_team__fk_branch` | `file` | سجل تراكمي غير قابل للتعديل (Append-only) يُنشأ في البوابة. |
| 330 | `ProposalReview` | `fk_version__fk_proposal__fk_team__fk_branch` | — | المشرف (`R06`) يُدخل تقييمه وملاحظاته في البوابة قبل قرار رئيس القسم. |
| 340 | `TeamProgressUpdate` | `fk_team__fk_branch` | `attachment` | الطالب يرفع الإنجاز والمشرف يعتمده في البوابة. |
| 350 | `SupervisionMeeting` | `fk_branch` | — | المشرف (`R06`) يوثّق الاجتماعات وتنبيهات التعثر في البوابة. |
| 360 | `MeetingAttendance` | `fk_meeting__fk_branch` | — | المشرف يسجل حضور أعضاء الفريق في البوابة. |
| 370 | `TeamGradeRecord` | `fk_branch` | — | المشرف يُدخل `supervisor_score` أثناء `DRAFT` فقط؛ UMS يملك `defense_score` والاعتماد (`RATIFIED`) وبعده يصبح السجل للقراءة فقط في البوابة. |
| 380 | `StudentIndividualGrade` | `fk_team_grade__fk_branch` | — | المشرف يُدخل الدرجة/التعديل الفردي قبل الاعتماد؛ للقراءة فقط بعد `RATIFIED`. |
| 460 | `GPMSNotification` | `fk_recipient__fk_organization` | — | UMS يدفع إشعارات القرارات؛ البوابة تعكس `is_read` و`read_at`. |
| 470 | `ContactInquiry` | عام | — | الطالب يرسل الاستفسار من البوابة؛ الإدارة ترد من UMS. |

### ج. الجداول الحصرية بـ UMS (8 جداول — مستثناة من البوابة)
`SystemSetting`, `AuditLog`, `UserRoleAssignment`, `SuggestedProjectRevision`, `ProjectPublicationDecision`, `TeamDecisionLog`, `ContentPage`, `Announcement`.

---

## 5. شاشات الواجهة الأمامية المشمولة في البوابة (`--target=portal`)

تنتقل ملفات الواجهة من `gpms-frontend/src/pages/GPMS/` و`gpms-frontend/src/components/gpms/` و`gpms-frontend/src/utils/gpms*.js` و`gpms-frontend/src/styles/components/gpms.css` مباشرةً إلى `portal_system_frontend` دون أي تعارض مع `shared-project-v4`.

| المسار (`route`) | المكوّن (`component`) | الاسم العربي | الطالب (`R07`) | المشرف (`R06`) |
|---|---|---|:---:|:---:|
| `gpms-student-portal` | `StudentPortalHubView` | بوابة الطالب والأهلية الأكاديمية | نعم | — |
| `gpms-dashboard` | `DashBoard` | لوحة متابعة المشاريع | — | نعم |
| `gpms-suggested-projects` | `SuggestedProjectsView` | المشاريع المقترحة | نعم | نعم |
| `gpms-teams` | `TeamsManagementView` | فرق المشاريع | نعم | نعم |
| `gpms-join-requests` | `TeamJoinRequestsView` | طلبات الانضمام والانسحاب | نعم | — |
| `gpms-student-suggestions` | `StudentIdeasWorkspaceView` | مقترحات أفكار الطلاب | نعم | نعم |
| `gpms-proposals` | `ProposalReviewWorkflowView` | خطط المشاريع (البروبوزل) | نعم | نعم |
| `gpms-yearly-roadmaps` | `YearlyRoadmapGanttView` | الخارطة السنوية ومتابعة التقدم | نعم | نعم |
| `gpms-supervision-meetings` | `SupervisionMeetingsView` | اجتماعات الإشراف والمتابعة | نعم | نعم |
| `gpms-defense` | `DefenseManagementView` | لجان وجلسات المناقشة (عرض) | نعم | نعم |
| `gpms-grading` | `GradingEvaluationView` | التقييم والدرجات | عرض | إدخال درجة المشرف |
| `gpms-criteria-sets` | `EvaluationCriteriaSetsView` | معايير تقييم البروبوزل (عرض) | — | نعم |
| `gpms-executed-projects` | `ExecutedProjectsView` | أرشيف المشاريع المنفذة | نعم | نعم |
| `gpms-journey-steps` | `AcademicJourneyStepperView` | رحلة الطالب الأكاديمية | نعم | نعم |
| `gpms-faqs` | `FAQAccordionView` | الأسئلة الشائعة | نعم | نعم |
| `gpms-notifications` | `NotificationsInboxView` | مركز الإشعارات | نعم | نعم |
| `gpms-reports` | `GPMSReportsView` | تقارير الإشراف | — | نعم |

---

## 6. قائمة التحقق قبل تفعيل المزامنة في الإنتاج

1. التأكد من ضبط `SYNC_SYSTEM_ID` وتفعيل مجموعة المزامنة `gpms` في إعدادات `gate_sync` بين UMS والبوابة.
2. تنفيذ دورة مزامنة أولية (Initial Push) من UMS → Portal لجداول الأساس (`priority 10..230`) قبل فتح شاشات GPMS للطلاب والمشرفين في البوابة.
3. التحقق من مطابقة `ex_id` للمنظمات (`Organization`) والمستخدمين (`User`) والطلاب (`Student`) والمشرفين (`Instructor`) والسنوات الأكاديمية (`AcademicYear`) المزامَنة مسبقاً عبر مجموعة `default`.
4. اختبار دورة كاملة (End-to-End): تكوين فريق في البوابة ← اعتماد الفريق وتعيين المشرف في UMS ← مزامنة ← رفع بروبوزل ومراجعة المشرف في البوابة ← قرار رئيس القسم والمناقشة واعتماد الدرجة في UMS ← مزامنة وظهور النتيجة النهائية للقراءة فقط في البوابة.
