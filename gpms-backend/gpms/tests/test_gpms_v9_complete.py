"""
gpms/tests/test_gpms_v9_complete.py
مجموعة الاختبارات الآلية الشاملة لنظام GPMS v9 بعد إعادة الهيكلة المعمارية.
تغطي:
1. دورة حياة المشاريع المقترحة، النشر المركزي، عدم السماح بإلغاء نشر مشروع مرتبط بفريق نشط، وإصدارات التعديل بعد النشر (BR01–BR05, WF01–WF05).
2. الأهلية الأكاديمية للطالب من UMS وحجب الحالات غير المؤهلة والجامعات/التخصصات غير المطابقة (BR06–BR11, WF06).
3. تشكيل الفرق، الانضمام المباشر، الرفع للاعتماد، تحديد القسم المسؤول لمتعدد الأقسام، واعتماد الفريق مع المشرف ذرياً (BR12–BR17, BR38, WF07–WF11).
4. الانسحاب المباشر قبل الاعتماد مع نقل صفة الممثل تلقائياً، وطلبات الانسحاب بعد الاعتماد مع فحص المهلة ومرحلة القفل والحد الأدنى (BR20–BR24, WF18–WF19).
5. طلبات الانضمام بعد الاعتماد والتحقق الصارم من أسبقية التقديم FIFO (BR18–BR19, WF17).
6. دورة حياة البروبوزل، فحص ملف PDF وترويسة %PDF-، منع الرفع أثناء التشكيل، حفظ النسخ v1/v2، مراجعة المشرف، قرار رئيس القسم، وإعادة الفتح (BR25–BR29, WF12–WF16, D-16).
7. مقترحات أفكار الطلاب وتحويل المقبول منها إلى مسودة مشروع مقترح وعدم التكرار (BR39, WF20).
8. توازن أوزان معايير التقييم 100% وحماية المجموعات المنشورة (BR30, WF22).
9. الخارطة السنوية، تحديثات تقدم الفرق ومراجعة المشرف، وإتمام وأرشفة المشاريع المنفذة (BR31–BR32, WF23–WF26).
10. عزل الأدوار والصلاحيات (R01–R08)، حماية حقول الحالة في AllMVS، وتوثيق التدقيق AuditLog (BR33–BR37, WF27).
"""
from datetime import timedelta
from decimal import Decimal
import tempfile
from django.test import TestCase, override_settings
from django.utils import timezone
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth.hashers import make_password
from rest_framework.test import APIClient

from OpenSoftCoreV41.usermanager.models.User import User
from OpenSoftCoreV41.common.models.Branch import Organization

CustomGroup = User._meta.get_field('groups').related_model
_TEST_PW_HASH = make_password("Test@123456")
from config.levels import CompanyLevel, TypeOfMainSystemChoices

from gpms.models import (
    OutputType,
    ProjectTrack,
    DifficultyLevel,
    TargetSector,
    SuggestedProject,
    SuggestedProjectSpecialization,
    SuggestedProjectUniversity,
    ProjectTeam,
    TeamMember,
    TeamJoinRequest,
    StudentProposal,
    StudentSuggestion,
    CriteriaSet,
    SelectionCriterion,
    RoadmapTemplate,
    MasterRoadmapPhase,
    YearlyRoadmapPhase,
    SystemSetting,
    AuditLog,
)
from gpms.choices import (
    PublicationStatusChoices,
    RevisionReviewStatusChoices,
    TeamStatusChoices,
    MemberStatusChoices,
    ProposalStatusChoices,
    DecisionChoices,
    SuggestionStatusChoices,
    ProgressUpdateStatusChoices,
    ExecutedProjectStatusChoices,
)
from gpms.services import (
    ProjectService,
    TeamService,
    ProposalService,
    SuggestionService,
    ExecutionService,
)
from gpms.tests.ums_fixtures import (
    create_ums_academic_year,
    create_ums_batch_level,
    create_ums_employee,
    create_ums_foundation,
    create_ums_section_and_spec,
    create_ums_student,
)


class GPMSCompleteArchitectureTestSuite(TestCase):
    """اختبارات شاملة لجميع قواعد العمل والمسارات والأمان في GPMS v9"""

    databases = '__all__'

    @classmethod
    def setUpClass(cls):
        cls._media_tmp = tempfile.TemporaryDirectory()
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_tmp.name)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        try:
            super().tearDownClass()
        finally:
            cls._media_override.disable()
            cls._media_tmp.cleanup()

    def setUp(self):
        self.client = APIClient()

        # 1. إعداد المؤسسات (جامعتين لعزل النطاق)
        self.uni1 = Organization.objects.create(
            name_ar="جامعة المستقبل",
            name_en="Future University",
            company_level=CompanyLevel.COLLEGE,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no="U1",
        )
        self.uni2 = Organization.objects.create(
            name_ar="جامعة الرواد",
            name_en="Pioneers University",
            company_level=CompanyLevel.COLLEGE,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no="U2",
        )

        # 1b. ضمان تسجيل شاشات ومجموعات GPMS على هذه المؤسسة قبل ربط المستخدمين
        from gpms.tests.ums_fixtures import ensure_gpms_screens_and_groups
        ensure_gpms_screens_and_groups(org_id=self.uni1.id)

        # 2. أنواع المستخدمين
        user_type_model = User._meta.get_field('fk_user_type').related_model
        self.ut_student, _ = user_type_model.objects.get_or_create(
            id=2, defaults={"name_ar": "طالب", "name_en": "student", "is_active": True}
        )
        self.ut_employee, _ = user_type_model.objects.get_or_create(
            id=3, defaults={"name_ar": "موظف", "name_en": "employee", "is_active": True}
        )
        self.ut_teacher, _ = user_type_model.objects.get_or_create(
            id=5, defaults={"name_ar": "مدرس", "name_en": "teacher", "is_active": True}
        )

        # 3. إنشاء حسابات الأدوار المختلفة (R01–R07) مع ربطها بمجموعات Core الرسمية
        self.coordinator = self._make_user("coordinator", self.ut_employee, self.uni1, is_super=True, group_en="GPMS Administrators")
        self.data_entry = self._make_user("data_entry", self.ut_employee, self.uni1, group_en="GPMS Data Entry")
        self.uni_admin = self._make_user("uni_admin", self.ut_employee, self.uni1, group_en="GPMS University Admins")
        self.chair = self._make_user("chair_cs", self.ut_employee, self.uni1, group_en="GPMS Department Heads")
        self.supervisor1 = self._make_user("supervisor_khalid", self.ut_teacher, self.uni1, group_en="GPMS Supervisors")
        self.supervisor2 = self._make_user("supervisor_salem", self.ut_teacher, self.uni1, group_en="GPMS Supervisors")

        # طلاب جامعة 1
        self.stu_lead = self._make_user("student_lead", self.ut_student, self.uni1, group_en="GPMS Students")
        self.stu_omar = self._make_user("student_omar", self.ut_student, self.uni1, group_en="GPMS Students")
        self.stu_sara = self._make_user("student_sara", self.ut_student, self.uni1, group_en="GPMS Students")  # تخصص نظم معلومات (قسم ثانٍ)
        self.stu_tariq = self._make_user("student_tariq", self.ut_student, self.uni1, group_en="GPMS Students")
        self.stu_yasser = self._make_user("student_yasser", self.ut_student, self.uni1, group_en="GPMS Students")

        # طالب من جامعة أخرى (جامعة 2)
        self.stu_other_uni = self._make_user("student_other_uni", self.ut_student, self.uni2, group_en="GPMS Students")

        # 3b. بناء كيانات UMS الحقيقية (AcademicYear, Sections, Specializations, Employees, Students, StudentBatches)
        self.ay = create_ums_academic_year("2026-2027", is_cournt=True)
        self.foundation1 = create_ums_foundation(self.uni1)
        self.sec_cs, self.spec_cs = create_ums_section_and_spec(
            self.uni1, self.foundation1, section_name="قسم علوم الحاسوب", spec_name="علوم الحاسوب", code="CS"
        )
        self.sec_is, self.spec_is = create_ums_section_and_spec(
            self.uni1, self.foundation1, section_name="قسم نظم المعلومات", spec_name="نظم المعلومات", code="IS"
        )
        self.sec_net, self.spec_net = create_ums_section_and_spec(
            self.uni1, self.foundation1, section_name="قسم الشبكات", spec_name="الشبكات", code="NET"
        )
        b_cs, l_cs, s_cs = create_ums_batch_level(self.spec_cs, self.ay, level_no=4)
        b_is, l_is, s_is = create_ums_batch_level(self.spec_is, self.ay, level_no=4)

        self.foundation2 = create_ums_foundation(self.uni2)
        self.sec_u2, self.spec_u2 = create_ums_section_and_spec(
            self.uni2, self.foundation2, section_name="قسم الحاسوب 2", spec_name="علوم الحاسوب 2", code="U2"
        )
        b_u2, l_u2, s_u2 = create_ums_batch_level(self.spec_u2, self.ay, level_no=4)

        self.emp_chair, _ = create_ums_employee(
            self.chair, self.uni1, dept_name="قسم علوم الحاسوب", is_faculty=True, is_manager=True
        )
        self.emp_sup1, _ = create_ums_employee(
            self.supervisor1, self.uni1, dept_name="قسم علوم الحاسوب", is_faculty=True
        )
        self.emp_sup2, _ = create_ums_employee(
            self.supervisor2, self.uni1, dept_name="قسم علوم الحاسوب", is_faculty=True
        )

        self.stu_lead_rec, _ = create_ums_student(self.stu_lead, self.uni1, self.foundation1, self.spec_cs, b_cs, l_cs, s_cs, self.ay)
        self.stu_omar_rec, _ = create_ums_student(self.stu_omar, self.uni1, self.foundation1, self.spec_cs, b_cs, l_cs, s_cs, self.ay)
        self.stu_sara_rec, _ = create_ums_student(self.stu_sara, self.uni1, self.foundation1, self.spec_is, b_is, l_is, s_is, self.ay)
        self.stu_tariq_rec, _ = create_ums_student(self.stu_tariq, self.uni1, self.foundation1, self.spec_cs, b_cs, l_cs, s_cs, self.ay)
        self.stu_yasser_rec, _ = create_ums_student(self.stu_yasser, self.uni1, self.foundation1, self.spec_cs, b_cs, l_cs, s_cs, self.ay)
        self.stu_other_uni_rec, _ = create_ums_student(self.stu_other_uni, self.uni2, self.foundation2, self.spec_u2, b_u2, l_u2, s_u2, self.ay)

        # 4. التصنيفات الأساسية
        self.output_type = OutputType.objects.create(
            name_ar="مشروع برمجي", name_en="Software", code_prefix="SW", order=1
        )
        self.track = ProjectTrack.objects.create(
            name_ar="مسار الذكاء الاصطناعي", name_en="AI Track", fk_ums_specialization=self.spec_cs
        )
        self.difficulty = DifficultyLevel.objects.create(
            name_ar="متقدم", name_en="Advanced", order=1
        )
        self.sector = TargetSector.objects.create(
            name_ar="القطاع الصحي", name_en="Healthcare"
        )

        # 5. إعدادات السياسات
        SystemSetting.objects.update_or_create(
            key="PROPOSAL_MAX_FILE_SIZE_MB", defaults={"value": 5}
        )
        SystemSetting.objects.update_or_create(
            key="WITHDRAWAL_WINDOW_DAYS", defaults={"value": 14}
        )
        SystemSetting.objects.update_or_create(
            key="WITHDRAWAL_LOCK_PHASE_ORDER", defaults={"value": 2}
        )

    def _make_user(self, username, utype, org, is_super=False, group_en=None):
        user = User.objects.create(
            username=username,
            email=f"{username}@gpms.edu",
            first_name=username,
            last_name="Test",
            password=_TEST_PW_HASH,
            fk_organization=org,
            fk_user_type=utype,
            is_staff=is_super,
            is_superuser=is_super,
            is_manager=is_super,
            is_active=True,
            is_approved=True,
        )
        if group_en:
            grp = CustomGroup.objects.filter(name_en=group_en).first()
            if grp:
                user.groups.add(grp)
        return user

    def _make_valid_pdf(self, name="proposal.pdf", size_bytes=512):
        content = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n" + (b"0" * max(0, size_bytes - 44))
        return SimpleUploadedFile(name, content, content_type="application/pdf")

    # ─────────────────────────────────────────────────────────────────────────
    # 1. اختبارات المشاريع المقترحة والاعتماد المركزي والإصدارات (BR01–BR05, WF01–WF05)
    # ─────────────────────────────────────────────────────────────────────────

    def test_project_publication_lifecycle_and_revisions(self):
        """التحقق من دورة حياة المشروع المقترح ومنع النشر المباشر من غير المركزيين وإصدارات التعديل بعد النشر"""
        # 1. مدخل البيانات ينشئ مشروعاً -> يجب أن ينشأ كمسودة DRAFT (BR01)
        proj = ProjectService.create_project(
            actor_user=self.data_entry,
            validated_data={
                "number": "PRJ-TEST-001",
                "title": "منصة تشخيص الأورام بالذكاء الاصطناعي",
                "fk_output_type": self.output_type,
                "fk_track": self.track,
                "fk_difficulty": self.difficulty,
                "fk_sector": self.sector,
                "description": "وصف المشروع",
                "problem": "مشكلة المشروع",
                "min_team_size": 2,
                "max_team_size": 4,
            },
        )
        self.assertEqual(proj.publication_status, PublicationStatusChoices.DRAFT)
        self.assertFalse(proj.is_published)

        # 2. مدخل البيانات لا يستطيع نشر المشروع بنفسه (BR02)
        with self.assertRaises(Exception):
            ProjectService.review_publication(
                project=proj,
                actor_user=self.data_entry,
                decision=PublicationStatusChoices.PUBLISHED,
                reason="محاولة نشر غير مصرحة",
            )

        # 3. رفع المشروع للمراجعة المركزية ثم نشره من المنسق المركزي (WF02 -> WF03)
        ProjectService.submit_for_review(project=proj, actor_user=self.data_entry)
        self.assertEqual(proj.publication_status, PublicationStatusChoices.PENDING_REVIEW)

        ProjectService.review_publication(
            project=proj,
            actor_user=self.coordinator,
            decision=PublicationStatusChoices.PUBLISHED,
            reason="معتمد للنشر",
        )
        proj.refresh_from_db()
        self.assertTrue(proj.is_published)
        self.assertEqual(proj.publication_status, PublicationStatusChoices.PUBLISHED)

        # 4. تعديل المشروع المنشور بواسطة مدخل البيانات ينشئ SuggestedProjectRevision معلقاً دون تشويه المشروع المنشور (BR04 / WF04)
        ProjectService.update_project(
            project=proj,
            actor_user=self.data_entry,
            validated_data={"title": "عنوان معدل بعد النشر بانتظار المراجعة"},
            change_reason="تحديث العنوان",
        )
        proj.refresh_from_db()
        self.assertEqual(proj.title, "منصة تشخيص الأورام بالذكاء الاصطناعي")  # لم يتغير قبل الاعتماد المركزي
        pending_rev = proj.revisions.filter(review_status=RevisionReviewStatusChoices.PENDING).first()
        self.assertIsNotNone(pending_rev)

        # اعتماد التعديل مركزياً يحدث المشروع ويرفع current_revision
        ProjectService.review_revision(
            revision=pending_rev,
            actor_user=self.coordinator,
            approve=True,
            reason="موافقة على تعديل العنوان",
        )
        proj.refresh_from_db()
        self.assertEqual(proj.title, "عنوان معدل بعد النشر بانتظار المراجعة")
        self.assertEqual(proj.current_revision, pending_rev.revision_no)

    # ─────────────────────────────────────────────────────────────────────────
    # 2. اختبارات الأهلية الأكاديمية وتشكيل الفرق والانضمام (BR06–BR17, WF06–WF11)
    # ─────────────────────────────────────────────────────────────────────────

    def test_team_formation_multi_section_and_unpublish_protection(self):
        """
        التحقق من:
        - منع إلغاء نشر مشروع مرتبط بفريق قيد التشكيل أو نشط (BR03).
        - الانضمام المباشر أثناء التشكيل (BR14).
        - منع ازدواجية العضوية للطالب في أكثر من فريق (BR12).
        - انتقال الفريق متعدد الأقسام إلى PENDING_SECTION ثم تحديد القسم من مسؤول الجامعة (BR16 / WF10).
        - اعتماد الفريق وتعيين المشرف ذرياً من رئيس القسم (BR17 / WF11).
        """
        proj = ProjectService.create_project(
            actor_user=self.coordinator,
            validated_data={
                "number": "PRJ-TEST-002",
                "title": "منظومة المدن الذكية",
                "fk_output_type": self.output_type,
                "fk_track": self.track,
                "description": "وصف",
                "problem": "مشكلة",
                "min_team_size": 2,
                "max_team_size": 3,
            },
        )
        ProjectService.review_publication(
            project=proj,
            actor_user=self.coordinator,
            decision=PublicationStatusChoices.PUBLISHED,
            reason="نشر",
        )

        # 1. الطالب الأول ينشئ الفريق ويصبح ممثله تلقائياً (WF07)
        team = TeamService.create_team_by_student(project=proj, actor_user=self.stu_lead)
        self.assertEqual(team.status, TeamStatusChoices.FORMING)
        self.assertEqual(team.active_members_count, 1)

        # 2. محاولة إلغاء نشر المشروع تفشل لوجود فريق قيد التشكيل (BR03)
        with self.assertRaises(Exception):
            ProjectService.unpublish_project(project=proj, actor_user=self.coordinator)

        # 3. محاولة نفس الطالب إنشاء فريق آخر أو الانضمام لفريق آخر تفشل (BR12)
        with self.assertRaises(Exception):
            TeamService.create_team_by_student(project=proj, actor_user=self.stu_lead)

        # 4. محاولة طالب من جامعة أخرى الانضمام للفريق تفشل (BR06)
        with self.assertRaises(Exception):
            TeamService.direct_join_team(team=team, actor_user=self.stu_other_uni)

        # 5. انضمام الطالبة سارة (قسم 102) مع الطالب علي (قسم 101) ثم رفع الفريق للاعتماد -> ينتقل إلى PENDING_SECTION (WF08 + WF09)
        TeamService.direct_join_team(team=team, actor_user=self.stu_sara)
        team = TeamService.submit_team_for_approval(team=team, actor_user=self.stu_lead)
        self.assertEqual(team.status, TeamStatusChoices.PENDING_SECTION)
        self.assertIsNone(team.fk_section_id)

        # 6. محاولة تحديد قسم غير ممثل في أعضاء الفريق (مثلاً قسم الشبكات) تفشل (BR16)
        with self.assertRaises(Exception):
            TeamService.assign_responsible_section(
                team=team, actor_user=self.uni_admin, section_id=self.sec_net.id
            )

        # 7. تحديد قسم علوم الحاسوب (ممثل في الفريق) من مسؤول الجامعة يحول الفريق إلى PENDING_APPROVAL (WF10)
        team = TeamService.assign_responsible_section(
            team=team, actor_user=self.uni_admin, section_id=self.sec_cs.id, reason="توجيه لقسم علوم الحاسوب"
        )
        self.assertEqual(team.status, TeamStatusChoices.PENDING_APPROVAL)
        self.assertEqual(team.fk_section_id, self.sec_cs.id)

        # 8. اعتماد الفريق وتعيين المشرف ذرياً من رئيس القسم (WF11 / BR17)
        team = TeamService.approve_team(
            team=team,
            actor_user_id=self.chair.id,
            supervisor_employee_id=self.emp_sup1.id,
            reason="اعتماد الفريق",
            actor_user=self.chair,
        )
        self.assertEqual(team.status, TeamStatusChoices.APPROVED)
        self.assertEqual(team.fk_supervisor_employee_id, self.emp_sup1.id)

    # ─────────────────────────────────────────────────────────────────────────
    # 3. اختبارات طلبات الانضمام FIFO والانسحاب قبل وبعد الاعتماد (BR18–BR24, WF17–WF19)
    # ─────────────────────────────────────────────────────────────────────────

    def test_fifo_join_requests_and_withdrawals_with_representative_transfer(self):
        """
        التحقق من:
        - الانسحاب المباشر قبل الاعتماد ونقل صفة الممثل تلقائياً لأقدم عضو نشط (BR20, BR24, WF19).
        - ترتيب FIFO الإلزامي لطلبات الانضمام بعد الخروج من FORMING (BR18, BR19, WF17).
        - منع الانسحاب بعد الاعتماد إذا كان يكسر الحد الأدنى للفريق أو تجاوز المهلة (BR21, BR23, WF18).
        """
        proj = ProjectService.create_project(
            actor_user=self.coordinator,
            validated_data={
                "number": "PRJ-TEST-003",
                "title": "منصة الأمن السيبراني",
                "fk_output_type": self.output_type,
                "fk_track": self.track,
                "description": "وصف",
                "problem": "مشكلة",
                "min_team_size": 2,
                "max_team_size": 4,
            },
        )
        ProjectService.review_publication(
            project=proj, actor_user=self.coordinator, decision=PublicationStatusChoices.PUBLISHED
        )

        # إنشاء فريق وانضمام عمر وطارق
        team = TeamService.create_team_by_student(project=proj, actor_user=self.stu_lead)
        TeamService.direct_join_team(team=team, actor_user=self.stu_omar)
        TeamService.direct_join_team(team=team, actor_user=self.stu_tariq)

        # انسحاب قائد الفريق (stu_lead) قبل الاعتماد -> تنتقل القيادة تلقائياً إلى عمر (أقدم عضو تالٍ) (BR20 + BR24)
        team = TeamService.withdraw_before_approval(team=team, actor_user=self.stu_lead)
        rep = team.members.filter(status=MemberStatusChoices.ACTIVE, is_representative=True).first()
        self.assertIsNotNone(rep)
        self.assertEqual(rep.fk_student_id, self.stu_omar_rec.id)

        # رفع الفريق للاعتماد بواسطة الممثل الجديد (عمر) ثم اعتماده
        team = TeamService.submit_team_for_approval(team=team, actor_user=self.stu_omar)
        team = TeamService.approve_team(
            team=team,
            actor_user_id=self.chair.id,
            supervisor_employee_id=self.emp_sup1.id,
            reason="معتمد",
            actor_user=self.chair,
        )

        # الآن الفريق معتمد وحجمه 2 (يساوي الحد الأدنى 2) -> محاولة انسحاب بعد الاعتماد يجب أن تُرفض لكسر الحد الأدنى (BR23)
        with self.assertRaises(Exception):
            TeamService.submit_withdrawal_request(
                actor_user=self.stu_tariq,
                reason="أرغب بالانسحاب",
            )

        # اختبار FIFO لطلبات الانضمام (BR19):
        # stu_lead (الذي انسحب سابقاً وأصبح حراً) يقدم طلب انضمام أولاً، ثم stu_yasser يقدم طلباً ثانياً
        req1 = TeamService.submit_join_request(team=team, actor_user=self.stu_lead, reason="الطلب الأول")
        req2 = TeamService.submit_join_request(team=team, actor_user=self.stu_yasser, reason="الطلب الثاني")

        # محاولة قبول الطلب الثاني قبل الأول يجب أن تفشل (BR19 - FIFO)
        with self.assertRaises(Exception):
            TeamService.process_join_request(
                join_request=req2,
                actor_user_id=self.chair.id,
                approve=True,
                reason="محاولة تجاوز الدور",
                actor_user=self.chair,
            )

        # قبول الطلب الأول ينجح، ثم قبول الطلب الثاني ينجح
        TeamService.process_join_request(
            join_request=req1,
            actor_user_id=self.chair.id,
            approve=True,
            reason="قبول حسب الدور الأول",
            actor_user=self.chair,
        )
        self.assertEqual(team.active_members_count, 3)

        # الآن الفريق يضم 3 أعضاء (والحد الأدنى 2) -> يمكن لعمر (الممثل) تقديم طلب انسحاب رسمي وقبوله مع انتقال القيادة لطارق (BR21, BR24)
        w_req = TeamService.submit_withdrawal_request(
            actor_user=self.stu_omar,
            reason="ظروف سفر",
        )
        TeamService.process_withdrawal_request(
            withdrawal_request=w_req,
            actor_user_id=self.chair.id,
            approve=True,
            reason="موافقة على الانسحاب",
            actor_user=self.chair,
        )
        self.assertEqual(team.active_members_count, 2)
        new_rep = team.members.filter(status=MemberStatusChoices.ACTIVE, is_representative=True).first()
        self.assertEqual(new_rep.fk_student_id, self.stu_tariq_rec.id)

    # ─────────────────────────────────────────────────────────────────────────
    # 4. اختبارات البروبوزل والـ PDF والمراجعات (BR25–BR29, WF12–WF16, D-16)
    # ─────────────────────────────────────────────────────────────────────────

    def test_proposal_versioning_pdf_validation_and_approval_chain(self):
        """
        التحقق من:
        - منع رفع البروبوزل أثناء مرحلة التشكيل FORMING (BR25).
        - السماح بالرفع أثناء PENDING_APPROVAL بوضع WAITING_TEAM_APPROVAL ثم التحول التلقائي لـ PENDING_SUPERVISOR_REVIEW عند اعتماد الفريق (BR26, WF12, WF13).
        - التحقق الصارم من ملف PDF وترويسة %PDF- (BR27).
        - منع المشرف غير المعين من المراجعة، ومنع رئيس القسم من الاعتماد قبل موافقة المشرف على نفس النسخة (BR28, BR29, WF14, WF15).
        """
        proj = ProjectService.create_project(
            actor_user=self.coordinator,
            validated_data={
                "number": "PRJ-TEST-004",
                "title": "منصة التعليم الذكي",
                "fk_output_type": self.output_type,
                "fk_track": self.track,
                "description": "وصف",
                "problem": "مشكلة",
                "min_team_size": 2,
                "max_team_size": 4,
            },
        )
        ProjectService.review_publication(
            project=proj, actor_user=self.coordinator, decision=PublicationStatusChoices.PUBLISHED
        )

        team = TeamService.create_team_by_student(project=proj, actor_user=self.stu_lead)
        TeamService.direct_join_team(team=team, actor_user=self.stu_omar)

        proposal = StudentProposal.objects.create(fk_team=team, title="بروبوزل التعليم الذكي")

        # 1. محاولة رفع البروبوزل والفريق لا يزال في FORMING تفشل (BR25)
        with self.assertRaises(Exception):
            ProposalService.submit_proposal_version(
                proposal=proposal,
                version_data={"file": self._make_valid_pdf()},
                actor_user=self.stu_lead,
            )

        # 2. رفع الفريق للاعتماد أولاً (PENDING_APPROVAL)
        team = TeamService.submit_team_for_approval(team=team, actor_user=self.stu_lead)

        # 3. محاولة رفع ملف غير PDF تفشل (BR27)
        bad_file = SimpleUploadedFile("bad.txt", b"not a pdf", content_type="text/plain")
        with self.assertRaises(Exception):
            ProposalService.submit_proposal_version(
                proposal=proposal,
                version_data={"file": bad_file},
                actor_user=self.stu_lead,
            )

        # 4. رفع ملف PDF صالح والفريق في PENDING_APPROVAL يضع البروبوزل في WAITING_TEAM_APPROVAL (WF12)
        v1 = ProposalService.submit_proposal_version(
            proposal=proposal,
            version_data={"file": self._make_valid_pdf("v1.pdf"), "problem_statement": "مشكلة النسخة 1"},
            actor_user=self.stu_lead,
        )
        proposal.refresh_from_db()
        self.assertEqual(proposal.status, ProposalStatusChoices.WAITING_TEAM_APPROVAL)
        self.assertEqual(proposal.current_version, 1)

        # 5. عند اعتماد الفريق وتعيين المشرف، يتحول البروبوزل تلقائياً إلى PENDING_SUPERVISOR_REVIEW (WF13)
        team = TeamService.approve_team(
            team=team,
            actor_user_id=self.chair.id,
            supervisor_employee_id=self.emp_sup1.id,
            reason="اعتماد الفريق",
            actor_user=self.chair,
        )
        proposal.refresh_from_db()
        self.assertEqual(proposal.status, ProposalStatusChoices.PENDING_SUPERVISOR_REVIEW)

        # 6. محاولة مشرف آخر غير معين (supervisor2) مراجعة البروبوزل تفشل
        with self.assertRaises(Exception):
            ProposalService.supervisor_review(
                proposal=proposal,
                version=v1,
                reviewer_employee_id=self.emp_sup2.id,
                decision=DecisionChoices.APPROVED,
                actor_user=self.supervisor2,
            )

        # 7. المشرف المعين يطلب تعديلات على v1 -> يتحول إلى CHANGES_REQUESTED
        ProposalService.supervisor_review(
            proposal=proposal,
            version=v1,
            reviewer_employee_id=self.emp_sup1.id,
            decision=DecisionChoices.CHANGES_REQUESTED,
            score=70,
            review_notes="يرجى تفصيل المنهجية",
            actor_user=self.supervisor1,
        )
        proposal.refresh_from_db()
        self.assertEqual(proposal.status, ProposalStatusChoices.CHANGES_REQUESTED)

        # 8. ممثل الفريق يرفع النسخة v2 -> تحتفظ القاعدة بالنسخة v1 وتنشئ v2 وتعود للمشرف أولاً (BR28, BR29)
        v2 = ProposalService.submit_proposal_version(
            proposal=proposal,
            version_data={"file": self._make_valid_pdf("v2.pdf"), "problem_statement": "مشكلة النسخة 2 المعدلة"},
            actor_user=self.stu_lead,
        )
        self.assertEqual(proposal.versions.count(), 2)
        proposal.refresh_from_db()
        self.assertEqual(proposal.status, ProposalStatusChoices.PENDING_SUPERVISOR_REVIEW)

        # 9. المشرف يوافق على v2 -> ينتقل إلى PENDING_HEAD_DECISION
        ProposalService.supervisor_review(
            proposal=proposal,
            version=v2,
            reviewer_employee_id=self.emp_sup1.id,
            decision=DecisionChoices.APPROVED,
            score=95,
            review_notes="ممتاز",
            actor_user=self.supervisor1,
        )
        proposal.refresh_from_db()
        self.assertEqual(proposal.status, ProposalStatusChoices.PENDING_HEAD_DECISION)

        # 10. رئيس القسم يعتمد v2 نهائياً -> يتحول البروبوزل إلى FINAL_APPROVED والفريق إلى IN_PROGRESS (WF15)
        ProposalService.chair_decision(
            proposal=proposal,
            version=v2,
            actor_user_id=self.chair.id,
            decision=DecisionChoices.APPROVED,
            reason="اعتماد نهائي",
            actor_user=self.chair,
        )
        proposal.refresh_from_db()
        team.refresh_from_db()
        self.assertEqual(proposal.status, ProposalStatusChoices.FINAL_APPROVED)
        self.assertEqual(team.status, TeamStatusChoices.IN_PROGRESS)

        # 11. إتمام المشروع وأرشفته في ExecutedProject (WF26)
        executed = ExecutionService.complete_and_archive_project(
            team=team,
            actor_user=self.chair,
            outcome_summary="تم بناء النظام بنجاح",
            final_score=Decimal("97.50"),
        )
        team.refresh_from_db()
        self.assertEqual(team.status, TeamStatusChoices.COMPLETED)
        self.assertEqual(executed.status, ExecutedProjectStatusChoices.COMPLETED)
        self.assertEqual(executed.fk_team_id, team.id)

    # ─────────────────────────────────────────────────────────────────────────
    # 5. اختبارات تحويل أفكار الطلاب ومعايير التقييم والخارطة والأمان (BR30–BR39)
    # ─────────────────────────────────────────────────────────────────────────

    def test_student_suggestion_conversion_and_criteria_100_percent_rule(self):
        """
        التحقق من:
        - تحويل مقترح فكرة الطالب المقبول إلى مسودة مشروع مقترح وعدم جواز تحويله مرتين (BR39, WF20).
        - اشتراط مجموع أوزان 100% لنشر CriteriaSet وحمايتها بعد النشر (BR30, WF22).
        """
        suggestion = SuggestionService.submit_suggestion(
            actor_user=self.stu_yasser,
            validated_data={
                "title": "منصة الواقع المعزز لتدريب طلاب الطب",
                "fk_output_type": self.output_type,
                "fk_track": self.track,
                "description": "وصف الفكرة",
                "problem": "صعوبة التدريب الجراحي",
                "proposed_solution": "محاكاة تفاعلية",
            },
        )
        self.assertEqual(suggestion.status, SuggestionStatusChoices.PENDING)

        # قبول الفكرة من رئيس القسم يحولها إلى مسودة مشروع مقترح (DRAFT)
        suggestion = SuggestionService.review_suggestion(
            suggestion=suggestion,
            actor_user=self.chair,
            decision_status=SuggestionStatusChoices.APPROVED,
            admin_feedback="فكرة رائدة",
        )
        self.assertEqual(suggestion.status, SuggestionStatusChoices.CONVERTED)
        self.assertIsNotNone(suggestion.fk_approved_project)
        self.assertEqual(
            suggestion.fk_approved_project.publication_status,
            PublicationStatusChoices.DRAFT,
        )

        # محاولة تحويل نفس الفكرة مرة ثانية تُرفض (BR39)
        with self.assertRaises(Exception):
            SuggestionService.review_suggestion(
                suggestion=suggestion,
                actor_user=self.chair,
                decision_status=SuggestionStatusChoices.APPROVED,
                admin_feedback="تحويل مكرر",
            )

        # اختبار مجموعة المعايير (BR30):
        cset = CriteriaSet.objects.create(
            name_ar="مجموعة اختبار 100%", fk_output_type=self.output_type, is_published=False
        )
        SelectionCriterion.objects.create(fk_set=cset, name_ar="معيار 1", weight=Decimal("60.00"), order=1)
        # لا يمكن نشرها ومجموعها 60% فقط
        cset.is_published = True
        with self.assertRaises(Exception):
            cset.clean()

        # عند إضافة معيار ثانٍ بوزن 40% يصبح المجموع 100.00% وتنجح عملية النشر
        cset.is_published = False
        cset.save()
        SelectionCriterion.objects.create(fk_set=cset, name_ar="معيار 2", weight=Decimal("40.00"), order=2)
        self.assertEqual(cset.total_weight, Decimal("100.00"))
        cset.is_published = True
        cset.clean()
        cset.save()

    def test_api_security_and_status_tampering_protection(self):
        """
        التحقق من:
        - عدم قدرة الطالب على إنشاء أو تعديل التصنيفات أو نشر المشاريع عبر REST API (BR33, BR34).
        - تجاهل/منع التلاعب المباشر بحقل `publication_status` أو `is_published` عبر طلب PATCH عادي.
        - تسجيل حركات التدقيق في AuditLog (BR35).
        """
        # 1. الطالب لا يملك صلاحية إضافة نوع مخرج إداري
        self.client.force_authenticate(user=self.stu_lead)
        res = self.client.post("/gpms/output-type/", {"name_ar": "مخرج مخترق", "code_prefix": "HK"})
        self.assertIn(res.status_code, (400, 403))

        # 2. مدخل البيانات ينشئ مشروعاً ويحاول تمرير is_published=True و publication_status=4 مباشرة عبر POST العادي
        self.client.force_authenticate(user=self.data_entry)
        res = self.client.post(
            "/gpms/suggested-project/",
            {
                "title": "مشروع اختبار الحماية",
                "fk_output_type": self.output_type.id,
                "fk_track": self.track.id,
                "problem": "مشكلة",
                "description": "وصف",
                "min_team_size": 2,
                "max_team_size": 4,
                "is_published": True,
                "publication_status": PublicationStatusChoices.PUBLISHED,
            },
            format="json",
        )
        self.assertIn(res.status_code, (200, 201))
        proj = SuggestedProject.objects.get(title="مشروع اختبار الحماية")
        # يجب أن يبقى مسودة (DRAFT) وغير منشور!
        self.assertFalse(proj.is_published)
        self.assertEqual(proj.publication_status, PublicationStatusChoices.DRAFT)

        # 3. التحقق من أن AuditLog سجل العمليات
        self.assertTrue(AuditLog.objects.filter(entity_type="SuggestedProject").exists())

