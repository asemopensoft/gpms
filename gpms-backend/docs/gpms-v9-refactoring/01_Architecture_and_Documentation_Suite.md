# التوثيق الهندسي والمعماري الشامل لنظام GPMS v9 (بعد إعادة الهيكلة الشاملة)

يحتوي هذا المستند المرجعي على التوثيق الكامل والمحدث للنسخة الإنتاجية من **نظام إدارة المشاريع البحثية والتخرج (GPMS v9)**، متضمناً المعمارية المستهدفة، نموذج التكامل مع نظام الجامعات (UMS)، مصفوفة الصلاحيات (`R01`–`R08`)، مخطط الكيانات والعلاقات (ERD)، آلات الحالات (State Machines)، ومخططات التتابع لجميع مسارات العمل (`WF01`–`WF27`).

---

## 1. مخطط سياق النظام المحدّث (Updated System Context Diagram)

```mermaid
flowchart TB
    subgraph Actors["الأدوار والمستخدمون (R01 - R08)"]
        R01["R01: المدير العام للنظام"]
        R02["R02: مسؤول الوزارة / المنسق المركزي"]
        R03["R03: مدخل البيانات"]
        R04["R04: مسؤول الجامعة"]
        R05["R05: رئيس القسم الأكاديمي"]
        R06["R06: المشرف الأكاديمي"]
        R07["R07: الطالب / ممثل الفريق"]
        R08["R08: الزائر العام"]
    end

    subgraph GPMS["منظومة GPMS v9 (Backend & Frontend)"]
        FE["gpms-frontend (Vue 3 + Vuetify 3)"]
        API["GPMS Scoped REST APIs (GPMSScopedMVS + GPMSRolePermission)"]
        SVC["Domain Services Layer (Project / Team / Proposal / Suggestion / Execution / Eligibility / Audit / Settings)"]
        DB[("GPMS Database (gpms_db.sqlite3)")]
    end

    subgraph External["الأنظمة المرجعية المشتركة (Read-Only Integration)"]
        CORE["OpenSoftCoreV41 (Auth, User, Organization, Screen)"]
        UMS["نظام الجامعات UMS (Student, StudentBatch, Section, Specialization, AcademicYear)"]
    end

    Actors --> FE
    FE --> API
    API --> SVC
    SVC --> DB
    SVC -->|Read-Only via UMSIntegrationBridge| UMS
    API -->|Identity & Organization Scope| CORE
```

---

## 2. مخطط الحاويات والطبقات البرمجية (Updated Container & Layer Diagram)

```mermaid
flowchart LR
    subgraph Presentation["طبقة العرض (gpms-frontend)"]
        Portal["StudentPortalHubView (P01-P09)"]
        Workspaces["Custom Workflow Views (Projects, Teams, Proposals, Rubric, Gantt, Ideas)"]
        Generic["InitializationView + DataAutoListGPMS (Lookup Tables)"]
    end

    subgraph APILayer["طبقة الـ API والأمان (gpms/apis + gpms/permissions.py)"]
        ScopedMVS["GPMSScopedMVS"]
        RolePerm["GPMSRolePermission & GPMSAccessControl"]
    end

    subgraph ServiceLayer["طبقة خدمات المجال السلطوية (gpms/services/)"]
        PS["ProjectService"]
        TS["TeamService"]
        PRS["ProposalService"]
        SS["SuggestionService"]
        ES["ExecutionService"]
        ELS["EligibilityService"]
        UMSBridge["UMSIntegrationBridge"]
        AS["AuditService"]
        STS["SettingsService"]
    end

    Presentation --> ScopedMVS
    ScopedMVS --> RolePerm
    ScopedMVS --> PS & TS & PRS & SS & ES
    PS & TS & PRS & SS & ES --> ELS & UMSBridge & AS & STS
```

---

## 3. مخطط تكامل الهوية والأهلية مع نظام الجامعات (UMS Identity & Eligibility Integration Diagram)

```mermaid
sequenceDiagram
    actor Student as الطالب المتصل (R07)
    participant API as ProjectTeamMVS / SuggestedProjectMVS
    participant ELS as EligibilityService
    participant Bridge as UMSIntegrationBridge
    participant UMS as UMS Read-Only Source

    Student->>API: طلب تشكيل فريق أو انضمام (WF06 / WF07 / WF08)
    API->>ELS: require_eligible_student(request.user)
    ELS->>Bridge: get_student_by_user(user)
    Bridge->>UMS: استعلام بيانات الطالب والسجل الأكاديمي (Student + StudentBatch)
    UMS-->>Bridge: StudentProfileDTO (student_id, batch_id, branch_id, section_id, specialization_id, level_number, student_status)
    Bridge-->>ELS: StudentProfileDTO
    ELS->>ELS: فحص حالة الطالب الدراسية (ACTIVE / UNDER_REVIEW مسموح؛ موقوف/منسحب/مفصول/خريج مرفوض - BR10)
    ELS->>ELS: فحص مطابقة الجامعة والتخصص والمستوى للمشروع (BR06, BR07, BR08)
    ELS->>ELS: فحص عدم وجود عضوية نشطة أخرى في النظام (BR12)
    ELS-->>API: مصادقة الأهلية مكتملة
```

---

## 4. مخطط الصلاحيات وعزل النطاق المؤسسي (Authorization & Organizational Scope Diagram)

| رمز الدور | المسمى الوظيفي | النطاق المؤسسي (Scope) | الصلاحيات الأساسية المعتمدة |
|---|---|---|---|
| `R01` | المدير العام للنظام | شامل لجميع الجامعات | إدارة كاملة، اعتماد ونشر المشاريع، الإعدادات، التدقيق |
| `R02` | المنسق المركزي / الوزارة | شامل لجميع الجامعات | مراجعة ونشر المشاريع المقترحة ومراجعات التعديل، نشر مجموعات المعايير |
| `R03` | مدخل البيانات | جامعته / المسودات | إدخال مسودات المشاريع، التصنيفات، رحلة الطالب، الأسئلة الشائعة (دون نشر مباشر للمشاريع) |
| `R04` | مسؤول الجامعة | جامعته / كلياته | تحديد القسم العلمي المسؤول للفرق متعددة الأقسام (`BR16`)، استنساخ الخطة السنوية، الرد على الاستفسارات |
| `R05` | رئيس القسم الأكاديمي | قسمه العلمي في جامعته | اعتماد الفرق وتعيين المشرفين (`BR17`)، البت في طلبات الانضمام والانسحاب، القرار النهائي للبروبوزل، تحويل أفكار الطلاب (`BR39`)، أرشفة المشاريع المكتملة |
| `R06` | المشرف الأكاديمي | الفرق المسندة إليه | مراجعة وتقييم نسخ البروبوزل (`WF14`)، مراجعة تحديثات تقدم الفرق (`WF25`) |
| `R07` | الطالب / ممثل الفريق | فريقه وجامعته | استعراض المشاريع المؤهلة، تشكيل فريق، انضمام مباشر/بطلب، انسحاب مباشر/بطلب، تقديم فكرة، ورفع نسخ البروبوزل وتحديثات التقدم (لممثل الفريق) |
| `R08` | الزائر العام | البيانات العامة المنشورة | تصفح المشاريع المنشورة، معرض المشاريع المنفذة، المسارات، الأسئلة الشائعة، وإرسال استفسار تواصل |

---

## 5. مخطط الكيانات والعلاقات المحدّث (Updated Database ERD)

```mermaid
erDiagram
    SuggestedProject ||--o{ SuggestedProjectRevision : "revisions (BR04)"
    SuggestedProject ||--o{ SuggestedProjectSpecialization : "specializations"
    SuggestedProject ||--o{ SuggestedProjectLevel : "levels"
    SuggestedProject ||--o{ SuggestedProjectUniversity : "universities"
    SuggestedProject ||--o{ ProjectTeam : "teams"
    SuggestedProject ||--o{ StudentSuggestion : "source_suggestions (BR39)"
    ProjectTeam ||--|{ TeamMember : "members (Unique Active Student BR12)"
    ProjectTeam ||--o{ TeamJoinRequest : "join_requests (FIFO BR19)"
    ProjectTeam ||--o{ TeamWithdrawalRequest : "withdrawal_requests (BR21-BR24)"
    ProjectTeam ||--o| StudentProposal : "proposal"
    ProjectTeam ||--o{ TeamProgressUpdate : "progress_updates (WF25)"
    ProjectTeam ||--o| ExecutedProject : "executed_project (WF26)"
    StudentProposal ||--|{ ProposalVersion : "versions (Immutable PDF BR27-BR28)"
    ProposalVersion ||--o{ ProposalReview : "supervisor_reviews"
    ProposalVersion ||--o{ ProposalChairDecision : "chair_decisions"
    CriteriaSet ||--|{ SelectionCriterion : "criteria (Sum=100% BR30)"
    RoadmapTemplate ||--|{ MasterRoadmapPhase : "master_phases"
    YearlyRoadmap ||--|{ YearlyRoadmapPhase : "yearly_phases"
    YearlyRoadmapPhase ||--o{ TeamProgressUpdate : "team_updates"
```

---

## 6. آلة حالات نشر وتعديل المشروع المقترح (Project Publication & Revision State Machine)

```mermaid
stateDiagram-v2
    [*] --> DRAFT : إنشاء مشروع أو تحويل فكرة طالب (WF01 / WF20)
    DRAFT --> PENDING_REVIEW : إرسال للمراجعة المركزية (WF02)
    PENDING_REVIEW --> PUBLISHED : اعتماد ونشر مركزي R01/R02 (WF03)
    PENDING_REVIEW --> CHANGES_REQUESTED : طلب تعديلات (WF03)
    PENDING_REVIEW --> REJECTED : رفض (WF03)
    CHANGES_REQUESTED --> PENDING_REVIEW : إعادة إرسال بعد التعديل (WF02)
    PUBLISHED --> DRAFT : إلغاء نشر (بشرط عدم وجود أي فريق نشط أو قيد التشكيل - BR03 / WF05)
    PUBLISHED --> PUBLISHED : تعديل بعد النشر ينشئ SuggestedProjectRevision ويُفعّل بعد اعتماد R01/R02 (BR04 / WF04)
```

---

## 7. آلة حالات دورة حياة الفريق (Team Lifecycle State Machine)

```mermaid
stateDiagram-v2
    [*] --> FORMING : طالب مؤهل ينشئ الفريق ويصبح ممثلاً (WF07)
    FORMING --> FORMING : انضمام مباشر (WF08) أو انسحاب مباشر (WF19)
    FORMING --> PENDING_SECTION : رفع للاعتماد (فريق متعدد الأقسام - WF09)
    FORMING --> PENDING_APPROVAL : رفع للاعتماد (فريق قسم واحد أو اكتمال الحد الأقصى - WF08/WF09)
    PENDING_SECTION --> PENDING_APPROVAL : تحديد القسم المسؤول من إدارة الجامعة R04 (WF10 / BR16)
    PENDING_APPROVAL --> APPROVED : اعتماد رئيس القسم R05 + تعيين المشرف ذرياً (WF11 / BR17)
    PENDING_APPROVAL --> REJECTED : رفض الفريق وتحرير مقاعد الطلاب (WF11)
    APPROVED --> IN_PROGRESS : الاعتماد النهائي للبروبوزل من رئيس القسم (WF15)
    IN_PROGRESS --> COMPLETED : إتمام المشروع وأرشفته في ExecutedProject (WF26)
```

---

## 8. آلة حالات دورة حياة البروبوزل ونسخه (Proposal & Version State Machine)

```mermaid
stateDiagram-v2
    [*] --> NOT_SUBMITTED : تأسيس سجل البروبوزل
    NOT_SUBMITTED --> WAITING_TEAM_APPROVAL : رفع v1 PDF والفريق في PENDING_SECTION / PENDING_APPROVAL (WF12)
    NOT_SUBMITTED --> PENDING_SUPERVISOR_REVIEW : رفع v1 PDF والفريق APPROVED (WF12)
    WAITING_TEAM_APPROVAL --> PENDING_SUPERVISOR_REVIEW : اعتماد الفريق وتعيين المشرف (WF13 / BR26)
    WAITING_TEAM_APPROVAL --> BLOCKED_TEAM_REJECTED : رفض الفريق (WF11)
    PENDING_SUPERVISOR_REVIEW --> PENDING_HEAD_DECISION : موافقة المشرف المعين على أحدث نسخة (WF14)
    PENDING_SUPERVISOR_REVIEW --> CHANGES_REQUESTED : طلب تعديلات من المشرف (WF14)
    PENDING_SUPERVISOR_REVIEW --> REJECTED : رفض من المشرف (WF14)
    PENDING_HEAD_DECISION --> FINAL_APPROVED : اعتماد نهائي من رئيس القسم على نفس النسخة (WF15)
    PENDING_HEAD_DECISION --> CHANGES_REQUESTED : طلب تعديلات من رئيس القسم (WF15)
    PENDING_HEAD_DECISION --> REJECTED : رفض نهائي من رئيس القسم (WF15)
    CHANGES_REQUESTED --> PENDING_SUPERVISOR_REVIEW : رفع نسخة جديدة v(N+1) PDF من ممثل الفريق (WF16 / BR28 / BR29)
    REJECTED --> CHANGES_REQUESTED : إعادة فتح بقرار مبرر من رئيس القسم أو المنسق (D-16)
```

---

## 9. مخططات التتابع للمسارات الحرجة (Sequence Diagrams for Key Workflows)

### 9.1 مسار طلبات الانضمام بعد التشكيل بترتيب الأسبقية FIFO (`WF17` / `BR18`–`BR19`)
```mermaid
sequenceDiagram
    actor Student as طالب راغب بالانضمام
    actor Chair as رئيس القسم المسؤول (R05)
    participant API as TeamJoinRequestMVS
    participant TS as TeamService
    participant ELS as EligibilityService

    Student->>API: POST /api/v1/gpms/join-request/ (fk_team, reason)
    API->>TS: submit_join_request(team, student, reason)
    TS->>ELS: check_team_compatibility(student, team)
    TS-->>Student: طلب انضمام معلق (PENDING) بوقت تقديم دقيق (submitted_at)
    Chair->>API: PATCH /api/v1/gpms/join-request/{id}/approve/
    API->>TS: process_join_request(join_request, approve=True)
    TS->>TS: التحقق من عدم وجود طلب PENDING أقدم لنفس الفريق (FIFO - BR19)
    TS->>ELS: إعادة فحص الأهلية والسعة وعدم وجود عضوية نشطة أخرى
    TS->>TS: إضافة الطالب لجدول TeamMember وتحديث حالة الطلب إلى APPROVED
```

### 9.2 مسار الانسحاب قبل الاعتماد وبعد الاعتماد ونقل صفة الممثل (`WF18`–`WF19` / `BR20`–`BR24`)
```mermaid
sequenceDiagram
    actor Member as عضو أو ممثل الفريق
    actor Chair as رئيس القسم المسؤول (R05)
    participant TS as TeamService
    participant STS as SettingsService

    alt قبل اعتماد الفريق (FORMING / PENDING_SECTION / PENDING_APPROVAL)
        Member->>TS: withdraw_before_approval(team) (WF19 / BR20)
        TS->>TS: تحويل العضوية إلى WITHDRAWN فوراً
        TS->>TS: إذا كان المنسحب هو الممثل -> ترقية أقدم عضو نشط متبقٍ لممثل الفريق (BR24)
        TS->>TS: إذا نقص العدد عن الحد الأدنى -> إعادة الفريق إلى FORMING
    else بعد اعتماد الفريق (APPROVED / IN_PROGRESS)
        Member->>TS: submit_withdrawal_request(reason) (WF18)
        TS->>STS: فحص مهلة الأيام التقويمية (BR21) ومرحلة قفل الخارطة السنوية (BR22)
        TS->>TS: فحص عدم نزول العدد المتبقي عن min_size_at_creation (BR23)
        Chair->>TS: process_withdrawal_request(approve=True)
        TS->>TS: تحويل العضوية إلى WITHDRAWN ونقل صفة الممثل تلقائياً إن لزم (BR24)
    end
```

### 9.3 مسار اقتراح فكرة طالب وتحويلها إلى مسودة مشروع (`WF20` / `BR39`)
```mermaid
sequenceDiagram
    actor Student as الطالب (R07)
    actor Chair as رئيس القسم / المنسق (R05/R02)
    participant SS as SuggestionService
    participant PS as SuggestedProject

    Student->>SS: submit_suggestion(title, problem, proposed_solution, fk_output_type, fk_track)
    SS-->>Student: StudentSuggestion (PENDING)
    Chair->>SS: review_suggestion(decision_status=APPROVED)
    SS->>SS: التحقق من عدم تحويل الفكرة مسبقاً (fk_approved_project is None)
    SS->>PS: إنشاء SuggestedProject بحالة DRAFT ونسخة تأسيسية v1
    SS->>SS: ربط suggestion.fk_approved_project بالمشروع الجديد وتحويل حالتها إلى CONVERTED
```

### 9.4 مسار تحديثات التقدم وإتمام وأرشفة المشروع المنفذ (`WF25`–`WF26`)
```mermaid
sequenceDiagram
    actor Rep as ممثل الفريق (R07)
    actor Sup as المشرف الأكاديمي المعين (R06)
    actor Chair as رئيس القسم المسؤول (R05)
    participant ES as ExecutionService

    Rep->>ES: submit_progress_update(team, phase, progress_percent, description) (WF25)
    ES-->>Rep: TeamProgressUpdate (PENDING_REVIEW)
    Sup->>ES: review_progress_update(status=APPROVED, supervisor_feedback)
    ES-->>Sup: TeamProgressUpdate (APPROVED)
    Chair->>ES: complete_and_archive_project(team, outcome_summary, final_score) (WF26)
    ES->>ES: التحقق من أن البروبوزل FINAL_APPROVED
    ES->>ES: إنشاء/تحديث ExecutedProject مع لقطة كاملة لأعضاء الفريق والمشرف وتحويل الفريق إلى COMPLETED
```

---

## 10. بنية شاشات الواجهة الأمامية ومسارات التنقل (Frontend Screen & Route Architecture)

| المجموعة | المسار (Route) | المكون الفعلي (Component) | نوع الشاشة |
|---|---|---|---|
| الرئيسية | `gpms/dashboard` | `GPMSDashboardView.vue` | لوحة متابعة إحصائية حية ومفلترة حسب الدور |
| بوابة الطالب والزائر | `gpms/student-portal` | `StudentPortalHubView.vue` | بوابة موحدة للطلاب والزوار (`P01`–`P09`) وفحص الأهلية (`WF06`) |
| إدارة المشاريع | `gpms/suggested-projects` | `SuggestedProjectsView.vue` | إدارة دورة المسودة، المراجعة المركزية، النشر، وإصدارات التعديل (`WF01`–`WF05`) |
| إدارة المشاريع | `gpms/executed-projects` | `ExecutedProjectsView.vue` | معرض المشاريع المنفذة والأرشيف الأكاديمي (`P03` / `WF26`) |
| الفرق والطلاب | `gpms/teams` | `TeamsManagementView.vue` | تشكيل الفرق، الانضمام المباشر، تحديد القسم، الاعتماد وتعيين المشرف، وإتمام المشروع (`WF07`–`WF11`, `WF26`) |
| الفرق والطلاب | `gpms/join-requests` | `TeamJoinRequestsView.vue` | صندوق معالجة طلبات الانضمام بترتيب الأسبقية FIFO (`WF17` / `BR19`) |
| الفرق والطلاب | `gpms/withdrawal-requests` | `TeamWithdrawalRequestsView.vue` | صندوق معالجة طلبات الانسحاب بعد الاعتماد (`WF18` / `BR21`–`BR24`) |
| المقترحات والبروبوزل | `gpms/student-suggestions` | `StudentIdeasWorkspaceView.vue` | تقديم أفكار الطلاب وتحويل المقبول منها إلى مسودات مشاريع (`P08` / `WF20` / `BR39`) |
| المقترحات والبروبوزل | `gpms/proposals` | `ProposalReviewWorkflowView.vue` | رفع نسخ البروبوزل PDF، تنزيل محمي، مراجعة المشرف، قرار رئيس القسم، وإعادة الفتح (`WF12`–`WF16`, `D-16`) |
| الإرشاد والتقييم | `gpms/journey-steps` | `AcademicJourneyStepperView.vue` | الخط الزمني التفاعلي لرحلة الطالب الأكاديمية (`P05`) |
| الإرشاد والتقييم | `gpms/criteria-sets` | `EvaluationCriteriaRubricView.vue` | إدارة مجموعات ومعايير التقييم وميزان الأوزان 100% (`WF22` / `BR30`) |
| الإرشاد والتقييم | `gpms/yearly-roadmaps` | `YearlyRoadmapGanttView.vue` | الخارطة الزمنية السنوية وتحديثات تقدم الفرق ومراجعة المشرف (`WF23`–`WF25`) |
| التصنيفات والإعدادات | `gpms/output-types`, `gpms/project-tracks`, إلخ | `InitializationView.vue` + `DataAutoListGPMS.js` | جداول التهيئة المرجعية الموحدة |
| الإعدادات والتدقيق | `gpms/faqs` | `FAQAccordionView.vue` | مركز المعرفة والأسئلة الشائعة (`P07`) |
| الإعدادات والتدقيق | `gpms/audit-logs` | `AuditLogStreamView.vue` | سجل التدقيق والأمان وفاحص التغييرات JSON Diff (`WF27` / `BR35`) |

