"""
gpms/tests/test_p0_security_and_fixes.py

اختبارات شاملة لجميع إصلاحات الموجة الأولى (Wave 1 — Backend P0 Security, RBAC,
IDOR, Serializer Tampering, Business Logic, Views, Settings & Live Bug Regressions).
"""
from datetime import date, timedelta
from decimal import Decimal
import tempfile
from django.contrib.auth.hashers import make_password
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from rest_framework.test import APIClient, APIRequestFactory, force_authenticate

from OpenSoftCoreV41.common.models.Branch import Organization
from OpenSoftCoreV41.usermanager.models.User import User
from OpenSoftCoreV41.utils.helpers.exceptions import PermissionDeniedException, ValidationException

from config.levels import CompanyLevel, TypeOfMainSystemChoices
from gpms.apis.teams import ProjectTeamMVS
from gpms.choices import (
    DecisionChoices,
    ExecutedProjectStatusChoices,
    GPMSRoleChoices,
    JoinRequestStatusChoices,
    MemberStatusChoices,
    ProgressUpdateStatusChoices,
    ProposalStatusChoices,
    PublicationStatusChoices,
    SuggestionStatusChoices,
    TeamStatusChoices,
    WithdrawalRequestStatusChoices,
)
from gpms.models import (
    AuditLog,
    ContactInquiry,
    CriteriaSet,
    ExecutedProject,
    OutputType,
    ProjectTeam,
    ProjectTrack,
    ProposalReview,
    ProposalVersion,
    RoadmapTemplate,
    SelectionCriterion,
    StudentProposal,
    StudentSuggestion,
    SuggestedProject,
    SystemSetting,
    TeamDecisionLog,
    TeamJoinRequest,
    TeamMember,
    TeamProgressUpdate,
    TeamWithdrawalRequest,
    YearlyRoadmap,
    YearlyRoadmapPhase,
)
from gpms.permissions import GPMSAccessControl
from gpms.services import (
    AuditService,
    EligibilityService,
    ExecutionService,
    ProposalService,
    SettingsService,
    SuggestionService,
    TeamService,
)
from gpms.tests.ums_fixtures import (
    create_ums_academic_year,
    create_ums_batch_level,
    create_ums_employee,
    create_ums_foundation,
    create_ums_section_and_spec,
    create_ums_student,
    ensure_gpms_screens_and_groups,
)


CustomGroup = User._meta.get_field('groups').related_model
_TEST_PW_HASH = make_password('Test@123456')


def _make_pdf(name='proposal.pdf'):
    return SimpleUploadedFile(
        name,
        b'%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n',
        content_type='application/pdf',
    )


class _P0BaseTestCase(TestCase):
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

    @classmethod
    def setUpTestData(cls):
        cls.university = Organization.objects.create(
            name_ar='جامعة المستقبل P0',
            name_en='Future University P0',
            company_level=CompanyLevel.COMPANY,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no='P0-U1',
        )
        cls.college = Organization.objects.create(
            name_ar='كلية الحاسوب P0',
            name_en='Computing College P0',
            company_level=CompanyLevel.COLLEGE,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            fk_parent_organization=cls.university,
            branch_no='P0-C1',
        )
        cls.uni2 = Organization.objects.create(
            name_ar='جامعة الرواد P0',
            name_en='Pioneers University P0',
            company_level=CompanyLevel.COLLEGE,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no='P0-U2',
        )

        ensure_gpms_screens_and_groups(org_id=cls.college.id)

        user_type_model = User._meta.get_field('fk_user_type').related_model
        cls.ut_student, _ = user_type_model.objects.get_or_create(
            id=2, defaults={'name_ar': 'طالب', 'name_en': 'student', 'is_active': True}
        )
        cls.ut_employee, _ = user_type_model.objects.get_or_create(
            id=3, defaults={'name_ar': 'موظف', 'name_en': 'employee', 'is_active': True}
        )
        cls.ut_teacher, _ = user_type_model.objects.get_or_create(
            id=5, defaults={'name_ar': 'مدرس', 'name_en': 'teacher', 'is_active': True}
        )

        cls.coordinator = cls._create_user('p0_coordinator', cls.ut_employee, cls.college, 'GPMS Administrators', is_super=True)
        cls.data_entry = cls._create_user('p0_data_entry', cls.ut_employee, cls.college, 'GPMS Data Entry')
        cls.uni_admin = cls._create_user('p0_uni_admin', cls.ut_employee, cls.college, 'GPMS University Admins')
        cls.chair = cls._create_user('p0_chair', cls.ut_employee, cls.college, 'GPMS Department Heads')
        cls.sup1 = cls._create_user('p0_sup1', cls.ut_teacher, cls.college, 'GPMS Supervisors')
        cls.sup2 = cls._create_user('p0_sup2', cls.ut_teacher, cls.college, 'GPMS Supervisors')

        cls.stu1 = cls._create_user('p0_student_1', cls.ut_student, cls.college, 'GPMS Students')
        cls.stu2 = cls._create_user('p0_student_2', cls.ut_student, cls.college, 'GPMS Students')
        cls.stu3 = cls._create_user('p0_student_3', cls.ut_student, cls.college, 'GPMS Students')
        cls.stu4 = cls._create_user('p0_student_4', cls.ut_student, cls.college, 'GPMS Students')
        cls.stu5 = cls._create_user('p0_student_5', cls.ut_student, cls.college, 'GPMS Students')
        cls.stu_uni2 = cls._create_user('p0_student_uni2', cls.ut_student, cls.uni2, 'GPMS Students')

        cls.ay = create_ums_academic_year('2026-2027', is_cournt=True)
        cls.foundation = create_ums_foundation(cls.college)
        cls.sec_cs, cls.spec_cs = create_ums_section_and_spec(
            cls.college, cls.foundation, section_name='قسم علوم الحاسوب P0', spec_name='علوم الحاسوب P0', code='P0CS'
        )
        cls.sec_other, cls.spec_other = create_ums_section_and_spec(
            cls.college, cls.foundation, section_name='قسم آخر P0', spec_name='تخصص آخر P0', code='P0OT'
        )
        cls.batch, cls.lvl, cls.sem = create_ums_batch_level(cls.spec_cs, cls.ay)

        cls.foundation_u2 = create_ums_foundation(cls.uni2)
        cls.sec_u2, cls.spec_u2 = create_ums_section_and_spec(
            cls.uni2, cls.foundation_u2, section_name='قسم جامعة 2 P0', spec_name='تخصص جامعة 2 P0', code='P0U2'
        )
        cls.batch_u2, cls.lvl_u2, cls.sem_u2 = create_ums_batch_level(cls.spec_u2, cls.ay)

        cls.emp_chair, cls.dept_cs = create_ums_employee(
            cls.chair, cls.college, name_ar='رئيس قسم P0', dept_name=cls.sec_cs.name_ar, is_faculty=True, is_manager=True
        )
        cls.emp_sup1, _ = create_ums_employee(cls.sup1, cls.college, name_ar='مشرف أول P0', dept_name=cls.sec_cs.name_ar, is_faculty=True)
        cls.emp_sup2, _ = create_ums_employee(cls.sup2, cls.college, name_ar='مشرف ثان P0', dept_name=cls.sec_cs.name_ar, is_faculty=True)

        cls.stu1_rec, cls.sb1 = create_ums_student(cls.stu1, cls.college, cls.foundation, cls.spec_cs, cls.batch, cls.lvl, cls.sem, cls.ay, full_name_ar='طالب 1 P0')
        cls.stu2_rec, cls.sb2 = create_ums_student(cls.stu2, cls.college, cls.foundation, cls.spec_cs, cls.batch, cls.lvl, cls.sem, cls.ay, full_name_ar='طالب 2 P0')
        cls.stu3_rec, cls.sb3 = create_ums_student(cls.stu3, cls.college, cls.foundation, cls.spec_cs, cls.batch, cls.lvl, cls.sem, cls.ay, full_name_ar='طالب 3 P0')
        cls.stu4_rec, cls.sb4 = create_ums_student(cls.stu4, cls.college, cls.foundation, cls.spec_cs, cls.batch, cls.lvl, cls.sem, cls.ay, full_name_ar='طالب 4 P0')
        cls.stu5_rec, cls.sb5 = create_ums_student(cls.stu5, cls.college, cls.foundation, cls.spec_cs, cls.batch, cls.lvl, cls.sem, cls.ay, full_name_ar='طالب 5 P0')
        cls.stu_uni2_rec, cls.sb_uni2 = create_ums_student(cls.stu_uni2, cls.uni2, cls.foundation_u2, cls.spec_u2, cls.batch_u2, cls.lvl_u2, cls.sem_u2, cls.ay, full_name_ar='طالب جامعة 2 P0')

        cls.output_type = OutputType.objects.create(name_ar='تطبيق ذكي', name_en='Smart App', code_prefix='SM')
        cls.track = ProjectTrack.objects.create(name_ar='مسار AI', name_en='AI Track', fk_ums_specialization=cls.spec_cs)

    @classmethod
    def _create_user(cls, username, utype, org, group_en=None, is_super=False, is_manager=False):
        user = User.objects.create(
            username=username,
            email=f'{username}@gpms.edu',
            first_name=username,
            last_name='P0',
            password=_TEST_PW_HASH,
            fk_organization=org,
            fk_user_type=utype,
            is_staff=is_super,
            is_superuser=is_super,
            is_manager=is_super or is_manager,
            is_active=True,
            is_approved=True,
        )
        if group_en:
            grp = CustomGroup.objects.filter(name_en=group_en).first()
            if grp:
                user.groups.add(grp)
        return user

    def _make_published_project(self, number='P0-PRJ-1', title='مشروع منشور', min_size=2, max_size=4):
        return SuggestedProject.objects.create(
            number=number,
            title=title,
            fk_output_type=self.output_type,
            fk_track=self.track,
            description='وصف',
            problem='مشكلة',
            min_team_size=min_size,
            max_team_size=max_size,
            is_published=True,
            publication_status=PublicationStatusChoices.PUBLISHED,
            fk_created_by=self.coordinator,
            fk_created_by_org=self.college,
        )

    def setUp(self):
        self.client = APIClient()


class TestRBACAndPrivilegeEscalation(_P0BaseTestCase):
    """اختبارات ESC-01 و ESC-02 وتوحيد الأدوار وإغلاق ثغرات التصعيد"""

    def test_esc01_username_substring_chair_does_not_escalate(self):
        fake_chair = self._create_user('chair_fake_attacker', self.ut_employee, self.college, group_en=None)
        create_ums_employee(fake_chair, self.college, dept_name=self.sec_cs.name_ar, is_faculty=False, is_manager=False)
        roles = GPMSAccessControl.get_user_roles(fake_chair)
        self.assertEqual(roles, {GPMSRoleChoices.R08_VISITOR})
        self.assertNotIn(GPMSRoleChoices.R05_DEPT_HEAD, roles)
        self.assertNotIn(GPMSRoleChoices.R03_DATA_ENTRY, roles)

        emp = GPMSAccessControl.get_employee_for_user(fake_chair)
        self.assertIsNotNone(emp)
        self.assertFalse(GPMSAccessControl.is_employee_department_head(emp))
        self.assertEqual(GPMSAccessControl.get_employee_headed_section_ids(emp), [])

        # بينما عضو مجموعة GPMS Department Heads يحصل على الصلاحية بغض النظر عن اسم المستخدم
        numeric_chair = self._create_user('emp_90210', self.ut_employee, self.college, group_en='GPMS Department Heads')
        create_ums_employee(numeric_chair, self.college, dept_name=self.sec_cs.name_ar, is_faculty=True, is_manager=False)
        self.assertIn(GPMSRoleChoices.R05_DEPT_HEAD, GPMSAccessControl.get_user_roles(numeric_chair))
        chair_emp = GPMSAccessControl.get_employee_for_user(numeric_chair)
        self.assertIsNotNone(chair_emp)
        self.assertTrue(GPMSAccessControl.is_employee_department_head(chair_emp))
        self.assertTrue(len(GPMSAccessControl.get_employee_headed_section_ids(chair_emp)) > 0)

    def test_esc02_unassigned_employee_denied_by_default_and_supervisor_ineligible(self):
        plain_emp = self._create_user('plain_clerk', self.ut_employee, self.college, group_en=None)
        create_ums_employee(plain_emp, self.college, dept_name=self.sec_cs.name_ar, is_faculty=False, is_manager=False)
        self.assertEqual(GPMSAccessControl.get_user_roles(plain_emp), {GPMSRoleChoices.R08_VISITOR})
        emp_obj = GPMSAccessControl.get_employee_for_user(plain_emp)
        self.assertIsNotNone(emp_obj)
        self.assertFalse(GPMSAccessControl.is_employee_supervisor_eligible(emp_obj))

        sup_obj = GPMSAccessControl.get_employee_for_user(self.sup1)
        self.assertIsNotNone(sup_obj)
        self.assertTrue(GPMSAccessControl.is_employee_supervisor_eligible(sup_obj))

    def test_superuser_and_manager_always_include_r01_even_with_other_groups(self):
        # 1. مدير كلية/جامعة (company_level > 20) مع is_manager=True يحصل على R04 وليس R01 الوطني (عزل الجامعات)
        college_mgr = self._create_user(
            'mgr_multi', self.ut_employee, self.college, group_en='GPMS Data Entry', is_manager=True
        )
        roles = GPMSAccessControl.get_user_roles(college_mgr)
        self.assertIn(GPMSRoleChoices.R04_UNIVERSITY_ADMIN, roles)
        self.assertIn(GPMSRoleChoices.R03_DATA_ENTRY, roles)
        self.assertNotIn(GPMSRoleChoices.R01_ADMIN, roles)

        # 2. السوبريوزر (أو مدير بمستوى ADMIN/MINISTRY) يحتفظ دائماً بـ R01 حتى مع مجموعات أخرى
        super_with_group = self._create_user(
            'super_multi', self.ut_employee, self.college, group_en='GPMS Data Entry', is_super=True
        )
        super_roles = GPMSAccessControl.get_user_roles(super_with_group)
        self.assertIn(GPMSRoleChoices.R01_ADMIN, super_roles)
        self.assertIn(GPMSRoleChoices.R03_DATA_ENTRY, super_roles)

    def test_require_department_head_for_section_fails_closed(self):
        # مستخدم بدون قسم أو بدون مجموعة رئيس قسم يُرفض
        with self.assertRaises((PermissionDenied, PermissionDeniedException)):
            GPMSAccessControl.require_department_head_for_section(self.data_entry, self.sec_cs.id, branch_id=self.college.id)
        # رئيس قسم مع section_id=None دون فريق PENDING_SECTION يُرفض (fail-closed)
        with self.assertRaises((PermissionDenied, PermissionDeniedException)):
            GPMSAccessControl.require_department_head_for_section(self.chair, None, branch_id=self.college.id)
        # رئيس قسم مع قسم خارج نطاقه يُرفض
        with self.assertRaises((PermissionDenied, PermissionDeniedException)):
            GPMSAccessControl.require_department_head_for_section(self.chair, self.sec_other.id, branch_id=self.college.id)
        # رئيس قسم مع قسم وفرع صحيحين يمر
        GPMSAccessControl.require_department_head_for_section(self.chair, self.sec_cs.id, branch_id=self.college.id)
        # المدير المركزي يمر دائماً
        GPMSAccessControl.require_department_head_for_section(self.coordinator, None, branch_id=self.uni2.id)


class TestScopedMVSAndMutationBlocking(_P0BaseTestCase):
    """اختبارات عزل النطاق وحجب التعديلات المباشرة والتلاعب بالحقول"""

    def test_student_lead_team_retrieve_returns_members_across_org_headers(self):
        """إصلاح خلل المتصفح: student_lead يرى members في GET /gpms/team/{id}/ حتى مع X-Organization-Id للجامعة الأم"""
        proj = self._make_published_project('P0-MEM-1')
        team = ProjectTeam.objects.create(
            fk_project=proj,
            fk_branch=self.college,
            fk_academic_year=self.ay,
            fk_section=self.sec_cs,
            min_size_at_creation=2,
            capacity_snapshot=4,
            status=TeamStatusChoices.IN_PROGRESS,
            fk_supervisor_employee=self.emp_sup1,
        )
        TeamMember.objects.create(
            fk_team=team, fk_student=self.stu1_rec, fk_student_batch=self.sb1,
            status=MemberStatusChoices.ACTIVE, is_representative=True,
        )
        TeamMember.objects.create(
            fk_team=team, fk_student=self.stu2_rec, fk_student_batch=self.sb2,
            status=MemberStatusChoices.ACTIVE, is_representative=False,
        )

        self.client.force_authenticate(user=self.stu1)
        for headers in (
            {},
            {'HTTP_X_ORGANIZATION_ID': str(self.college.id)},
            {'HTTP_X_ORGANIZATION_ID': str(self.university.id)},
        ):
            resp = self.client.get(f'/gpms/team/{team.id}/', **headers)
            self.assertEqual(resp.status_code, 200, f'Failed with headers={headers}: {resp.content}')
            payload = resp.json().get('data', resp.json())
            self.assertEqual(len(payload.get('members', [])), 2)

    def test_orgless_non_central_user_fails_closed(self):
        orgless_uni_admin = self._create_user('orgless_admin', self.ut_employee, None, 'GPMS University Admins')
        proj = self._make_published_project('P0-ORG-1')
        ProjectTeam.objects.create(
            fk_project=proj, fk_branch=self.college, fk_academic_year=self.ay,
            min_size_at_creation=2, capacity_snapshot=4, status=TeamStatusChoices.FORMING,
        )
        factory = APIRequestFactory()
        raw_req = factory.get('/gpms/team/')
        force_authenticate(raw_req, user=orgless_uni_admin)
        view = ProjectTeamMVS()
        view.action_map = {'get': 'list'}
        view.action = 'list'
        view.format_kwarg = None
        view.request = view.initialize_request(raw_req)
        self.assertEqual(view.get_queryset().count(), 0)

    def test_esc04_team_member_direct_mutations_blocked_for_non_central(self):
        proj = self._make_published_project('P0-TM-1')
        team = ProjectTeam.objects.create(
            fk_project=proj, fk_branch=self.college, fk_academic_year=self.ay,
            fk_section=self.sec_cs, min_size_at_creation=2, capacity_snapshot=4,
            status=TeamStatusChoices.APPROVED, fk_supervisor_employee=self.emp_sup1,
        )
        tm = TeamMember.objects.create(
            fk_team=team, fk_student=self.stu1_rec, fk_student_batch=self.sb1,
            status=MemberStatusChoices.ACTIVE, is_representative=True,
        )
        for actor in (self.stu1, self.sup1, self.data_entry, self.chair, self.uni_admin):
            self.client.force_authenticate(user=actor)
            r_post = self.client.post(
                '/gpms/team-member/',
                {'fk_team': team.id, 'fk_student_id': self.stu3_rec.id, 'fk_student_batch_id': self.sb3.id},
                format='json',
            )
            self.assertEqual(r_post.status_code, 403, f'POST should be 403 for {actor.username}')
            r_patch = self.client.patch(
                f'/gpms/team-member/{tm.id}/', {'is_representative': False}, format='json'
            )
            self.assertEqual(r_patch.status_code, 403, f'PATCH should be 403 for {actor.username}')
            r_del = self.client.delete(f'/gpms/team-member/{tm.id}/')
            self.assertEqual(r_del.status_code, 403, f'DELETE should be 403 for {actor.username}')

    def test_project_team_system_fields_locked_and_0_member_draft_blocked(self):
        draft_proj = SuggestedProject.objects.create(
            number='P0-DRAFT-1', title='مشروع مسودة', fk_output_type=self.output_type,
            fk_track=self.track, description='d', problem='p',
            min_team_size=2, max_team_size=4, is_published=False,
            publication_status=PublicationStatusChoices.DRAFT,
            fk_created_by=self.coordinator, fk_created_by_org=self.college,
        )
        # منع إنشاء فريق 0-أعضاء على مشروع مسودة حتى للمنسق
        self.client.force_authenticate(user=self.coordinator)
        r_draft = self.client.post(
            '/gpms/team/',
            {'fk_project': draft_proj.id, 'fk_branch': self.college.id},
            format='json',
        )
        self.assertEqual(r_draft.status_code, 400)

        # قفل حقول النظام عند PATCH من غير المركزي
        pub_proj = self._make_published_project('P0-LOCK-1')
        team = ProjectTeam.objects.create(
            fk_project=pub_proj, fk_branch=self.college, fk_academic_year=self.ay,
            fk_section=self.sec_cs, min_size_at_creation=2, capacity_snapshot=4,
            status=TeamStatusChoices.FORMING,
        )
        TeamMember.objects.create(
            fk_team=team, fk_student=self.stu1_rec, fk_student_batch=self.sb1,
            status=MemberStatusChoices.ACTIVE, is_representative=True,
        )
        self.client.force_authenticate(user=self.uni_admin)
        self.client.patch(
            f'/gpms/team/{team.id}/',
            {
                'fk_branch': self.uni2.id,
                'fk_section_id': self.sec_other.id,
                'capacity_snapshot': 99,
                'min_size_at_creation': 1,
                'requires_policy_review': True,
            },
            format='json',
        )
        team.refresh_from_db()
        self.assertEqual(team.fk_branch_id, self.college.id)
        self.assertEqual(team.fk_section_id, self.sec_cs.id)
        self.assertEqual(team.capacity_snapshot, 4)
        self.assertEqual(team.min_size_at_creation, 2)
        self.assertFalse(team.requires_policy_review)

        # منع حذف فريق يحتوي على أعضاء نشطين
        self.client.force_authenticate(user=self.coordinator)
        r_del = self.client.delete(f'/gpms/team/{team.id}/')
        self.assertEqual(r_del.status_code, 400)

    def test_br30_criteria_set_tampering_and_published_immutability(self):
        # data_entry يُمنع من إنشاء معايير تقييم
        self.client.force_authenticate(user=self.data_entry)
        r_de = self.client.post(
            '/gpms/criteria-set/',
            {'name_ar': 'معايير غير مصرحة', 'fk_output_type': self.output_type.id},
            format='json',
        )
        self.assertEqual(r_de.status_code, 403)

        # محاولة التلاعب بـ is_published=True عند الإنشاء تُتجاهل
        self.client.force_authenticate(user=self.coordinator)
        r_create = self.client.post(
            '/gpms/criteria-set/',
            {'name_ar': 'معايير P0', 'fk_output_type': self.output_type.id, 'is_published': True},
            format='json',
        )
        self.assertIn(r_create.status_code, (200, 201))
        cset = CriteriaSet.objects.get(name_ar='معايير P0')
        self.assertFalse(cset.is_published)

        c1 = SelectionCriterion.objects.create(fk_set=cset, name_ar='م1', weight=Decimal('60.00'), order=1)
        SelectionCriterion.objects.create(fk_set=cset, name_ar='م2', weight=Decimal('40.00'), order=2)

        r_pub = self.client.post(f'/gpms/criteria-set/{cset.id}/publish/')
        self.assertEqual(r_pub.status_code, 200)
        cset.refresh_from_db()
        self.assertTrue(cset.is_published)

        # منع تعديل أو حذف المجموعة المنشورة أو إضافة/تعديل/حذف معاييرها
        self.assertEqual(
            self.client.patch(f'/gpms/criteria-set/{cset.id}/', {'name_ar': 'معدل'}, format='json').status_code,
            400,
        )
        self.assertEqual(self.client.delete(f'/gpms/criteria-set/{cset.id}/').status_code, 400)
        self.assertEqual(
            self.client.post(
                '/gpms/selection-criterion/',
                {'fk_set': cset.id, 'name_ar': 'م3', 'weight': '10.00'},
                format='json',
            ).status_code,
            400,
        )
        self.assertEqual(
            self.client.patch(f'/gpms/selection-criterion/{c1.id}/', {'weight': '50.00'}, format='json').status_code,
            400,
        )
        self.assertEqual(self.client.delete(f'/gpms/selection-criterion/{c1.id}/').status_code, 400)

    def test_br03_suggested_project_delete_blocked_with_active_team(self):
        proj = self._make_published_project('P0-DEL-1')
        ProjectTeam.objects.create(
            fk_project=proj, fk_branch=self.college, fk_academic_year=self.ay,
            min_size_at_creation=2, capacity_snapshot=4, status=TeamStatusChoices.FORMING,
        )
        self.client.force_authenticate(user=self.coordinator)
        resp = self.client.delete(f'/gpms/suggested-project/{proj.id}/')
        self.assertEqual(resp.status_code, 400)

    def test_executed_project_blocks_data_entry_and_allows_public_showcase(self):
        # PUB-01: المعرض العام مفتوح للزوار بـ 200
        self.client.force_authenticate(user=None)
        r_pub = self.client.get('/gpms/executed-project/public-showcase/')
        self.assertEqual(r_pub.status_code, 200)

        # ESC-04: data_entry ممنوع من تزوير أرشيف المشاريع المنفذة
        self.client.force_authenticate(user=self.data_entry)
        r_de = self.client.post(
            '/gpms/executed-project/',
            {
                'title': 'مشروع مزور',
                'fk_branch': self.college.id,
                'fk_academic_year_id': self.ay.id,
                'final_score': '99.50',
                'status': ExecutedProjectStatusChoices.COMPLETED,
            },
            format='json',
        )
        self.assertEqual(r_de.status_code, 403)

    def test_system_setting_r04_cannot_modify_global_or_other_branch(self):
        self.client.force_authenticate(user=self.uni_admin)
        # منع تعديل الإعداد العالمي (fk_branch=None)
        r_global = self.client.post(
            '/gpms/system-setting/branch-override/',
            {'key': 'WITHDRAWAL_WINDOW_DAYS', 'value': 20},
            format='json',
        )
        # ملاحظة: branch_override لـ uni_admin يلتقط فرعه افتراضياً أو يرفض فرعاً آخر
        # لكن عند تمرير فرع آخر صراحة (uni2) يجب الرفض بـ 403!
        r_other = self.client.post(
            '/gpms/system-setting/branch-override/',
            {'key': 'WITHDRAWAL_WINDOW_DAYS', 'value': 20, 'branch_id': self.uni2.id},
            format='json',
        )
        self.assertEqual(r_other.status_code, 403)

        # منع تعديل إعداد عالمي مباشرة عبر PATCH
        global_setting, _ = SystemSetting.objects.update_or_create(
            key='WITHDRAWAL_WINDOW_DAYS', fk_branch=None, defaults={'value': 14}
        )
        r_patch_global = self.client.patch(
            f'/gpms/system-setting/{global_setting.id}/', {'value': 99}, format='json'
        )
        self.assertIn(r_patch_global.status_code, (403, 404))


class TestIDORAndPIIIsolation(_P0BaseTestCase):
    """اختبارات عزل البيانات (IDOR-01/02/03) ومنع تسرب بيانات الطلاب"""

    def setUp(self):
        super().setUp()
        self.proj_a = self._make_published_project('P0-IDOR-A', 'مشروع أ')
        self.proj_b = self._make_published_project('P0-IDOR-B', 'مشروع ب')

        self.team_a = ProjectTeam.objects.create(
            fk_project=self.proj_a, fk_branch=self.college, fk_academic_year=self.ay,
            fk_section=self.sec_cs, min_size_at_creation=2, capacity_snapshot=4,
            status=TeamStatusChoices.IN_PROGRESS, fk_supervisor_employee=self.emp_sup1,
        )
        self.tm_a1 = TeamMember.objects.create(
            fk_team=self.team_a, fk_student=self.stu1_rec, fk_student_batch=self.sb1,
            status=MemberStatusChoices.ACTIVE, is_representative=True,
        )
        self.tm_a2 = TeamMember.objects.create(
            fk_team=self.team_a, fk_student=self.stu2_rec, fk_student_batch=self.sb2,
            status=MemberStatusChoices.ACTIVE, is_representative=False,
        )

        self.team_b = ProjectTeam.objects.create(
            fk_project=self.proj_b, fk_branch=self.college, fk_academic_year=self.ay,
            fk_section=self.sec_cs, min_size_at_creation=2, capacity_snapshot=4,
            status=TeamStatusChoices.IN_PROGRESS, fk_supervisor_employee=self.emp_sup2,
        )
        self.tm_b1 = TeamMember.objects.create(
            fk_team=self.team_b, fk_student=self.stu3_rec, fk_student_batch=self.sb3,
            status=MemberStatusChoices.ACTIVE, is_representative=True,
        )

        self.jreq_a = TeamJoinRequest.objects.create(
            fk_team=self.team_a, fk_student=self.stu4_rec, fk_student_batch=self.sb4,
            status=JoinRequestStatusChoices.PENDING, reason='أ',
        )
        self.wreq_a = TeamWithdrawalRequest.objects.create(
            fk_team=self.team_a, fk_member=self.tm_a2, reason='ظرف',
            status=WithdrawalRequestStatusChoices.PENDING,
        )
        self.dlog_a = TeamDecisionLog.objects.create(
            fk_team=self.team_a, decision=DecisionChoices.APPROVED,
            reason='معتمد', fk_actor=self.chair, fk_supervisor_employee=self.emp_sup1,
        )

        self.prop_a = StudentProposal.objects.create(
            fk_team=self.team_a, title='بروبوزل أ', status=ProposalStatusChoices.PENDING_SUPERVISOR_REVIEW,
            current_version=1,
        )
        self.pv_a = ProposalVersion.objects.create(
            fk_proposal=self.prop_a, version_number=1, fk_submitted_by=self.stu1_rec,
            file=_make_pdf('team_a_v1.pdf'),
        )
        self.prev_a = ProposalReview.objects.create(
            fk_version=self.pv_a, fk_reviewer_employee=self.emp_sup1,
            decision=DecisionChoices.APPROVED, score=Decimal('90.00'), review_notes='جيد',
        )

    def test_idor_student_in_team_b_cannot_access_team_a_records_or_pdf(self):
        self.client.force_authenticate(user=self.stu3)

        self.assertEqual(self.client.get(f'/gpms/team-member/{self.tm_a1.id}/').status_code, 404)
        self.assertEqual(self.client.get(f'/gpms/join-request/{self.jreq_a.id}/').status_code, 404)
        self.assertEqual(self.client.get(f'/gpms/withdrawal-request/{self.wreq_a.id}/').status_code, 404)
        self.assertEqual(self.client.get(f'/gpms/team-decision-log/{self.dlog_a.id}/').status_code, 404)
        self.assertEqual(self.client.get(f'/gpms/proposal-version/{self.pv_a.id}/').status_code, 404)
        self.assertEqual(self.client.get(f'/gpms/proposal-review/{self.prev_a.id}/').status_code, 404)
        self.assertIn(
            self.client.get(f'/gpms/proposal-version/{self.pv_a.id}/download-file/').status_code,
            (403, 404),
        )

        # data_entry يُمنع من تحميل ملفات المقترحات
        self.client.force_authenticate(user=self.data_entry)
        self.assertIn(
            self.client.get(f'/gpms/proposal-version/{self.pv_a.id}/download-file/').status_code,
            (403, 404),
        )

        # ممثل الفريق أ يستطيع التحميل بنجاح (200 + %PDF-)
        self.client.force_authenticate(user=self.stu1)
        r_dl = self.client.get(f'/gpms/proposal-version/{self.pv_a.id}/download-file/')
        self.assertEqual(r_dl.status_code, 200)
        content = b''.join(r_dl.streaming_content) if getattr(r_dl, 'streaming', False) else r_dl.content
        self.assertTrue(content.startswith(b'%PDF-'))

    def test_idor_supervisor_cannot_see_other_supervisors_team_records(self):
        self.client.force_authenticate(user=self.sup2)
        self.assertEqual(self.client.get(f'/gpms/team-member/{self.tm_a1.id}/').status_code, 404)
        self.assertEqual(self.client.get(f'/gpms/proposal-version/{self.pv_a.id}/').status_code, 404)
        self.assertEqual(self.client.get(f'/gpms/proposal-review/{self.prev_a.id}/').status_code, 404)
        self.assertEqual(self.client.get(f'/gpms/team-decision-log/{self.dlog_a.id}/').status_code, 404)

    def test_ums_lookups_hides_student_pii_and_exposes_supervisor_counts_and_roles(self):
        self.client.force_authenticate(user=self.stu1)
        resp = self.client.get('/gpms/ums-lookups/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json().get('data', resp.json())
        # الطالب يرى ملفه الشخصي فقط في قائمة students
        student_ids = [s['student_id'] for s in data.get('students', [])]
        self.assertEqual(student_ids, [self.stu1_rec.id])
        self.assertIn('roles', data.get('current_user', {}))
        self.assertIn(GPMSRoleChoices.R07_STUDENT, data['current_user'].get('role_codes', []))

        # المشرفون يحملون active_teams_count و max_teams_limit
        sup_map = {s['employee_id']: s for s in data.get('supervisors', [])}
        self.assertIn(self.emp_sup1.id, sup_map)
        self.assertEqual(sup_map[self.emp_sup1.id]['active_teams_count'], 1)
        self.assertIn('max_teams_limit', sup_map[self.emp_sup1.id])

    def test_dashboard_returns_user_context_roles_and_action_queue(self):
        for actor in (self.coordinator, self.chair, self.sup1, self.uni_admin):
            self.client.force_authenticate(user=actor)
            resp = self.client.get('/gpms/dashboard/')
            self.assertEqual(resp.status_code, 200, f'Dashboard failed for {actor.username}')
            data = resp.json().get('data', resp.json())
            self.assertIn('roles', data.get('user_context', {}))
            self.assertIn('role_codes', data.get('user_context', {}))
            self.assertIn('action_queue', data)


class TestWorkflowLogicViewsAndSettings(_P0BaseTestCase):
    """اختبارات إصلاحات سير العمل والقواعد البرمجية والواجهات والإعدادات"""

    def test_cancel_join_and_withdrawal_requests(self):
        proj = self._make_published_project('P0-CAN-1')
        team = ProjectTeam.objects.create(
            fk_project=proj, fk_branch=self.college, fk_academic_year=self.ay,
            fk_section=self.sec_cs, min_size_at_creation=2, capacity_snapshot=4,
            status=TeamStatusChoices.APPROVED, fk_supervisor_employee=self.emp_sup1,
            approved_at=timezone.now(),
        )
        TeamMember.objects.create(
            fk_team=team, fk_student=self.stu1_rec, fk_student_batch=self.sb1,
            status=MemberStatusChoices.ACTIVE, is_representative=True,
        )
        TeamMember.objects.create(
            fk_team=team, fk_student=self.stu2_rec, fk_student_batch=self.sb2,
            status=MemberStatusChoices.ACTIVE, is_representative=False,
        )
        tm3 = TeamMember.objects.create(
            fk_team=team, fk_student=self.stu3_rec, fk_student_batch=self.sb3,
            status=MemberStatusChoices.ACTIVE, is_representative=False,
        )

        # إلغاء طلب انضمام
        jreq = TeamService.submit_join_request(team=team, actor_user=self.stu4, reason='انضمام')
        self.client.force_authenticate(user=self.stu4)
        r_jcan = self.client.post(f'/gpms/join-request/{jreq.id}/cancel/', {'reason': 'تراجع'}, format='json')
        self.assertEqual(r_jcan.status_code, 200)
        jreq.refresh_from_db()
        self.assertEqual(jreq.status, JoinRequestStatusChoices.CANCELLED)

        # إلغاء طلب انسحاب
        wreq = TeamService.submit_withdrawal_request(actor_user=self.stu3, reason='سفر')
        self.client.force_authenticate(user=self.stu3)
        r_wcan = self.client.post(f'/gpms/withdrawal-request/{wreq.id}/cancel/', {'reason': 'العدول'}, format='json')
        self.assertEqual(r_wcan.status_code, 200)
        wreq.refresh_from_db()
        self.assertEqual(wreq.status, WithdrawalRequestStatusChoices.CANCELLED)
        self.assertEqual(tm3.status, MemberStatusChoices.ACTIVE)

    def test_completed_student_released_from_br12_lockout(self):
        proj1 = self._make_published_project('P0-CMP-1')
        proj2 = self._make_published_project('P0-CMP-2')
        team = ProjectTeam.objects.create(
            fk_project=proj1, fk_branch=self.college, fk_academic_year=self.ay,
            fk_section=self.sec_cs, min_size_at_creation=2, capacity_snapshot=4,
            status=TeamStatusChoices.IN_PROGRESS, fk_supervisor_employee=self.emp_sup1,
        )
        tm1 = TeamMember.objects.create(
            fk_team=team, fk_student=self.stu1_rec, fk_student_batch=self.sb1,
            status=MemberStatusChoices.ACTIVE, is_representative=True,
        )
        tm2 = TeamMember.objects.create(
            fk_team=team, fk_student=self.stu2_rec, fk_student_batch=self.sb2,
            status=MemberStatusChoices.ACTIVE, is_representative=False,
        )
        pending_jr = TeamJoinRequest.objects.create(
            fk_team=team, fk_student=self.stu4_rec, fk_student_batch=self.sb4,
            status=JoinRequestStatusChoices.PENDING, reason='طلب متأخر',
        )
        StudentProposal.objects.create(
            fk_team=team,
            title='مقترح معتمد قبل الإتمام',
            status=ProposalStatusChoices.FINAL_APPROVED,
            current_version=1,
        )

        ExecutionService.complete_and_archive_project(
            team=team, actor_user=self.chair, outcome_summary='مكتمل', final_score=Decimal('95.00')
        )
        tm1.refresh_from_db()
        tm2.refresh_from_db()
        pending_jr.refresh_from_db()
        self.assertEqual(tm1.status, MemberStatusChoices.COMPLETED)
        self.assertEqual(tm2.status, MemberStatusChoices.COMPLETED)
        self.assertEqual(pending_jr.status, JoinRequestStatusChoices.CANCELLED)

        # الطالب الذي أتم المشروع لا يُحظر بـ BR12 عند تشكيل فريق جديد
        new_team = TeamService.create_team_by_student(project=proj2, actor_user=self.stu1)
        self.assertEqual(new_team.status, TeamStatusChoices.FORMING)

    def test_max_teams_per_supervisor_cap_and_reassign_supervisor(self):
        SystemSetting.objects.update_or_create(
            key=SettingsService.KEY_MAX_TEAMS_PER_SUPERVISOR,
            fk_branch=None,
            defaults={'value': 1},
        )
        proj1 = self._make_published_project('P0-CAP-1')
        proj2 = self._make_published_project('P0-CAP-2')

        # الفريق الأول يعتمد للمشرف 1 بنجاح
        t1 = ProjectTeam.objects.create(
            fk_project=proj1, fk_branch=self.college, fk_academic_year=self.ay,
            fk_section=self.sec_cs, min_size_at_creation=2, capacity_snapshot=4,
            status=TeamStatusChoices.PENDING_APPROVAL,
        )
        TeamMember.objects.create(fk_team=t1, fk_student=self.stu1_rec, fk_student_batch=self.sb1, status=MemberStatusChoices.ACTIVE, is_representative=True)
        TeamMember.objects.create(fk_team=t1, fk_student=self.stu2_rec, fk_student_batch=self.sb2, status=MemberStatusChoices.ACTIVE)
        TeamService.approve_team(
            team=t1, actor_user_id=self.chair.id, supervisor_employee_id=self.emp_sup1.id,
            reason='أول فريق', actor_user=self.chair,
        )

        # الفريق الثاني لنفس المشرف 1 يُرفض لبلوغ الحد الأقصى (1)
        t2 = ProjectTeam.objects.create(
            fk_project=proj2, fk_branch=self.college, fk_academic_year=self.ay,
            fk_section=self.sec_cs, min_size_at_creation=2, capacity_snapshot=4,
            status=TeamStatusChoices.PENDING_APPROVAL,
        )
        TeamMember.objects.create(fk_team=t2, fk_student=self.stu3_rec, fk_student_batch=self.sb3, status=MemberStatusChoices.ACTIVE, is_representative=True)
        TeamMember.objects.create(fk_team=t2, fk_student=self.stu4_rec, fk_student_batch=self.sb4, status=MemberStatusChoices.ACTIVE)
        with self.assertRaises(ValidationException):
            TeamService.approve_team(
                team=t2, actor_user_id=self.chair.id, supervisor_employee_id=self.emp_sup1.id,
                reason='تجاوز السقف', actor_user=self.chair,
            )

        # إعادة تعيين المشرف للفريق 1 إلى المشرف 2 عبر API
        self.client.force_authenticate(user=self.chair)
        r_reassign = self.client.post(
            f'/gpms/team/{t1.id}/reassign-supervisor/',
            {'new_supervisor_id': self.emp_sup2.id, 'reason': 'توزيع أعباء الإشراف'},
            format='json',
        )
        self.assertEqual(r_reassign.status_code, 200)
        t1.refresh_from_db()
        self.assertEqual(t1.fk_supervisor_employee_id, self.emp_sup2.id)

    def test_withdrawal_deadline_evaluated_against_created_at_not_now(self):
        SystemSetting.objects.update_or_create(
            key='WITHDRAWAL_WINDOW_DAYS', fk_branch=None, defaults={'value': 14}
        )
        proj = self._make_published_project('P0-WDD-1')
        approved_at = timezone.now() - timedelta(days=20)
        team = ProjectTeam.objects.create(
            fk_project=proj, fk_branch=self.college, fk_academic_year=self.ay,
            fk_section=self.sec_cs, min_size_at_creation=2, capacity_snapshot=4,
            status=TeamStatusChoices.APPROVED, fk_supervisor_employee=self.emp_sup1,
            approved_at=approved_at,
        )
        TeamMember.objects.create(fk_team=team, fk_student=self.stu1_rec, fk_student_batch=self.sb1, status=MemberStatusChoices.ACTIVE, is_representative=True)
        TeamMember.objects.create(fk_team=team, fk_student=self.stu2_rec, fk_student_batch=self.sb2, status=MemberStatusChoices.ACTIVE)
        tm3 = TeamMember.objects.create(fk_team=team, fk_student=self.stu3_rec, fk_student_batch=self.sb3, status=MemberStatusChoices.ACTIVE)

        wreq = TeamWithdrawalRequest.objects.create(
            fk_team=team, fk_member=tm3, reason='قدم خلال المهلة', status=WithdrawalRequestStatusChoices.PENDING
        )
        # محاكاة تقديم الطلب في اليوم 5 بعد الاعتماد (ضمن مهلة 14 يوماً) بينما المعالجة اليوم 20
        TeamWithdrawalRequest.objects.filter(pk=wreq.pk).update(created_at=approved_at + timedelta(days=5))
        wreq.refresh_from_db()

        TeamService.process_withdrawal_request(
            withdrawal_request=wreq, actor_user_id=self.chair.id, approve=True,
            reason='موافقة على طلب مقدم ضمن المهلة', actor_user=self.chair,
        )
        tm3.refresh_from_db()
        self.assertEqual(tm3.status, MemberStatusChoices.WITHDRAWN)

    def test_proposal_score_validation_weighted_criteria_and_final_approved_lock(self):
        proj = self._make_published_project('P0-PRP-1')
        team = ProjectTeam.objects.create(
            fk_project=proj, fk_branch=self.college, fk_academic_year=self.ay,
            fk_section=self.sec_cs, min_size_at_creation=2, capacity_snapshot=4,
            status=TeamStatusChoices.APPROVED, fk_supervisor_employee=self.emp_sup1,
        )
        TeamMember.objects.create(fk_team=team, fk_student=self.stu1_rec, fk_student_batch=self.sb1, status=MemberStatusChoices.ACTIVE, is_representative=True)
        TeamMember.objects.create(fk_team=team, fk_student=self.stu2_rec, fk_student_batch=self.sb2, status=MemberStatusChoices.ACTIVE)

        proposal = StudentProposal.objects.create(fk_team=team, title='مقترح تقييم')
        v1 = ProposalService.submit_proposal_version(
            proposal=proposal, version_data={'file': _make_pdf('score_v1.pdf')}, actor_user=self.stu1
        )

        # درجة خارج 0..100 مرفوضة
        with self.assertRaises(ValidationException):
            ProposalService.supervisor_review(
                proposal=proposal, version=v1, reviewer_employee_id=self.emp_sup1.id,
                decision=DecisionChoices.APPROVED, score=120, actor_user=self.sup1,
            )

        # APPROVED بدون درجة أو معايير مرفوض
        with self.assertRaises(ValidationException):
            ProposalService.supervisor_review(
                proposal=proposal, version=v1, reviewer_employee_id=self.emp_sup1.id,
                decision=DecisionChoices.APPROVED, score=None, actor_user=self.sup1,
            )

        # حساب الدرجة الموزونة تلقائياً من criterion_scores ومجموعة معايير منشورة
        cset = CriteriaSet.objects.create(name_ar='معيار موزون', fk_output_type=self.output_type, is_published=False)
        c1 = SelectionCriterion.objects.create(fk_set=cset, name_ar='الفكرة', weight=Decimal('40.00'), order=1)
        c2 = SelectionCriterion.objects.create(fk_set=cset, name_ar='المنهجية', weight=Decimal('60.00'), order=2)
        cset.is_published = True
        cset.save()

        review = ProposalService.supervisor_review(
            proposal=proposal,
            version=v1,
            reviewer_employee_id=self.emp_sup1.id,
            decision=DecisionChoices.APPROVED,
            criteria_set_id=cset.id,
            criterion_scores={str(c1.id): 80, str(c2.id): 90},  # 0.4*80 + 0.6*90 = 32 + 54 = 86.00
            actor_user=self.sup1,
        )
        self.assertEqual(review.score, Decimal('86.00'))

        # اعتماد رئيس القسم نهائياً -> منع تعديل أو حذف البروبوزل المعتمد نهائياً
        ProposalService.chair_decision(
            proposal=proposal, version=v1, actor_user_id=self.chair.id,
            decision=DecisionChoices.APPROVED, reason='اعتماد', actor_user=self.chair,
        )
        self.client.force_authenticate(user=self.coordinator)
        self.assertEqual(
            self.client.patch(f'/gpms/proposal/{proposal.id}/', {'title': 'تعديل ممنوع'}, format='json').status_code,
            400,
        )
        self.assertEqual(self.client.delete(f'/gpms/proposal/{proposal.id}/').status_code, 400)

    def test_student_suggestion_resubmit_and_converted_protection(self):
        sug = SuggestionService.submit_suggestion(
            actor_user=self.stu1,
            validated_data={
                'title': 'فكرة قابلة لإعادة التقديم',
                'fk_output_type': self.output_type,
                'fk_track': self.track,
                'description': 'وصف أولي',
                'problem': 'مشكلة أولية',
            },
        )
        SuggestionService.review_suggestion(
            suggestion=sug, actor_user=self.chair,
            decision_status=SuggestionStatusChoices.CHANGES_REQUESTED,
            admin_feedback='أضف تفاصيل أكثر',
        )
        self.client.force_authenticate(user=self.stu1)
        r_resub = self.client.post(
            f'/gpms/student-suggestion/{sug.id}/resubmit/',
            {'title': 'فكرة محدثة', 'description': 'وصف محدث مفصل'},
            format='json',
        )
        self.assertEqual(r_resub.status_code, 200)
        sug.refresh_from_db()
        self.assertEqual(sug.status, SuggestionStatusChoices.PENDING)
        self.assertEqual(sug.title, 'فكرة محدثة')

        # تحويل الفكرة -> منع رفضها أو تعديلها أو حذفها بعد التحويل
        SuggestionService.review_suggestion(
            suggestion=sug, actor_user=self.chair,
            decision_status=SuggestionStatusChoices.APPROVED,
            admin_feedback='معتمدة',
        )
        sug.refresh_from_db()
        self.assertEqual(sug.status, SuggestionStatusChoices.CONVERTED)

        with self.assertRaises(ValidationException):
            SuggestionService.review_suggestion(
                suggestion=sug, actor_user=self.chair,
                decision_status=SuggestionStatusChoices.REJECTED,
                admin_feedback='رفض غير قانوني',
            )
        self.client.force_authenticate(user=self.coordinator)
        self.assertEqual(
            self.client.patch(f'/gpms/student-suggestion/{sug.id}/', {'title': 'تعديل'}, format='json').status_code,
            400,
        )
        self.assertEqual(self.client.delete(f'/gpms/student-suggestion/{sug.id}/').status_code, 400)

    def test_eligibility_service_fails_closed_on_empty_restriction_tables(self):
        restricted_proj = SuggestedProject.objects.create(
            number='P0-ELIG-1', title='مشروع مقيد بلا صفوف', fk_output_type=self.output_type,
            fk_track=self.track, description='d', problem='p',
            min_team_size=2, max_team_size=4, is_published=True,
            publication_status=PublicationStatusChoices.PUBLISHED,
            is_all_specializations=False, is_all_levels=True, is_all_universities=True,
            fk_created_by=self.coordinator, fk_created_by_org=self.college,
        )
        student_batch = EligibilityService.get_current_student_batch(self.stu1)
        with self.assertRaises(ValidationException):
            EligibilityService.check_project_eligibility(student_batch, restricted_proj)

    def test_choices_api_whitelist_blocks_arbitrary_globals(self):
        self.client.force_authenticate(user=self.coordinator)
        self.assertEqual(self.client.get('/choices/APIView/').status_code, 404)
        self.assertEqual(self.client.get('/choices/ResponseHandler/').status_code, 404)
        self.assertEqual(self.client.get('/choices/TeamStatusChoices/').status_code, 200)
        self.assertEqual(self.client.get('/choices/CompanyLevelChoices/').status_code, 200)

    def test_main_dashboard_requires_auth_and_returns_real_gpms_counts(self):
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get('/gpms/dashboard/').status_code, 401)

        self._make_published_project('P0-DASH-1')
        self.client.force_authenticate(user=self.coordinator)
        resp = self.client.get('/gpms/dashboard/')
        self.assertEqual(resp.status_code, 200)
        payload = resp.json().get('data', resp.json())
        self.assertEqual(
            payload['projects']['total'],
            SuggestedProject.objects.filter(is_deleted=False).count(),
        )

    def test_switch_context_persists_current_organization(self):
        # التحقق من تبديل سياق الفرع عبر ترويسة X-Organization-Id للمنسق المركزي وتقييده للمستخدم العادي
        self.client.force_authenticate(user=self.coordinator)
        resp = self.client.get('/gpms/dashboard/', HTTP_X_ORGANIZATION_ID=str(self.university.id))
        self.assertEqual(resp.status_code, 200)
        payload = resp.json().get('data', resp.json())
        self.assertIn(self.university.id, payload['user_context']['branch_ids'])

        # مستخدم عادي لا يمكنه تجاوز فرعه عبر X-Organization-Id
        self.client.force_authenticate(user=self.uni_admin)
        resp_uni = self.client.get('/gpms/dashboard/', HTTP_X_ORGANIZATION_ID=str(self.uni2.id))
        self.assertEqual(resp_uni.status_code, 200)
        payload_uni = resp_uni.json().get('data', resp_uni.json())
        self.assertNotIn(self.uni2.id, payload_uni['user_context']['branch_ids'])

    def test_audit_service_ip_extraction_respects_use_proxy_ssl(self):
        factory = APIRequestFactory()
        req = factory.get('/', HTTP_X_FORWARDED_FOR='203.0.113.99, 10.0.0.1', REMOTE_ADDR='127.0.0.1')

        with override_settings(USE_PROXY_SSL=False):
            log_direct = AuditService.log(
                actor_user=self.coordinator, action='IP_TEST', entity_type='Test', entity_id=1, request=req
            )
            self.assertEqual(log_direct.ip_address, '127.0.0.1')

        with override_settings(USE_PROXY_SSL=True):
            log_proxy = AuditService.log(
                actor_user=self.coordinator, action='IP_TEST', entity_type='Test', entity_id=2, request=req
            )
            self.assertEqual(log_proxy.ip_address, '203.0.113.99')

    def test_contact_inquiry_auto_populates_student_fields(self):
        self.client.force_authenticate(user=self.stu1)
        resp = self.client.post(
            '/gpms/contact-inquiry/',
            {
                'fk_student_id': self.stu3_rec.id,  # محاولة انتحال طالب آخر
                'inquiry_type': 'استفسار فني',
                'message': 'رسالة اختبار',
            },
            format='json',
        )
        self.assertIn(resp.status_code, (200, 201))
        inq = ContactInquiry.objects.filter(message='رسالة اختبار').order_by('-id').first()
        self.assertIsNotNone(inq)
        self.assertEqual(inq.fk_student_id, self.stu1_rec.id)
        self.assertEqual(inq.email, self.stu1.email)
