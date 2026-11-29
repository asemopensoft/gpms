"""
gpms/tests/test_phase1_integration_readiness.py

اختبارات آلية شاملة للتحقق من جاهزية الدمج الأصلي لنظام GPMS داخل نظام الجامعات (UMS)
والمزامنة مع بوابة الطالب والمشرف (Portal):
1. عزل الجامعات المتعددة ومنع تصعيد صلاحية `is_manager` لمدراء الجامعات.
2. قصر توسيع الفروع على الأبناء للأسفل (BFS) دون تسريب للأعلى.
3. قراءة ترويسات المؤسسة (`X-Organization-ExId`, `X-Organization-User-Id`) على OpenSoftCoreV41 4.1.0.
4. عزل قوائم `UMSLookupsAPIView` ضمن نطاق الجامعة.
5. استعلامات Django ORM المباشرة على موديلات UMS وعلاقات ForeignKey الحقيقية نحو جداول UMS (بدون `ums_bridge.py` أو `ums_queries.py` أو Raw SQL).
6. وجود `ex_id` في جميع موديلات GPMS الـ 52.
7. تشغيل أمر `seed_gpms_screens` بتكرارية آمنة (`--target=all` و`--target=portal`) دون المساس بأنظمة أخرى.
8. سلامة مصانع `gate_sync` في `gpms/sync_factories.py` (تغطية الـ 52 موديلاً، الترتيب الطوبولوجي، مسارات `branch_field`، وتسلسل `ex_id` لعلاقات UMS المباشرة).
"""
from io import StringIO
from pathlib import Path
import uuid

from django.apps import apps
from django.contrib.auth.hashers import make_password
from django.core.management import call_command
from django.db import models
from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from OpenSoftCoreV41.common.models.Branch import Organization
from OpenSoftCoreV41.screens.models.screen import Screen, UserTypeScreens
from OpenSoftCoreV41.screens.models.system import System
from OpenSoftCoreV41.usermanager.models.User import User, UserOrganization

from config.levels import CompanyLevel, TypeOfMainSystemChoices
from gpms.apis.dashboard import UMSLookupsAPIView
from gpms.apis.teams import ProjectTeamMVS
from gpms.choices import GPMSRoleChoices, PublicationStatusChoices
from gpms.models import (
    OutputType,
    ProjectTeam,
    ProjectTrack,
    ProjectTrackSpecialization,
    SuggestedProject,
    SystemSetting,
)
from gpms.permissions import GPMSAccessControl
from gpms.services import EligibilityService, SettingsService
from gpms.sync_factories import (
    UMS_ONLY_MODELS,
    build_gpms_sync_serializer,
    get_gpms_sync_models,
)
from gpms.tests.ums_fixtures import (
    create_ums_academic_year,
    create_ums_batch_level,
    create_ums_employee,
    create_ums_foundation,
    create_ums_section_and_spec,
    create_ums_student,
)

_TEST_PW_HASH = make_password('Test@123456')
_USER_TYPE_MODEL = User._meta.get_field('fk_user_type').related_model


def _ensure_user_types():
    ut_student, _ = _USER_TYPE_MODEL.objects.get_or_create(
        id=2, defaults={'name_ar': 'طالب', 'name_en': 'student', 'is_active': True}
    )
    ut_employee, _ = _USER_TYPE_MODEL.objects.get_or_create(
        id=3, defaults={'name_ar': 'موظف', 'name_en': 'employee', 'is_active': True}
    )
    ut_teacher, _ = _USER_TYPE_MODEL.objects.get_or_create(
        id=5, defaults={'name_ar': 'مدرس', 'name_en': 'teacher', 'is_active': True}
    )
    return ut_student, ut_employee, ut_teacher


class Phase1IsolationAndHeadersTest(TestCase):
    databases = '__all__'

    @classmethod
    def setUpTestData(cls):
        cls.ut_student, cls.ut_employee, cls.ut_teacher = _ensure_user_types()

        cls.ministry = Organization.objects.create(
            name_ar='وزارة التعليم العالي',
            name_en='Ministry of Higher Education',
            company_level=CompanyLevel.MINISTRY,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no='P1-MIN',
        )
        cls.uni_a = Organization.objects.create(
            name_ar='جامعة أ',
            name_en='University A',
            company_level=CompanyLevel.COMPANY,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            fk_parent_organization=cls.ministry,
            branch_no='P1-UA',
        )
        cls.college_a = Organization.objects.create(
            name_ar='كلية الهندسة أ',
            name_en='Engineering College A',
            company_level=CompanyLevel.COLLEGE,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            fk_parent_organization=cls.uni_a,
            branch_no='P1-CA',
        )
        cls.sub_college_a = Organization.objects.create(
            name_ar='فرع الكلية أ',
            name_en='Sub College A',
            company_level=CompanyLevel.COLLEGE,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            fk_parent_organization=cls.college_a,
            branch_no='P1-SCA',
        )
        cls.uni_b = Organization.objects.create(
            name_ar='جامعة ب',
            name_en='University B',
            company_level=CompanyLevel.COMPANY,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            fk_parent_organization=cls.ministry,
            branch_no='P1-UB',
        )

        cls.ministry_manager = User.objects.create(
            username='p1_ministry_mgr',
            email='p1_ministry_mgr@gpms.test',
            password=_TEST_PW_HASH,
            is_active=True,
            is_approved=True,
            is_manager=True,
            is_superuser=False,
            fk_user_type=cls.ut_employee,
            fk_organization=cls.ministry,
        )
        cls.uni_a_manager = User.objects.create(
            username='p1_uni_a_mgr',
            email='p1_uni_a_mgr@gpms.test',
            password=_TEST_PW_HASH,
            is_active=True,
            is_approved=True,
            is_manager=True,
            is_superuser=False,
            fk_user_type=cls.ut_employee,
            fk_organization=cls.uni_a,
        )
        cls.college_a_manager = User.objects.create(
            username='p1_college_a_mgr',
            email='p1_college_a_mgr@gpms.test',
            password=_TEST_PW_HASH,
            is_active=True,
            is_approved=True,
            is_manager=True,
            is_superuser=False,
            fk_user_type=cls.ut_employee,
            fk_organization=cls.college_a,
        )
        cls.superuser = User.objects.create(
            username='p1_superuser',
            email='p1_superuser@gpms.test',
            password=_TEST_PW_HASH,
            is_active=True,
            is_approved=True,
            is_superuser=True,
            is_staff=True,
            fk_user_type=cls.ut_employee,
            fk_organization=cls.ministry,
        )

        cls.output_type = OutputType.objects.create(
            name_ar='تطبيق ويب P1',
            name_en='Web App P1',
            code_prefix='P1W',
        )
        cls.track = ProjectTrack.objects.create(
            name_ar='مسار الأنظمة P1',
            name_en='Systems Track P1',
        )
        cls.project = SuggestedProject.objects.create(
            number='P1-001',
            title='مشروع عزل الجامعات',
            fk_output_type=cls.output_type,
            fk_track=cls.track,
            description='وصف',
            problem='مشكلة',
            publication_status=PublicationStatusChoices.PUBLISHED,
        )
        cls.ay = create_ums_academic_year('2026-2027', is_cournt=True)
        cls.team_a = ProjectTeam.objects.create(
            fk_project=cls.project,
            fk_branch=cls.college_a,
            fk_academic_year=cls.ay,
            min_size_at_creation=2,
            capacity_snapshot=4,
        )
        cls.team_b = ProjectTeam.objects.create(
            fk_project=cls.project,
            fk_branch=cls.uni_b,
            fk_academic_year=cls.ay,
            min_size_at_creation=2,
            capacity_snapshot=4,
        )

    def test_university_manager_gets_r04_not_r01_and_ministry_manager_gets_r01(self):
        uni_roles = GPMSAccessControl.get_user_roles(self.uni_a_manager)
        self.assertIn(GPMSRoleChoices.R04_UNIVERSITY_ADMIN, uni_roles)
        self.assertNotIn(GPMSRoleChoices.R01_ADMIN, uni_roles)
        self.assertFalse(GPMSAccessControl.is_privileged_user(self.uni_a_manager))

        ministry_roles = GPMSAccessControl.get_user_roles(self.ministry_manager)
        self.assertIn(GPMSRoleChoices.R01_ADMIN, ministry_roles)
        self.assertTrue(GPMSAccessControl.is_privileged_user(self.ministry_manager))

    def test_branch_ids_expand_downward_only_and_include_user_organizations(self):
        # College A must NOT see parent University A or Ministry upward, MUST see sub_college_a downward
        college_branches = GPMSAccessControl.get_user_branch_ids(self.college_a_manager)
        self.assertIn(self.college_a.id, college_branches)
        self.assertIn(self.sub_college_a.id, college_branches)
        self.assertNotIn(self.uni_a.id, college_branches)
        self.assertNotIn(self.ministry.id, college_branches)
        self.assertNotIn(self.uni_b.id, college_branches)

        # University A sees University A + College A + Sub-College A (3 levels downward)
        uni_branches = GPMSAccessControl.get_user_branch_ids(self.uni_a_manager)
        self.assertIn(self.uni_a.id, uni_branches)
        self.assertIn(self.college_a.id, uni_branches)
        self.assertIn(self.sub_college_a.id, uni_branches)
        self.assertNotIn(self.ministry.id, uni_branches)
        self.assertNotIn(self.uni_b.id, uni_branches)

        # Adding an active UserOrganization expands allowed branches cleanly
        UserOrganization.objects.create(
            fk_user=self.college_a_manager,
            fk_organization=self.uni_b,
            is_current=True,
        )
        updated_branches = GPMSAccessControl.get_user_branch_ids(self.college_a_manager)
        self.assertIn(self.uni_b.id, updated_branches)

    def test_university_manager_cannot_see_other_university_teams(self):
        factory = APIRequestFactory()
        request = factory.get('/api/gpms/team/')
        force_authenticate(request, user=self.uni_a_manager)

        view = ProjectTeamMVS(action_map={'get': 'list'})
        view.action = 'list'
        view.format_kwarg = None
        view.request = view.initialize_request(request)
        view.request.user = self.uni_a_manager

        qs_ids = set(view.get_queryset().values_list('id', flat=True))
        self.assertIn(self.team_a.id, qs_ids)
        self.assertNotIn(self.team_b.id, qs_ids)

    def test_explicit_header_org_resolution_with_ex_id_and_user_org_id(self):
        factory = APIRequestFactory()
        uo = UserOrganization.objects.create(
            fk_user=self.uni_a_manager,
            fk_organization=self.college_a,
            is_current=True,
        )

        # 1. X-Organization-ExId must resolve via Organization.ex_id even though UserOrganization has no ex_id
        req_exid = factory.get('/api/gpms/team/', HTTP_X_ORGANIZATION_EXID=str(self.college_a.ex_id))
        req_exid.user = self.uni_a_manager
        self.assertEqual(
            ProjectTeamMVS._get_explicit_header_org_id(req_exid, self.uni_a_manager),
            self.college_a.id,
        )

        # 2. X-Organization-User-Id (numeric UserOrganization.id) must resolve cleanly
        req_uo = factory.get('/api/gpms/team/', HTTP_X_ORGANIZATION_USER_ID=str(uo.id))
        req_uo.user = self.uni_a_manager
        self.assertEqual(
            ProjectTeamMVS._get_explicit_header_org_id(req_uo, self.uni_a_manager),
            self.college_a.id,
        )

    def test_ums_lookups_scopes_branches_to_university_for_non_central_users(self):
        # Assign uni_a_manager to the seeded GPMS University Admins group so CorePermission passes authentically
        call_command('seed_gpms_screens', target='all', org_id=self.uni_a.id, stdout=StringIO())
        CustomGroup = User._meta.get_field('groups').related_model
        uni_group = CustomGroup.objects.filter(name_en='GPMS University Admins', is_deleted=False).first()
        if uni_group:
            self.uni_a_manager.groups.add(uni_group)

        factory = APIRequestFactory()
        view = UMSLookupsAPIView.as_view()

        req_uni_a = factory.get('/api/gpms/ums-lookups/')
        force_authenticate(req_uni_a, user=self.uni_a_manager)
        resp_a = view(req_uni_a)
        self.assertEqual(resp_a.status_code, 200)
        branch_ids_a = {b['id'] for b in resp_a.data['data']['branches']}
        self.assertIn(self.uni_a.id, branch_ids_a)
        self.assertIn(self.college_a.id, branch_ids_a)
        self.assertNotIn(self.uni_b.id, branch_ids_a)
        self.assertNotIn(self.ministry.id, branch_ids_a)

        req_super = factory.get('/api/gpms/ums-lookups/')
        force_authenticate(req_super, user=self.superuser)
        resp_super = view(req_super)
        self.assertEqual(resp_super.status_code, 200)
        branch_ids_super = {b['id'] for b in resp_super.data['data']['branches']}
        self.assertIn(self.uni_a.id, branch_ids_super)
        self.assertIn(self.uni_b.id, branch_ids_super)


class Phase1NativeUMSORMIntegrationTest(TestCase):
    databases = '__all__'

    def setUp(self):
        self.ut_student, self.ut_employee, self.ut_teacher = _ensure_user_types()
        self.org = Organization.objects.create(
            name_ar='كلية تقنية المعلومات',
            name_en='IT College',
            company_level=CompanyLevel.COLLEGE,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no='P1-IT',
        )
        self.emp_user = User.objects.create(
            username='p1_real_doc',
            email='p1_real_doc@gpms.test',
            password=_TEST_PW_HASH,
            is_active=True,
            is_approved=True,
            fk_user_type=self.ut_teacher,
            fk_organization=self.org,
        )
        self.stu_user = User.objects.create(
            username='p1_real_student',
            email='p1_real_student@gpms.test',
            password=_TEST_PW_HASH,
            is_active=True,
            is_approved=True,
            fk_user_type=self.ut_student,
            fk_organization=self.org,
        )

    def test_no_ums_bridge_queries_views_dev_or_raw_sql_remains_in_gpms_app(self):
        gpms_dir = Path(__file__).resolve().parents[1]
        services_dir = gpms_dir / 'services'
        self.assertFalse((services_dir / 'ums_bridge.py').exists())
        self.assertFalse((services_dir / 'ums_queries.py').exists())
        self.assertFalse((gpms_dir / 'views').exists())
        self.assertFalse((gpms_dir / 'dev_ums').exists())

        cmd_files = sorted(
            p.name for p in (gpms_dir / 'management' / 'commands').glob('*.py')
            if p.name != '__init__.py'
        )
        self.assertEqual(cmd_files, ['seed_gpms_screens.py'])

        for py_file in [gpms_dir / 'permissions.py', gpms_dir / 'sync_factories.py', *services_dir.glob('*.py')]:
            src = py_file.read_text(encoding='utf-8')
            self.assertNotIn('connection.cursor', src, f'Found raw SQL cursor in {py_file.name}')
            self.assertNotIn('SELECT ', src, f'Found raw SQL SELECT in {py_file.name}')

    def test_native_ums_orm_reads_real_ums_models_directly(self):
        from system_management.models.Section import Section

        ay_old = create_ums_academic_year('2025-2026', is_cournt=False)
        ay_cur = create_ums_academic_year('2026-2027', is_cournt=True)
        foundation = create_ums_foundation(self.org)
        section, spec = create_ums_section_and_spec(
            self.org,
            foundation,
            section_name='قسم هندسة البرمجيات',
            spec_name='هندسة برمجيات',
            code='SE',
        )
        batch, lvl, sem = create_ums_batch_level(spec, ay_cur, level_no=4)
        emp, _dept = create_ums_employee(
            self.emp_user,
            self.org,
            name_ar='د. فهد الحقيقي',
            dept_name='قسم هندسة البرمجيات',
            is_faculty=True,
        )
        stu, sb = create_ums_student(
            self.stu_user,
            self.org,
            foundation,
            spec,
            batch,
            lvl,
            sem,
            ay_cur,
            full_name_ar='سالم الحقيقي',
            academic_no='2026-REAL-01',
        )

        # 1. Real UMS employee ORM directly via GPMSAccessControl (name_ar + fk_department__fk_organization)
        emp_obj = GPMSAccessControl.get_employee_for_user(self.emp_user)
        self.assertIsNotNone(emp_obj)
        self.assertEqual(emp_obj.id, emp.id)
        self.assertEqual(emp_obj.name_ar, 'د. فهد الحقيقي')
        self.assertEqual(GPMSAccessControl.get_employee_branch_id(emp_obj), self.org.id)
        self.assertTrue(GPMSAccessControl.is_employee_supervisor_eligible(emp_obj))

        # 2. Real UMS current academic year (`is_cournt=True`) via SettingsService direct ORM
        self.assertNotEqual(ay_old.id, ay_cur.id)
        SystemSetting.objects.filter(key__in=['CURRENT_ACADEMIC_YEAR_ID', 'current_academic_year_id']).delete()
        self.assertEqual(SettingsService.get_current_academic_year_id(), ay_cur.id)

        # 3. Real UMS student ORM (`Student` + `StudentBatch` + `Batch` -> `Specialization` -> `Section`)
        sb_obj = EligibilityService.get_current_student_batch(self.stu_user)
        self.assertIsNotNone(sb_obj)
        self.assertEqual(sb_obj.fk_student_id, stu.id)
        self.assertEqual(sb_obj.id, sb.id)
        self.assertEqual(sb_obj.academic_no, '2026-REAL-01')
        self.assertEqual(EligibilityService.get_specialization(sb_obj).id, spec.id)
        self.assertEqual(EligibilityService.get_section_id(sb_obj), section.id)
        self.assertEqual(EligibilityService.get_level_number(sb_obj), 4)

        # 4. UMSLookupsAPIView reads real UMS tables directly (sections, specializations, levels, students, supervisors)
        factory = APIRequestFactory()
        req = factory.get('/gpms/ums-lookups/')
        force_authenticate(req, user=self.emp_user)
        self.emp_user.is_superuser = True
        self.emp_user.save(update_fields=['is_superuser'])
        resp = UMSLookupsAPIView.as_view()(req)
        self.assertEqual(resp.status_code, 200)
        payload = resp.data['data']
        self.assertIn(section.id, [s['id'] for s in payload['sections']])
        self.assertIn(spec.id, [sp['id'] for sp in payload['specializations']])
        self.assertEqual([st['student_id'] for st in payload['students'] if st['student_id'] == stu.id], [stu.id])
        self.assertEqual(payload['students'][0]['academic_no'], '2026-REAL-01')
        self.assertTrue(len(payload['levels']) >= 4)
        self.assertEqual(payload['levels'][0]['level_number'], 1)

        # Ensure soft-deleted section disappears immediately (zero hardcoded fallback)
        Section.objects.filter(id=section.id).update(is_deleted=True)
        req2 = factory.get('/gpms/ums-lookups/', {'branch_id': self.org.id})
        force_authenticate(req2, user=self.emp_user)
        resp2 = UMSLookupsAPIView.as_view()(req2)
        self.assertEqual(resp2.status_code, 200)
        self.assertNotIn(section.id, [s['id'] for s in resp2.data['data']['sections']])


class Phase1ExIdSeederAndSyncFactoriesTest(TestCase):
    databases = '__all__'

    def test_all_52_gpms_models_have_uuid_ex_id_field(self):
        gpms_models = list(apps.get_app_config('gpms').get_models())
        self.assertEqual(len(gpms_models), 52)
        for model in gpms_models:
            field_names = {f.name: f for f in model._meta.concrete_fields}
            self.assertIn('ex_id', field_names, f'{model.__name__} is missing ex_id field')
            self.assertIsInstance(
                field_names['ex_id'],
                models.UUIDField,
                f'{model.__name__}.ex_id must be a UUIDField',
            )

    def test_seed_gpms_screens_is_idempotent_and_preserves_non_gpms_systems(self):
        Organization.objects.create(
            name_ar='جامعة البذر',
            name_en='Seed Uni',
            company_level=CompanyLevel.COMPANY,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no='P1-SEED',
        )
        foreign_sys = System.objects.create(
            name_en='UMS Admissions',
            name_ar='القبول والتسجيل',
            is_main=True,
            is_deleted=False,
        )
        foreign_screen = Screen.objects.create(
            route='ums-admissions-home',
            path='ums/admissions',
            component='AdmissionsView',
            view='AdmissionsMVS',
            name_ar='شاشة القبول',
            name_en='Admissions Screen',
            screen_type=1,
            fk_default_system=foreign_sys,
            is_active=True,
            is_deleted=False,
        )

        # Also ensure a foreign system owning UserMVS is NEVER stolen by --target=ums
        foreign_users_screen = Screen.objects.create(
            route='ums-users-management',
            path='ums/users',
            component='UserView',
            view='UserMVS',
            name_ar='إدارة المستخدمين',
            name_en='Users Management',
            screen_type=1,
            fk_default_system=foreign_sys,
            is_active=True,
            is_deleted=False,
        )

        # First full run (reuses existing GPMS system from migrations without duplicating it)
        out1 = StringIO()
        call_command('seed_gpms_screens', target='all', stdout=out1)
        gpms_sys = System.objects.get(name_en='GPMS System', is_deleted=False)
        self.assertFalse(System.objects.filter(name_en='GPMS', is_deleted=False).exists())
        count_after_first = Screen.objects.filter(fk_default_system=gpms_sys, is_deleted=False).count()
        self.assertGreaterEqual(count_after_first, 55)

        # Second full run must be strictly idempotent (zero duplicate screens)
        out2 = StringIO()
        call_command('seed_gpms_screens', target='all', stdout=out2)
        count_after_second = Screen.objects.filter(fk_default_system=gpms_sys, is_deleted=False).count()
        self.assertEqual(count_after_second, count_after_first)

        # UMS target must preserve foreign UserMVS screen under its own foreign_sys
        out_ums = StringIO()
        call_command('seed_gpms_screens', target='ums', stdout=out_ums)
        foreign_users_screen.refresh_from_db()
        self.assertEqual(foreign_users_screen.fk_default_system_id, foreign_sys.id)

        # Foreign system & screen remain completely untouched
        self.assertTrue(System.objects.filter(pk=foreign_sys.pk, name_en='UMS Admissions', is_deleted=False).exists())
        self.assertTrue(Screen.objects.filter(pk=foreign_screen.pk, route='ums-admissions-home', is_deleted=False).exists())

        # Portal profile seeds cleanly and keeps Student/Supervisor UserTypeScreens intact
        out3 = StringIO()
        call_command('seed_gpms_screens', target='portal', stdout=out3)
        self.assertIn('GPMS screens sync complete (target=portal)', out3.getvalue())
        self.assertTrue(
            UserTypeScreens.objects.filter(
                fk_screen__route='gpms-student-portal',
                user_type_id=2,
            ).exists()
        )

    def test_sync_factories_cover_all_models_with_valid_topological_order_and_branch_fields(self):
        configs = get_gpms_sync_models()
        synced_models = [cfg.model_class for cfg in configs]
        ums_only_set = set(UMS_ONLY_MODELS)
        synced_set = set(synced_models)
        all_gpms_models = set(apps.get_app_config('gpms').get_models())

        # Exact partition of all 52 models: 44 synced + 8 UMS-only
        self.assertEqual(len(configs), 44)
        self.assertEqual(len(synced_set), 44)
        self.assertEqual(len(ums_only_set), 8)
        self.assertEqual(synced_set.intersection(ums_only_set), set())
        self.assertEqual(synced_set.union(ums_only_set), all_gpms_models)

        # Strictly increasing priorities and valid topological FK order
        priority_by_model = {cfg.model_class: cfg.priority for cfg in configs}
        prev_prio = -1
        for cfg in configs:
            self.assertGreater(cfg.priority, prev_prio, f'Priority not strictly increasing at {cfg.subject}')
            prev_prio = cfg.priority

            # Every FK to another GPMS model must exist in synced_set with priority <= current (strictly < unless self-FK)
            for field in cfg.model_class._meta.concrete_fields:
                if isinstance(field, (models.ForeignKey, models.OneToOneField)):
                    rel = field.related_model
                    if rel in all_gpms_models:
                        self.assertIn(
                            rel,
                            synced_set,
                            f'Synced model {cfg.model_class.__name__}.{field.name} points to UMS-only model {rel.__name__}',
                        )
                        if rel is not cfg.model_class:
                            self.assertLess(
                                priority_by_model[rel],
                                cfg.priority,
                                f'FK parent {rel.__name__} must have lower priority than {cfg.model_class.__name__}',
                            )

            # Validate branch_field ORM lookup compiles cleanly
            if cfg.branch_field:
                qs = cfg.model_class.objects.filter(**{f'{cfg.branch_field}_id__in': []})
                self.assertEqual(list(qs), [])

            # Validate file_fields refer to real FileField/ImageField columns
            if cfg.file_fields:
                for fname in cfg.file_fields:
                    fld = cfg.model_class._meta.get_field(fname)
                    self.assertIsInstance(fld, (models.FileField, models.ImageField))

            # Validate RegisterModelType serialization metadata
            cfg_dict = cfg.model_to_dict()
            self.assertEqual(cfg_dict['remote_id'], 'ex_id')
            self.assertEqual(cfg_dict['group'], 'gpms')
            self.assertTrue(
                cfg_dict['is_sync_viewset'] and bool(cfg.viewset),
                f'{cfg.subject} must set viewset so gate_sync never hits SyncScreen.get_or_create(fk_screen=None)',
            )

    def test_sync_serializer_emits_ex_id_and_relation_uuids(self):
        org = Organization.objects.create(
            name_ar='جامعة المزامنة',
            name_en='Sync University',
            company_level=CompanyLevel.COMPANY,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no='P1-SYNC',
        )
        ay = create_ums_academic_year('2026-2027', is_cournt=True)
        foundation = create_ums_foundation(org)
        section, spec = create_ums_section_and_spec(org, foundation, section_name='قسم الحاسوب', spec_name='علوم حاسوب', code='SY')

        ot = OutputType.objects.create(name_ar='مخرج مزامنة', code_prefix='SYN')
        track = ProjectTrack.objects.create(name_ar='مسار مزامنة', fk_ums_specialization=spec)
        pts = ProjectTrackSpecialization.objects.create(
            fk_track=track,
            fk_ums_specialization=spec,
            specialization_name_ar=spec.name_ar,
        )
        proj = SuggestedProject.objects.create(
            number='SYN-001',
            title='مشروع مزامنة',
            fk_output_type=ot,
            fk_track=track,
            description='وصف',
            problem='مشكلة',
        )
        team = ProjectTeam.objects.create(
            fk_project=proj,
            fk_branch=org,
            fk_section=section,
            fk_academic_year=ay,
            min_size_at_creation=2,
            capacity_snapshot=4,
        )

        # Serialize ProjectTrackSpecialization (ExIdModel + native UMS Specialization FK)
        pts_data = build_gpms_sync_serializer(ProjectTrackSpecialization)(pts).data
        self.assertEqual(pts_data['ex_id'], str(pts.ex_id))
        self.assertEqual(pts_data['fk_track'], str(track.ex_id))
        self.assertEqual(pts_data['fk_ums_specialization'], str(spec.ex_id))
        self.assertIs(pts_data['is_deleted'], False)

        # Serialize ProjectTeam (SoftDeleteModel + ExIdModel + native UMS Section & AcademicYear FKs)
        team_data = build_gpms_sync_serializer(ProjectTeam)(team).data
        self.assertEqual(team_data['ex_id'], str(team.ex_id))
        self.assertEqual(team_data['fk_project'], str(proj.ex_id))
        self.assertEqual(team_data['fk_branch'], str(org.ex_id))
        self.assertEqual(team_data['fk_section'], str(section.ex_id))
        self.assertEqual(team_data['fk_academic_year'], str(ay.ex_id))
        uuid.UUID(team_data['ex_id'])
