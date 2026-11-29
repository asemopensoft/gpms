"""
gpms/tests/test_phase1_backend_fixes.py

اختبارات التحقق لإصلاحات المرحلة الأولى (Phase 1 — GPMS Backend):
- VER-NEW-01 & AUD-003: النقاط العامة (AllowAny) والنقاط المحمية (401 للزائر والتوكن غير الصالح)
- AUD-004 & AUD-023 (WF25): صلاحيات تحديثات تقدم الفرق للطالب والمشرف والأدوار غير المخولة
- AUD-017: توجيه WebSocket للإشعارات (ws/notifications/) عبر OpenSoftCoreV41.advanced_chat
- AUD-006: اعتماد GPMSAccessControl على Core CustomGroup/UserType دون مطابقة اسم المستخدم
- AUD-008 & WF27: عزل النطاق وحماية ContactInquiry من القراءة والرد غير المصرح بهما
"""
import asyncio
import unittest
from datetime import date
from types import SimpleNamespace

from channels.testing import WebsocketCommunicator
from django.contrib.auth.hashers import make_password
from django.test import TestCase, TransactionTestCase
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.test import APIClient, APIRequestFactory, force_authenticate
from rest_framework_simplejwt.tokens import AccessToken

from OpenSoftCoreV41.common.models.Branch import Organization
from OpenSoftCoreV41.usermanager.models.User import User
from OpenSoftCoreV41.usermanager.permissions import CorePermission

from config.asgi import application as asgi_application
from config.levels import CompanyLevel, TypeOfMainSystemChoices
from gpms.apis.base import GPMSScopedMVS
from gpms.apis.content import ContactInquiryMVS, FAQMVS
from gpms.apis.evaluation import CriteriaSetMVS
from gpms.apis.projects import SuggestedProjectMVS
from gpms.apis.roadmap import TeamProgressUpdateMVS
from gpms.choices import (
    GPMSRoleChoices,
    MemberStatusChoices,
    ProgressUpdateStatusChoices,
    PublicationStatusChoices,
    TeamStatusChoices,
)
from gpms.models import (
    ContactInquiry,
    OutputType,
    ProjectTeam,
    ProjectTrack,
    RoadmapTemplate,
    SuggestedProject,
    TeamMember,
    TeamProgressUpdate,
    YearlyRoadmap,
    YearlyRoadmapPhase,
)
from gpms.permissions import GPMSAccessControl
import gpms.permissions as gpms_permissions_mod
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


class _DummyGroupsManager:
    """مدير مجموعات وهمي في الذاكرة لاختبار عزل مطابقة اسم المستخدم دون لمس قاعدة البيانات."""

    def __init__(self, pairs):
        self._pairs = list(pairs)

    def filter(self, **kwargs):
        return self

    def values_list(self, *fields):
        return list(self._pairs)


def _create_phase1_user(username, utype, org, group_en, is_super=False):
    user = User.objects.create(
        username=username,
        email=f'{username}@gpms.edu',
        first_name=username,
        last_name='Phase1',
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


class Phase1PublicAndAuthTests(TestCase):
    """التحقق من VER-NEW-01 (النقاط العامة) و401 للزائر والتوكن غير الصالح."""

    databases = '__all__'

    def setUp(self):
        self.client = APIClient()

    def test_T_PUB_01_faq_public_anonymous_200(self):
        resp = self.client.get('/gpms/faq/public/')
        self.assertEqual(resp.status_code, 200)

    def test_T_PUB_02_criteria_set_resolve_anonymous_200(self):
        resp = self.client.get('/gpms/criteria-set/resolve/')
        self.assertEqual(resp.status_code, 200)

    def test_T_PUB_03_suggested_project_public_catalog_anonymous_200(self):
        resp = self.client.get('/gpms/suggested-project/public-catalog/')
        self.assertEqual(resp.status_code, 200)

    def test_T_PUB_04_content_page_by_slug_anonymous_not_500(self):
        resp = self.client.get('/gpms/content-page/by-slug/nonexistent-phase1-slug/')
        self.assertEqual(resp.status_code, 404)

    def test_T_AUTH_01_protected_suggested_project_anonymous_401(self):
        resp = self.client.get('/gpms/suggested-project/')
        self.assertEqual(resp.status_code, 401)

    def test_T_AUTH_02_protected_team_anonymous_401(self):
        resp = self.client.get('/gpms/team/')
        self.assertEqual(resp.status_code, 401)

    def test_T_AUTH_03_protected_proposal_anonymous_401(self):
        resp = self.client.get('/gpms/proposal/')
        self.assertEqual(resp.status_code, 401)

    def test_T_AUTH_04_criteria_set_active_unregistered_action_anonymous_401(self):
        resp = self.client.get('/gpms/criteria-set/active/')
        self.assertEqual(resp.status_code, 401)

    def test_T_AUTH_05_invalid_jwt_token_401(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid.jwt.token')
        resp = self.client.get('/gpms/suggested-project/')
        self.assertEqual(resp.status_code, 401)

    def test_T_PERM_01_get_permissions_preserves_allow_any_and_adds_is_authenticated(self):
        pub_view = FAQMVS()
        pub_view.action = 'public'
        pub_view.permission_classes = [AllowAny]
        pub_perms = pub_view.get_permissions()
        self.assertEqual(len(pub_perms), 1)
        self.assertIsInstance(pub_perms[0], AllowAny)

        prot_view = SuggestedProjectMVS()
        prot_view.action = 'list'
        prot_perms = prot_view.get_permissions()
        self.assertTrue(any(isinstance(p, IsAuthenticated) for p in prot_perms))
        self.assertTrue(any(isinstance(p, CorePermission) for p in prot_perms))
        self.assertIsInstance(prot_perms[0], IsAuthenticated)


class Phase1WF25AndRoleAuthTests(TestCase):
    """التحقق من WF25 (AUD-004/AUD-023) وتفويض الأدوار في Core على قاعدة اختبار معزولة."""

    databases = '__all__'

    def setUp(self):
        self.factory = APIRequestFactory()
        self.client = APIClient()

        self.university = Organization.objects.create(
            name_ar='جامعة الاختبار',
            name_en='Phase1 University',
            company_level=CompanyLevel.COMPANY,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no='P1-U1',
        )
        self.college = Organization.objects.create(
            name_ar='كلية الحاسوب',
            name_en='Phase1 College',
            company_level=CompanyLevel.COLLEGE,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            fk_parent_organization=self.university,
            branch_no='P1-C1',
        )

        ensure_gpms_screens_and_groups(org_id=self.college.id)

        user_type_model = User._meta.get_field('fk_user_type').related_model
        ut_student, _ = user_type_model.objects.get_or_create(
            id=2, defaults={'name_ar': 'طالب', 'name_en': 'student', 'is_active': True}
        )
        ut_employee, _ = user_type_model.objects.get_or_create(
            id=3, defaults={'name_ar': 'موظف', 'name_en': 'employee', 'is_active': True}
        )
        ut_teacher, _ = user_type_model.objects.get_or_create(
            id=5, defaults={'name_ar': 'مدرس', 'name_en': 'teacher', 'is_active': True}
        )

        self.users = {
            'coordinator': _create_phase1_user('coordinator', ut_employee, self.college, 'GPMS Administrators', is_super=True),
            'data_entry': _create_phase1_user('data_entry', ut_employee, self.college, 'GPMS Data Entry'),
            'uni_admin': _create_phase1_user('uni_admin', ut_employee, self.college, 'GPMS University Admins'),
            'chair': _create_phase1_user('chair', ut_employee, self.college, 'GPMS Department Heads'),
            'supervisor': _create_phase1_user('supervisor', ut_teacher, self.college, 'GPMS Supervisors'),
            'supervisor_salem': _create_phase1_user('supervisor_salem', ut_teacher, self.college, 'GPMS Supervisors'),
            'student_lead': _create_phase1_user('student_lead', ut_student, self.college, 'GPMS Students'),
            'student_omar': _create_phase1_user('student_omar', ut_student, self.college, 'GPMS Students'),
        }

        self.ay = create_ums_academic_year('2026-2027', is_cournt=True)
        self.foundation = create_ums_foundation(self.college)
        self.sec_cs, self.spec_cs = create_ums_section_and_spec(
            self.college, self.foundation, section_name='قسم علوم الحاسوب P1', spec_name='علوم الحاسوب P1', code='P1CS'
        )
        self.batch, self.lvl, self.sem = create_ums_batch_level(self.spec_cs, self.ay)
        self.emp_chair, _ = create_ums_employee(
            self.users['chair'], self.college, name_ar='رئيس قسم P1', dept_name=self.sec_cs.name_ar, is_faculty=True, is_manager=True
        )
        self.emp_sup, _ = create_ums_employee(
            self.users['supervisor'], self.college, name_ar='مشرف P1', dept_name=self.sec_cs.name_ar, is_faculty=True
        )
        self.emp_sup_salem, _ = create_ums_employee(
            self.users['supervisor_salem'], self.college, name_ar='مشرف سالم P1', dept_name=self.sec_cs.name_ar, is_faculty=True
        )
        self.stu_lead_rec, self.sb_lead = create_ums_student(
            self.users['student_lead'], self.college, self.foundation, self.spec_cs, self.batch, self.lvl, self.sem, self.ay,
            full_name_ar='طالب قائد P1',
        )
        self.stu_omar_rec, self.sb_omar = create_ums_student(
            self.users['student_omar'], self.college, self.foundation, self.spec_cs, self.batch, self.lvl, self.sem, self.ay,
            full_name_ar='طالب عمر P1',
        )

        self.output_type = OutputType.objects.create(name_ar='تطبيق', name_en='App', code_prefix='P1')
        self.track = ProjectTrack.objects.create(name_ar='مسار', name_en='Track', fk_ums_specialization=self.spec_cs)
        self.project = SuggestedProject.objects.create(
            number='P1-001',
            title='مشروع اختبار المرحلة الأولى',
            fk_output_type=self.output_type,
            fk_track=self.track,
            description='وصف',
            problem='مشكلة',
            min_team_size=2,
            max_team_size=4,
            is_published=True,
            publication_status=PublicationStatusChoices.PUBLISHED,
            fk_created_by=self.users['coordinator'],
            fk_created_by_org=self.college,
        )
        self.team = ProjectTeam.objects.create(
            fk_project=self.project,
            fk_branch=self.college,
            fk_academic_year=self.ay,
            fk_section=self.sec_cs,
            min_size_at_creation=2,
            capacity_snapshot=4,
            status=TeamStatusChoices.IN_PROGRESS,
            fk_supervisor_employee=self.emp_sup,
        )
        TeamMember.objects.create(
            fk_team=self.team,
            fk_student=self.stu_lead_rec,
            fk_student_batch=self.sb_lead,
            status=MemberStatusChoices.ACTIVE,
            is_representative=True,
        )
        TeamMember.objects.create(
            fk_team=self.team,
            fk_student=self.stu_omar_rec,
            fk_student_batch=self.sb_omar,
            status=MemberStatusChoices.ACTIVE,
            is_representative=False,
        )
        self.template = RoadmapTemplate.objects.create(
            title_ar='قالب اختبار', fk_output_type=self.output_type, is_default=True
        )
        self.roadmap = YearlyRoadmap.objects.create(
            fk_template=self.template, fk_academic_year=self.ay, fk_branch=self.college
        )
        self.phase = YearlyRoadmapPhase.objects.create(
            fk_yearly_roadmap=self.roadmap,
            phase_label='Q1',
            title_ar='المرحلة الأولى',
            start_date=date(2026, 9, 1),
            end_date=date(2026, 12, 31),
            order=1,
        )
        self.progress_update = TeamProgressUpdate.objects.create(
            fk_team=self.team,
            fk_yearly_roadmap_phase=self.phase,
            fk_submitted_by_student=self.stu_lead_rec,
            progress_percent=40,
            description='تقدم أولي',
            status=ProgressUpdateStatusChoices.PENDING_REVIEW,
        )
        self.inquiry = ContactInquiry.objects.create(
            name='طالب مستفسر',
            email='inq@gpms.edu',
            inquiry_type='استفسار عام',
            message='سؤال تجريبي',
            fk_student=self.stu_lead_rec,
        )

    def _run_check_permissions(self, view_cls, method, action, user):
        raw_req = getattr(self.factory, method.lower())('/')
        force_authenticate(raw_req, user=user)
        view = view_cls()
        view.action_map = {method.lower(): action}
        view.action = action
        view.format_kwarg = None
        drf_req = view.initialize_request(raw_req)
        view.request = drf_req
        view.check_permissions(drf_req)

    def test_T_WF25_01_student_allowed_core_create_denied_edit_and_delete(self):
        student = self.users['student_lead']
        self._run_check_permissions(TeamProgressUpdateMVS, 'POST', 'create', student)
        with self.assertRaises(PermissionDenied):
            self._run_check_permissions(TeamProgressUpdateMVS, 'PATCH', 'partial_update', student)
        with self.assertRaises(PermissionDenied):
            self._run_check_permissions(TeamProgressUpdateMVS, 'DELETE', 'destroy', student)

    def test_T_WF25_02_supervisor_allowed_core_review_denied_delete(self):
        sup = self.users['supervisor']
        self._run_check_permissions(TeamProgressUpdateMVS, 'POST', 'review', sup)
        self._run_check_permissions(TeamProgressUpdateMVS, 'PATCH', 'review', sup)
        with self.assertRaises(PermissionDenied):
            self._run_check_permissions(TeamProgressUpdateMVS, 'DELETE', 'destroy', sup)

    def test_T_WF25_03_data_entry_denied_wf25_create_and_review(self):
        self.client.force_authenticate(user=self.users['data_entry'])
        r_create = self.client.post(
            '/gpms/team-progress-update/',
            {
                'fk_team': self.team.id,
                'fk_yearly_roadmap_phase': self.phase.id,
                'progress_percent': 50,
                'description': 'de check',
            },
            format='json',
        )
        self.assertEqual(r_create.status_code, 403)
        r_review = self.client.post(
            f'/gpms/team-progress-update/{self.progress_update.id}/review/',
            {'status': 2},
            format='json',
        )
        self.assertEqual(r_review.status_code, 403)

    def test_T_WF25_04_student_rep_reaches_service_validation_not_403(self):
        self.client.force_authenticate(user=self.users['student_lead'])
        resp = self.client.post(
            '/gpms/team-progress-update/',
            {
                'fk_team': self.team.id,
                'fk_yearly_roadmap_phase': self.phase.id,
                'progress_percent': 150,
                'description': 'validation check',
            },
            format='json',
        )
        self.assertEqual(resp.status_code, 400)

    def test_T_WF25_05_non_rep_student_denied_by_business_rule_403(self):
        self.client.force_authenticate(user=self.users['student_omar'])
        resp = self.client.post(
            '/gpms/team-progress-update/',
            {
                'fk_team': self.team.id,
                'fk_yearly_roadmap_phase': self.phase.id,
                'progress_percent': 50,
                'description': 'non-rep check',
            },
            format='json',
        )
        self.assertEqual(resp.status_code, 403)

    def test_T_WF25_06_assigned_supervisor_reaches_review_validation_not_403(self):
        self.client.force_authenticate(user=self.users['supervisor'])
        resp = self.client.post(
            f'/gpms/team-progress-update/{self.progress_update.id}/review/',
            {},
            format='json',
        )
        self.assertEqual(resp.status_code, 400)

    def test_T_WF25_07_unassigned_supervisor_denied_403(self):
        self.client.force_authenticate(user=self.users['supervisor_salem'])
        resp = self.client.post(
            f'/gpms/team-progress-update/{self.progress_update.id}/review/',
            {'status': 2},
            format='json',
        )
        # مع عزل النطاق (IDOR) قد يُرجع 404 لأن التحديث خارج فرق المشرف، أو 403 عند الوصول المباشر للخدمة
        self.assertIn(resp.status_code, (403, 404))

    def test_T_WF25_08_student_denied_review_action_403(self):
        self.client.force_authenticate(user=self.users['student_lead'])
        resp = self.client.post(
            f'/gpms/team-progress-update/{self.progress_update.id}/review/',
            {'status': 2},
            format='json',
        )
        self.assertEqual(resp.status_code, 403)

    def test_T_ROLE_01_authenticated_get_regression_and_negative_access(self):
        for uname in ('coordinator', 'data_entry', 'uni_admin', 'chair', 'supervisor'):
            self.client.force_authenticate(user=self.users[uname])
            r_dash = self.client.get('/gpms/dashboard/')
            self.assertEqual(r_dash.status_code, 200, f'Dashboard failed for {uname}')
            r_prog = self.client.get('/gpms/team-progress-update/')
            self.assertEqual(r_prog.status_code, 200, f'Progress list failed for {uname}')

        # الطالب يملك الوصول لبنك المشاريع وتحديثات التقدم، لكنه ممنوع من لوحة التحكم الإدارية وسجل التدقيق والرد على الاستفسارات
        self.client.force_authenticate(user=self.users['student_lead'])
        self.assertEqual(self.client.get('/gpms/suggested-project/').status_code, 200)
        self.assertEqual(self.client.get('/gpms/team-progress-update/').status_code, 200)
        self.assertEqual(self.client.get('/gpms/dashboard/').status_code, 403)
        self.assertEqual(self.client.get('/gpms/audit-log/').status_code, 403)
        self.assertEqual(
            self.client.post(
                f'/gpms/contact-inquiry/{self.inquiry.id}/reply/',
                {'reply': 'unauthorized'},
                format='json',
            ).status_code,
            403,
        )


class Phase1AccessControlAndScopeTests(TestCase):
    """التحقق من AUD-006 (إزالة مطابقة اسم المستخدم وحذف GPMSRolePermission) وAUD-008."""

    databases = '__all__'

    def test_T_RBAC_01_dead_gpms_role_permission_removed(self):
        self.assertFalse(hasattr(gpms_permissions_mod, 'GPMSRolePermission'))

    def test_T_RBAC_02_username_does_not_escalate_privileges(self):
        fake_student = SimpleNamespace(
            is_authenticated=True,
            username='admin_chair_coordinator',
            fk_user_type_id=2,
            fk_user_type=SimpleNamespace(name_en='student'),
            is_superuser=False,
            is_manager=False,
            groups=_DummyGroupsManager([('GPMS Students', 'مجموعة الطلاب')]),
        )
        self.assertEqual(GPMSAccessControl.get_user_roles(fake_student), {GPMSRoleChoices.R07_STUDENT})
        self.assertTrue(GPMSAccessControl.is_student_user(fake_student))

        numeric_chair = SimpleNamespace(
            id=99999,
            is_authenticated=True,
            username='emp_20411',
            fk_user_type_id=3,
            fk_user_type=SimpleNamespace(name_en='employee'),
            is_superuser=False,
            is_manager=False,
            groups=_DummyGroupsManager([('GPMS Department Heads', 'مجموعة رؤساء الأقسام')]),
        )
        self.assertIn(GPMSRoleChoices.R05_DEPT_HEAD, GPMSAccessControl.get_user_roles(numeric_chair))

    def test_T_SCOPE_01_active_org_header_restricted_to_user_scope(self):
        factory = APIRequestFactory()
        regular_user = SimpleNamespace(
            is_authenticated=True,
            is_superuser=False,
            fk_organization_id=2,
        )
        req_other = factory.get('/', HTTP_X_ORGANIZATION_ID='999')
        self.assertEqual(GPMSScopedMVS._resolve_active_org_id(req_other, regular_user), 2)

        super_user = SimpleNamespace(
            is_authenticated=True,
            is_superuser=True,
            fk_organization_id=2,
        )
        self.assertEqual(GPMSScopedMVS._resolve_active_org_id(req_other, super_user), 999)


class Phase1WebSocketRoutingTests(TransactionTestCase):
    """التحقق من AUD-017: توجيه ws/notifications/ عبر Core NotificationConsumer."""

    databases = '__all__'

    def setUp(self):
        org = Organization.objects.first() or Organization.objects.create(
            name_ar='جامعة WS',
            name_en='WS University',
            company_level=CompanyLevel.COLLEGE,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no='WS-01',
        )
        user_type_model = User._meta.get_field('fk_user_type').related_model
        ut_emp, _ = user_type_model.objects.get_or_create(
            id=3, defaults={'name_ar': 'موظف', 'name_en': 'employee', 'is_active': True}
        )
        self.coordinator = _create_phase1_user(
            'ws_coordinator', ut_emp, org, 'GPMS Administrators', is_super=True
        )

    def test_T_WS_01_anonymous_connection_routed_and_closed(self):
        async def _run():
            communicator = WebsocketCommunicator(asgi_application, '/ws/notifications/')
            connected, _ = await communicator.connect()
            self.assertTrue(connected)
            msg = await communicator.receive_output(timeout=2)
            self.assertEqual(msg['type'], 'websocket.close')
            await communicator.disconnect()

        asyncio.run(_run())

    def test_T_WS_02_invalid_token_routed_and_closed(self):
        async def _run():
            communicator = WebsocketCommunicator(asgi_application, '/ws/notifications/?token=invalid.jwt.token')
            connected, _ = await communicator.connect()
            self.assertTrue(connected)
            msg = await communicator.receive_output(timeout=2)
            self.assertEqual(msg['type'], 'websocket.close')
            await communicator.disconnect()

        asyncio.run(_run())

    def test_T_WS_03_authenticated_jwt_connects_and_stays_open(self):
        from unittest.mock import AsyncMock, patch
        from OpenSoftCoreV41.advanced_chat.consumers import NotificationConsumer

        token = str(AccessToken.for_user(self.coordinator))

        async def _run():
            with (
                patch.object(NotificationConsumer, 'update_connection_count', new=AsyncMock(return_value=0)),
                patch.object(NotificationConsumer, 'set_global_online_status', new=AsyncMock(return_value=[])),
                patch.object(NotificationConsumer, 'mark_all_messages_as_delivered', new=AsyncMock(return_value=[])),
            ):
                communicator = WebsocketCommunicator(asgi_application, f'/ws/notifications/?token={token}')
                connected, _ = await communicator.connect()
                self.assertTrue(connected)
                self.assertTrue(await communicator.receive_nothing(timeout=0.3))
                await communicator.disconnect()

        asyncio.run(_run())


if __name__ == '__main__':
    unittest.main()
