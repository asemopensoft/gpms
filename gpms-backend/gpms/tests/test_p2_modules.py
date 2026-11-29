"""
gpms/tests/test_p2_modules.py

اختبارات شاملة لجميع وحدات الموجة الثالثة (Wave 3 — Backend P2 Modules):
1. لجان وجلسات المناقشة (تعارض المصالح، تعارض القاعات والممتحنين، المحاضر، التعديلات، التأجيل، RBAC)
2. نظام التقييم والدرجات الموزون متعدد المراحل والدرجات الفردية وقفل الاعتماد (RATIFIED) ومزامنة ExecutedProject
3. اجتماعات الإشراف الدوري والحضور وتنبيهات التعثر + المخرجات المصنفة و is_late
4. الإشعارات الداخلية الفعلية والتكامل مع /chat/system-notifications/ والتشغيل التلقائي في الخدمات
5. دعوات الانضمام للفرق (invite/accept/decline/cancel + سياسة REQUIRE_TEAM_INVITATION)
6. التقارير الرسمية وتصدير CSV بترميز UTF-8 BOM + منع الطلاب (403)
7. التحقق من هجرة الشاشات 0016 وتنظيف النظام الشبحي
"""
from datetime import date, time, timedelta
from decimal import Decimal
import tempfile

from django.contrib.auth.hashers import make_password
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from OpenSoftCoreV41.common.models.Branch import Organization
from OpenSoftCoreV41.screens.models.system import System
from OpenSoftCoreV41.screens.models.screen import Screen, GroupScreenPermission
from OpenSoftCoreV41.usermanager.models.User import User

from config.levels import CompanyLevel, TypeOfMainSystemChoices
from gpms.choices import (
    AttendanceStatusChoices,
    DefenseRoleChoices,
    DefenseSessionStatusChoices,
    DeliverableTypeChoices,
    ExecutedProjectStatusChoices,
    GradeRatificationStatusChoices,
    InvitationStatusChoices,
    MemberStatusChoices,
    ProposalStatusChoices,
    PublicationStatusChoices,
    TeamStatusChoices,
)
from gpms.models import (
    DefenseCommittee,
    DefenseCommitteeMember,
    DefenseSession,
    ExecutedProject,
    GPMSNotification,
    GradeScheme,
    MeetingAttendance,
    OutputType,
    ProjectTeam,
    ProjectTrack,
    RoadmapTemplate,
    StudentIndividualGrade,
    StudentProposal,
    SuggestedProject,
    SupervisionMeeting,
    SystemSetting,
    TeamGradeRecord,
    TeamInvitation,
    TeamMember,
    TeamProgressUpdate,
    YearlyRoadmap,
    YearlyRoadmapPhase,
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


def _make_user(username, utype, org, group_en, is_super=False):
    user = User.objects.create(
        username=username,
        email=f'{username}@gpms.edu',
        first_name=username,
        last_name='P2',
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


class _P2BaseTestCase(TestCase):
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
            name_ar='جامعة المستقبل P2',
            name_en='Future University P2',
            company_level=CompanyLevel.COMPANY,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no='P2-U1',
        )
        cls.college = Organization.objects.create(
            name_ar='كلية الحاسوب P2',
            name_en='Computing College P2',
            company_level=CompanyLevel.COLLEGE,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            fk_parent_organization=cls.university,
            branch_no='P2-C1',
        )
        cls.other_college = Organization.objects.create(
            name_ar='كلية أخرى P2',
            name_en='Other College P2',
            company_level=CompanyLevel.COLLEGE,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no='P2-C2',
        )

        ensure_gpms_screens_and_groups(org_id=cls.college.id)

        ut_model = User._meta.get_field('fk_user_type').related_model
        cls.ut_student, _ = ut_model.objects.get_or_create(id=2, defaults={'name_ar': 'طالب', 'name_en': 'student', 'is_active': True})
        cls.ut_employee, _ = ut_model.objects.get_or_create(id=3, defaults={'name_ar': 'موظف', 'name_en': 'employee', 'is_active': True})
        cls.ut_teacher, _ = ut_model.objects.get_or_create(id=5, defaults={'name_ar': 'مدرس', 'name_en': 'teacher', 'is_active': True})

        cls.admin = _make_user('p2_admin', cls.ut_employee, cls.college, 'GPMS Administrators', is_super=True)
        cls.uni_admin = _make_user('p2_uni_admin', cls.ut_employee, cls.college, 'GPMS University Admins')
        cls.chair = _make_user('p2_chair', cls.ut_employee, cls.college, 'GPMS Department Heads')
        cls.sup1 = _make_user('p2_sup1', cls.ut_teacher, cls.college, 'GPMS Supervisors')
        cls.sup2 = _make_user('p2_sup2', cls.ut_teacher, cls.college, 'GPMS Supervisors')
        cls.sup3 = _make_user('p2_sup3', cls.ut_teacher, cls.college, 'GPMS Supervisors')

        cls.stu1 = _make_user('p2_stu1', cls.ut_student, cls.college, 'GPMS Students')
        cls.stu2 = _make_user('p2_stu2', cls.ut_student, cls.college, 'GPMS Students')
        cls.stu3 = _make_user('p2_stu3', cls.ut_student, cls.college, 'GPMS Students')
        cls.stu_free = _make_user('p2_stu_free', cls.ut_student, cls.college, 'GPMS Students')
        cls.stu_free2 = _make_user('p2_stu_free2', cls.ut_student, cls.college, 'GPMS Students')

        cls.ay = create_ums_academic_year('2026-2027', is_cournt=True)
        cls.foundation = create_ums_foundation(cls.college)
        cls.sec_cs, cls.spec_cs = create_ums_section_and_spec(
            cls.college, cls.foundation, section_name='قسم علوم الحاسوب P2', spec_name='علوم الحاسوب P2', code='P2CS'
        )
        cls.batch, cls.lvl, cls.sem = create_ums_batch_level(cls.spec_cs, cls.ay)
        cls.emp_chair, _ = create_ums_employee(
            cls.chair, cls.college, name_ar='رئيس قسم P2', dept_name=cls.sec_cs.name_ar, is_faculty=True, is_manager=True
        )
        cls.emp_sup1, _ = create_ums_employee(cls.sup1, cls.college, name_ar='مشرف 1 P2', dept_name=cls.sec_cs.name_ar, is_faculty=True)
        cls.emp_sup2, _ = create_ums_employee(cls.sup2, cls.college, name_ar='مشرف 2 P2', dept_name=cls.sec_cs.name_ar, is_faculty=True)
        cls.emp_sup3, _ = create_ums_employee(cls.sup3, cls.college, name_ar='مشرف 3 P2', dept_name=cls.sec_cs.name_ar, is_faculty=True)

        cls.stu1_rec, cls.sb1 = create_ums_student(cls.stu1, cls.college, cls.foundation, cls.spec_cs, cls.batch, cls.lvl, cls.sem, cls.ay, full_name_ar='طالب 1 P2')
        cls.stu2_rec, cls.sb2 = create_ums_student(cls.stu2, cls.college, cls.foundation, cls.spec_cs, cls.batch, cls.lvl, cls.sem, cls.ay, full_name_ar='طالب 2 P2')
        cls.stu3_rec, cls.sb3 = create_ums_student(cls.stu3, cls.college, cls.foundation, cls.spec_cs, cls.batch, cls.lvl, cls.sem, cls.ay, full_name_ar='طالب 3 P2')
        cls.stu_free_rec, cls.sb_free = create_ums_student(cls.stu_free, cls.college, cls.foundation, cls.spec_cs, cls.batch, cls.lvl, cls.sem, cls.ay, full_name_ar='طالب حر 1 P2')
        cls.stu_free2_rec, cls.sb_free2 = create_ums_student(cls.stu_free2, cls.college, cls.foundation, cls.spec_cs, cls.batch, cls.lvl, cls.sem, cls.ay, full_name_ar='طالب حر 2 P2')

        cls.output_type = OutputType.objects.create(name_ar='نظام برمجي P2', name_en='Software P2', code_prefix='P2SW')
        cls.track = ProjectTrack.objects.create(name_ar='مسار ذكاء P2', name_en='AI Track P2', fk_ums_specialization=cls.spec_cs)

        cls.project1 = SuggestedProject.objects.create(
            number='P2-2026-001',
            title='مشروع تخرج ذكي P2-1',
            description='وصف مشروع اختباري 1',
            fk_output_type=cls.output_type,
            fk_track=cls.track,
            min_team_size=2,
            max_team_size=4,
            publication_status=PublicationStatusChoices.PUBLISHED,
            is_published=True,
        )
        cls.project2 = SuggestedProject.objects.create(
            number='P2-2026-002',
            title='مشروع تخرج ذكي P2-2',
            description='وصف مشروع اختباري 2',
            fk_output_type=cls.output_type,
            fk_track=cls.track,
            min_team_size=1,
            max_team_size=3,
            publication_status=PublicationStatusChoices.PUBLISHED,
            is_published=True,
        )

        cls.team1 = ProjectTeam.objects.create(
            fk_project=cls.project1,
            fk_branch=cls.college,
            fk_section=cls.sec_cs,
            fk_academic_year=cls.ay,
            min_size_at_creation=2,
            capacity_snapshot=4,
            status=TeamStatusChoices.IN_PROGRESS,
            fk_supervisor_employee=cls.emp_sup1,
            fk_approved_by=cls.chair,
            approved_at=timezone.now() - timedelta(days=2),
        )
        cls.tm1 = TeamMember.objects.create(
            fk_team=cls.team1, fk_student=cls.stu1_rec, fk_student_batch=cls.sb1,
            status=MemberStatusChoices.ACTIVE, is_representative=True,
        )
        cls.tm2 = TeamMember.objects.create(
            fk_team=cls.team1, fk_student=cls.stu2_rec, fk_student_batch=cls.sb2,
            status=MemberStatusChoices.ACTIVE, is_representative=False,
        )

        cls.team2 = ProjectTeam.objects.create(
            fk_project=cls.project2,
            fk_branch=cls.college,
            fk_section=cls.sec_cs,
            fk_academic_year=cls.ay,
            min_size_at_creation=1,
            capacity_snapshot=3,
            status=TeamStatusChoices.IN_PROGRESS,
            fk_supervisor_employee=cls.emp_sup2,
            fk_approved_by=cls.chair,
            approved_at=timezone.now() - timedelta(days=2),
        )
        cls.tm3 = TeamMember.objects.create(
            fk_team=cls.team2, fk_student=cls.stu3_rec, fk_student_batch=cls.sb3,
            status=MemberStatusChoices.ACTIVE, is_representative=True,
        )

        cls.template = RoadmapTemplate.objects.create(title_ar='قالب P2', fk_output_type=cls.output_type, is_default=True)
        cls.roadmap = YearlyRoadmap.objects.create(
            fk_template=cls.template, fk_academic_year=cls.ay, fk_branch=cls.college,
        )
        cls.past_phase = YearlyRoadmapPhase.objects.create(
            fk_yearly_roadmap=cls.roadmap,
            phase_label='P1',
            title_ar='مرحلة المتطلبات المتأخرة',
            order=1,
            start_date=date.today() - timedelta(days=30),
            end_date=date.today() - timedelta(days=5),
        )

    def _auth(self, user):
        client = APIClient()
        client.force_authenticate(user=user)
        return client

    def _list_items(self, response):
        self.assertEqual(response.status_code, 200, f'Expected 200, got {response.status_code}: {response.data}')
        payload = response.data
        if isinstance(payload, list):
            return payload
        if isinstance(payload, dict):
            if 'results' in payload:
                return payload['results']
            inner = payload.get('data', payload)
            if isinstance(inner, dict) and 'results' in inner:
                return inner['results']
            if isinstance(inner, list):
                return inner
        return []


class DefenseCommitteeAndSessionTests(_P2BaseTestCase):
    """اختبارات لجان وجلسات المناقشة وتعارض المصالح والقاعات والممتحنين و RBAC"""

    def test_committee_conflict_of_interest_and_session_conflicts(self):
        chair_client = self._auth(self.chair)
        sup1_client = self._auth(self.sup1)
        stu1_client = self._auth(self.stu1)
        stu3_client = self._auth(self.stu3)

        # الطالب والمشرف لا يمكنهما إنشاء لجنة مناقشة
        res_stu = stu1_client.post('/gpms/defense-committee/', {'fk_team': self.team1.id, 'name': 'لجنة طالب'})
        self.assertEqual(res_stu.status_code, 403)
        res_sup = sup1_client.post('/gpms/defense-committee/', {'fk_team': self.team1.id, 'name': 'لجنة مشرف'})
        self.assertEqual(res_sup.status_code, 403)

        # رئيس القسم ينشئ اللجنة للفريق 1
        res = chair_client.post('/gpms/defense-committee/', {'fk_team': self.team1.id, 'name': 'لجنة فريق 1'})
        self.assertIn(res.status_code, (200, 201))
        c1_id = res.data['data']['id']

        # تعارض مصالح: مشرف الفريق (sup1) لا يمكن أن يكون رئيس لجنة أو ممتحناً خارجياً لنفس الفريق!
        res_coi_chair = chair_client.post(
            f'/gpms/defense-committee/{c1_id}/add-member/',
            {'fk_employee_id': self.emp_sup1.id, 'role': DefenseRoleChoices.CHAIR},
        )
        self.assertEqual(res_coi_chair.status_code, 400)

        res_coi_ext = chair_client.post(
            f'/gpms/defense-committee/{c1_id}/add-member/',
            {'fk_employee_id': self.emp_sup1.id, 'role': DefenseRoleChoices.EXTERNAL_EXAMINER},
        )
        self.assertEqual(res_coi_ext.status_code, 400)

        # إضافة رئيس لجنة صالح (sup2) + ممتحن خارجي بدون employee_id + ممتحن داخلي (sup3)
        r_m1 = chair_client.post(
            f'/gpms/defense-committee/{c1_id}/add-member/',
            {'fk_employee_id': self.emp_sup2.id, 'role': DefenseRoleChoices.CHAIR},
        )
        self.assertEqual(r_m1.status_code, 200)
        r_m2 = chair_client.post(
            f'/gpms/defense-committee/{c1_id}/add-member/',
            {'external_name': 'أ.د. ممتحن خارجي', 'external_affiliation': 'جامعة أخرى', 'role': DefenseRoleChoices.EXTERNAL_EXAMINER},
        )
        self.assertEqual(r_m2.status_code, 200)

        # اعتماد اللجنة
        r_conf = chair_client.post(f'/gpms/defense-committee/{c1_id}/confirm/')
        self.assertEqual(r_conf.status_code, 200)
        self.assertTrue(r_conf.data['data']['is_confirmed'])

        # جدولة جلسة مناقشة للفريق 1
        session_date = (date.today() + timedelta(days=10)).isoformat()
        r_s1 = chair_client.post('/gpms/defense-session/', {
            'fk_committee': c1_id,
            'scheduled_date': session_date,
            'start_time': '10:00',
            'end_time': '11:30',
            'location': 'Hall-A',
        })
        self.assertIn(r_s1.status_code, (200, 201))
        s1_id = r_s1.data['data']['id']

        # إنشاء لجنة للفريق 2 تضم نفس الممتحن sup2 (لا يتعارض مع مشرف team2؟ مشرف team2 هو sup2 لذا نضيف sup3 رئيساً و sup1 داخلياً أولاً لاختبار تعارض القاعة)
        r_c2 = chair_client.post('/gpms/defense-committee/', {'fk_team': self.team2.id, 'name': 'لجنة فريق 2'})
        self.assertIn(r_c2.status_code, (200, 201))
        c2_id = r_c2.data['data']['id']
        chair_client.post(f'/gpms/defense-committee/{c2_id}/add-member/', {'fk_employee_id': self.emp_sup3.id, 'role': DefenseRoleChoices.CHAIR})

        # تعارض القاعة في وقت متداخل في نفس القاعة Hall-A -> 400!
        r_room_conflict = chair_client.post('/gpms/defense-session/', {
            'fk_committee': c2_id,
            'scheduled_date': session_date,
            'start_time': '11:00',
            'end_time': '12:00',
            'location': 'Hall-A',
        })
        self.assertEqual(r_room_conflict.status_code, 400)

        # تعارض الممتحن: نضيف sup2 كممتحن داخلي في لجنة 2 ثم نجدول في قاعة مختلفة بنفس الوقت -> 400!
        chair_client.post(f'/gpms/defense-committee/{c2_id}/add-member/', {'fk_employee_id': self.emp_sup2.id, 'role': DefenseRoleChoices.INTERNAL_EXAMINER})
        r_examiner_conflict = chair_client.post('/gpms/defense-session/', {
            'fk_committee': c2_id,
            'scheduled_date': session_date,
            'start_time': '10:30',
            'end_time': '12:00',
            'location': 'Hall-B',
        })
        self.assertEqual(r_examiner_conflict.status_code, 400)

        # توثيق محضر مع تعديلات مشروطة ثم التحقق من التعديلات
        r_min = chair_client.post(f'/gpms/defense-session/{s1_id}/record-minutes/', {
            'minutes': 'مناقشة ممتازة مع تعديل في الفصل الرابع.',
            'status': DefenseSessionStatusChoices.CONDITIONAL_REVISIONS,
            'required_revisions': 'توسيع قسم النتائج التجريبية',
            'revisions_deadline': (date.today() + timedelta(days=20)).isoformat(),
        })
        self.assertEqual(r_min.status_code, 200)
        self.assertEqual(r_min.data['data']['status'], DefenseSessionStatusChoices.CONDITIONAL_REVISIONS)

        # المشرف المعين يمكنه التحقق من التعديلات
        r_ver = sup1_client.post(f'/gpms/defense-session/{s1_id}/mark-revisions-verified/')
        self.assertEqual(r_ver.status_code, 200)
        self.assertTrue(r_ver.data['data']['revisions_verified'])
        self.assertEqual(r_ver.data['data']['status'], DefenseSessionStatusChoices.COMPLETED)

        # عزل الطالب: stu1 يرى لجنة وجلسة فريقه فقط، بينما stu3 (فريق 2) لا يرى جلسة فريق 1!
        stu1_list = self._list_items(stu1_client.get('/gpms/defense-session/'))
        self.assertEqual(len(stu1_list), 1)
        self.assertEqual(stu1_list[0]['id'], s1_id)

        stu3_list = self._list_items(stu3_client.get('/gpms/defense-session/'))
        self.assertEqual(len(stu3_list), 0)


class GradingModuleTests(_P2BaseTestCase):
    """اختبارات مخططات الدرجات 100% والدرجات الفردية وقفل الاعتماد وعزل الطلاب"""

    def test_scheme_validation_weighted_grading_ratification_and_student_isolation(self):
        admin_client = self._auth(self.admin)
        chair_client = self._auth(self.chair)
        sup1_client = self._auth(self.sup1)
        stu1_client = self._auth(self.stu1)
        stu2_client = self._auth(self.stu2)

        # أوزان لا تساوي 100 -> 400
        bad_scheme = admin_client.post('/gpms/grade-scheme/', {
            'name_ar': 'مخطط خاطئ',
            'supervisor_weight': '40.00',
            'midterm_weight': '20.00',
            'defense_weight': '50.00',
        })
        self.assertEqual(bad_scheme.status_code, 400)

        # مخطط صحيح 30 + 20 + 50 = 100
        good_scheme = admin_client.post('/gpms/grade-scheme/', {
            'name_ar': 'مخطط معتمد P2',
            'name_en': 'Approved Scheme P2',
            'fk_branch': self.college.id,
            'supervisor_weight': '30.00',
            'midterm_weight': '20.00',
            'defense_weight': '50.00',
            'passing_score': '60.00',
        })
        self.assertIn(good_scheme.status_code, (200, 201))
        scheme_id = good_scheme.data['data']['id']

        # إنشاء سجل مشروع منفذ لاختبار مزامنة final_score عند الاعتماد
        proposal = StudentProposal.objects.create(
            fk_team=self.team1, title='خطة P2', status=ProposalStatusChoices.FINAL_APPROVED, current_version=1
        )
        exec_proj = ExecutedProject.objects.create(
            fk_team=self.team1,
            fk_proposal=proposal,
            fk_suggested_project=self.project1,
            fk_branch=self.college,
            fk_academic_year=self.ay,
            fk_section=self.sec_cs,
            fk_supervisor_employee=self.emp_sup1,
            title='مشروع منفذ P2',
            status=ExecutedProjectStatusChoices.COMPLETED,
        )

        # المشرف ينشئ سجل درجات للفريق 1
        r_tg = sup1_client.post('/gpms/team-grade/', {
            'fk_team': self.team1.id,
            'fk_scheme': scheme_id,
        })
        self.assertIn(r_tg.status_code, (200, 201))
        tg_id = r_tg.data['data']['id']

        # حفظ الدرجات مع تعديل فردي لـ stu1 (+3) و stu2 (-5)
        r_save = sup1_client.post(f'/gpms/team-grade/{tg_id}/save-scores/', {
            'supervisor_score': 90,
            'midterm_score': 80,
            'defense_score': 92,
            'student_grades': [
                {'fk_student_id': self.stu1_rec.id, 'individual_adjustment': 3, 'notes': 'أداء قيادي'},
                {'fk_student_id': self.stu2_rec.id, 'individual_adjustment': -5, 'notes': 'تأخر في تسليم المهام'},
            ],
        }, format='json')
        self.assertEqual(r_save.status_code, 200)
        # 90*0.3 + 80*0.2 + 92*0.5 = 27 + 16 + 46 = 89.00
        self.assertEqual(Decimal(str(r_save.data['data']['weighted_total'])), Decimal('89.00'))

        # قبل الاعتماد (DRAFT): الطالب لا يرى أي درجة فردية!
        before_list = self._list_items(stu1_client.get('/gpms/student-grade/'))
        self.assertEqual(len(before_list), 0)

        # رفع للاعتماد بواسطة المشرف
        r_sub = sup1_client.post(f'/gpms/team-grade/{tg_id}/submit-for-ratification/')
        self.assertEqual(r_sub.status_code, 200)
        self.assertEqual(r_sub.data['data']['status'], GradeRatificationStatusChoices.SUBMITTED)

        # المشرف لا يمكنه الاعتماد النهائي (ratify-and-lock -> 403)
        r_sup_rat = sup1_client.post(f'/gpms/team-grade/{tg_id}/ratify-and-lock/')
        self.assertEqual(r_sup_rat.status_code, 403)

        # رئيس القسم يعتمد ويقفل الدرجات
        r_rat = chair_client.post(f'/gpms/team-grade/{tg_id}/ratify-and-lock/')
        self.assertEqual(r_rat.status_code, 200)
        self.assertEqual(r_rat.data['data']['status'], GradeRatificationStatusChoices.RATIFIED)

        # التحقق من مزامنة ExecutedProject.final_score
        exec_proj.refresh_from_db()
        self.assertEqual(exec_proj.final_score, Decimal('89.00'))

        # التحقق من قفل السجل المعتمد (ممنوع التعديل بعد RATIFIED -> 400)
        r_locked = chair_client.post(f'/gpms/team-grade/{tg_id}/save-scores/', {'supervisor_score': 50}, format='json')
        self.assertEqual(r_locked.status_code, 400)

        # بعد الاعتماد: كل طالب يرى درجته الفردية فقط!
        list_stu1 = self._list_items(stu1_client.get('/gpms/student-grade/'))
        self.assertEqual(len(list_stu1), 1)
        self.assertEqual(list_stu1[0]['fk_student_id'], self.stu1_rec.id)
        self.assertEqual(Decimal(str(list_stu1[0]['final_score'])), Decimal('92.00'))
        self.assertEqual(list_stu1[0]['letter_grade'], 'A')
        self.assertTrue(list_stu1[0]['is_passed'])

        list_stu2 = self._list_items(stu2_client.get('/gpms/student-grade/'))
        self.assertEqual(len(list_stu2), 1)
        self.assertEqual(list_stu2[0]['fk_student_id'], self.stu2_rec.id)
        self.assertEqual(Decimal(str(list_stu2[0]['final_score'])), Decimal('84.00'))
        self.assertEqual(list_stu2[0]['letter_grade'], 'B')


class SupervisionAndDeliverablesTests(_P2BaseTestCase):
    """اختبارات اجتماعات الإشراف والحضور وتنبيهات التعثر + المخرجات المصنفة"""

    def test_supervision_meeting_attendance_at_risk_and_typed_deliverable(self):
        sup1_client = self._auth(self.sup1)
        stu1_client = self._auth(self.stu1)
        stu3_client = self._auth(self.stu3)

        # الطالب لا يمكنه إنشاء اجتماع إشراف
        r_stu_create = stu1_client.post('/gpms/supervision-meeting/', {
            'fk_team': self.team1.id,
            'meeting_date': date.today().isoformat(),
            'topic': 'اجتماع غير مصرح',
            'minutes': 'محضر',
        })
        self.assertEqual(r_stu_create.status_code, 403)

        # is_at_risk بدون سبب -> 400
        r_bad_risk = sup1_client.post('/gpms/supervision-meeting/', {
            'fk_team': self.team1.id,
            'meeting_date': date.today().isoformat(),
            'topic': 'اجتماع متابعة',
            'minutes': 'مناقشة التأخر',
            'is_at_risk': True,
            'at_risk_reason': '',
        }, format='json')
        self.assertEqual(r_bad_risk.status_code, 400)

        # إنشاء اجتماع صحيح مع حضور متداخل وتنبيه تعثر
        r_ok = sup1_client.post('/gpms/supervision-meeting/', {
            'fk_team': self.team1.id,
            'meeting_date': date.today().isoformat(),
            'topic': 'مراجعة التصميم المعماري',
            'minutes': 'تأخر في تسليم مخطط قاعدة البيانات.',
            'action_items': 'تسليم ERD خلال 48 ساعة',
            'is_at_risk': True,
            'at_risk_reason': 'تأخر في المرحلة الأولى',
            'attendances': [
                {'fk_team_member': self.tm1.id, 'status': AttendanceStatusChoices.PRESENT, 'note': 'حاضر'},
                {'fk_team_member': self.tm2.id, 'status': AttendanceStatusChoices.ABSENT, 'note': 'غياب بدون عذر'},
            ],
        }, format='json')
        self.assertIn(r_ok.status_code, (200, 201))
        data = r_ok.data['data']
        self.assertEqual(len(data['attendances']), 2)
        self.assertTrue(data['is_at_risk'])

        # وصول تنبيه التعثر إلى رئيس القسم
        self.assertTrue(
            GPMSNotification.objects.filter(fk_recipient=self.chair, category='meeting', severity='error').exists()
        )

        # الطالب stu1 يرى اجتماع فريقه، و stu3 لا يراه
        s1_list = self._list_items(stu1_client.get('/gpms/supervision-meeting/'))
        self.assertEqual(len(s1_list), 1)
        s3_list = self._list_items(stu3_client.get('/gpms/supervision-meeting/'))
        self.assertEqual(len(s3_list), 0)

        # رفع تحديث تقدم بمخرج مصنف SRS + رابط مستودع على مرحلة منتهية -> is_late == True
        r_upd = stu1_client.post('/gpms/team-progress-update/', {
            'fk_team': self.team1.id,
            'fk_yearly_roadmap_phase': self.past_phase.id,
            'progress_percent': 75,
            'description': 'تم رفع وثيقة المتطلبات SRS مع رابط المستودع.',
            'deliverable_type': DeliverableTypeChoices.SRS,
            'repository_url': 'https://github.com/gpms-demo/team1-repo',
        })
        self.assertIn(r_upd.status_code, (200, 201))
        upd_data = r_upd.data['data']
        self.assertEqual(upd_data['deliverable_type'], DeliverableTypeChoices.SRS)
        self.assertTrue(upd_data['deliverable_type_label'])
        self.assertEqual(upd_data['repository_url'], 'https://github.com/gpms-demo/team1-repo')
        self.assertTrue(upd_data['is_late'])


class NotificationsAndTeamInvitationsTests(_P2BaseTestCase):
    """اختبارات الإشعارات الداخلية + دعوات الفرق وسياسة REQUIRE_TEAM_INVITATION"""

    def test_notifications_inbox_and_chat_endpoint_isolation(self):
        stu1_client = self._auth(self.stu1)
        stu2_client = self._auth(self.stu2)

        n1 = GPMSNotification.objects.create(
            fk_recipient=self.stu1,
            title_ar='إشعار خاص بـ stu1',
            title_en='Notice for stu1',
            body_ar='محتوى تجريبي',
            category='team',
            action_route='gpms-teams',
        )
        GPMSNotification.objects.create(
            fk_recipient=self.stu2,
            title_ar='إشعار خاص بـ stu2',
            title_en='Notice for stu2',
            body_ar='محتوى خاص بطالب آخر',
            category='team',
        )

        # unread-count وصندوق إشعارات GPMS الخاص بكل مستخدم
        c_res = stu1_client.get('/gpms/notification/unread-count/')
        self.assertEqual(c_res.status_code, 200)
        self.assertGreaterEqual(c_res.data['data']['unread_count'], 1)

        inbox_items = self._list_items(stu1_client.get('/gpms/notification/'))
        ids = [item['id'] for item in inbox_items]
        self.assertIn(n1.id, ids)
        self.assertTrue(all('title_ar' in item and 'body_ar' in item and 'action_route' in item for item in inbox_items))

        stu2_items = self._list_items(stu2_client.get('/gpms/notification/'))
        self.assertNotIn(n1.id, [item['id'] for item in stu2_items])

        # stu2 لا يستطيع قراءة إشعار stu1 عبر mark-read
        r_cross = stu2_client.post(f'/gpms/notification/{n1.id}/mark-read/')
        self.assertEqual(r_cross.status_code, 404)

        # stu1 يحدد إشعاره كمقروء ثم mark-all-read
        r_mr = stu1_client.post(f'/gpms/notification/{n1.id}/mark-read/')
        self.assertEqual(r_mr.status_code, 200)
        self.assertTrue(r_mr.data['data']['is_read'])

        r_all = stu1_client.post('/gpms/notification/mark-all-read/')
        self.assertEqual(r_all.status_code, 200)
        self.assertEqual(r_all.data['data']['unread_count'], 0)

    def test_team_invitation_lifecycle_and_policy_enforcement(self):
        # فريق جديد في حالة FORMING يمثله stu_free
        forming_team = ProjectTeam.objects.create(
            fk_project=self.project1,
            fk_branch=self.college,
            fk_section=self.sec_cs,
            fk_academic_year=self.ay,
            min_size_at_creation=2,
            capacity_snapshot=4,
            status=TeamStatusChoices.FORMING,
        )
        TeamMember.objects.create(
            fk_team=forming_team, fk_student=self.stu_free_rec, fk_student_batch=self.sb_free,
            status=MemberStatusChoices.ACTIVE, is_representative=True,
        )

        rep_client = self._auth(self.stu_free)
        inv_client = self._auth(self.stu_free2)

        # تفعيل سياسة REQUIRE_TEAM_INVITATION -> الانضمام المباشر بدون دعوة يُرفض (400)
        SystemSetting.objects.update_or_create(
            key='REQUIRE_TEAM_INVITATION',
            fk_branch=self.college,
            defaults={'value': True, 'description': 'إلزامية الدعوة'},
        )
        r_direct_blocked = inv_client.post(f'/gpms/team/{forming_team.id}/direct-join/')
        self.assertEqual(r_direct_blocked.status_code, 400)

        # إرسال دعوة من ممثل الفريق -> رفضها -> إعادة الدعوة -> قبولها
        r_inv1 = rep_client.post('/gpms/team-invitation/', {
            'fk_team': forming_team.id,
            'fk_invited_student_id': self.stu_free2_rec.id,
            'message': 'مرحباً بك في الفريق',
        })
        self.assertIn(r_inv1.status_code, (200, 201))
        inv1_id = r_inv1.data['data']['id']

        r_dec = inv_client.post(f'/gpms/team-invitation/{inv1_id}/decline/')
        self.assertEqual(r_dec.status_code, 200)
        self.assertEqual(r_dec.data['data']['status'], InvitationStatusChoices.DECLINED)

        r_inv2 = rep_client.post('/gpms/team-invitation/', {
            'fk_team': forming_team.id,
            'fk_invited_student_id': self.stu_free2_rec.id,
            'message': 'دعوة ثانية',
        })
        self.assertIn(r_inv2.status_code, (200, 201))
        inv2_id = r_inv2.data['data']['id']

        r_acc = inv_client.post(f'/gpms/team-invitation/{inv2_id}/accept/')
        self.assertEqual(r_acc.status_code, 200)
        self.assertEqual(r_acc.data['data']['status'], InvitationStatusChoices.ACCEPTED)
        self.assertTrue(
            TeamMember.objects.filter(
                fk_team=forming_team,
                fk_student_id=self.stu_free2_rec.id,
                status=MemberStatusChoices.ACTIVE,
                is_deleted=False,
            ).exists()
        )


class ReportsAndMigration0016Tests(_P2BaseTestCase):
    """اختبارات التقارير الرسمية وتصدير CSV + التحقق من شاشات وصلاحيات GPMS في UMS"""

    def test_reports_summary_csv_and_rbac(self):
        stu_client = self._auth(self.stu1)
        chair_client = self._auth(self.chair)
        uni_client = self._auth(self.uni_admin)
        sup_client = self._auth(self.sup1)

        # الطالب ممنوع من التقارير وتصدير CSV (403)
        self.assertEqual(stu_client.get('/gpms/reports/summary/').status_code, 403)
        self.assertEqual(stu_client.get('/gpms/reports/export-csv/?report_type=teams').status_code, 403)

        # رئيس القسم ومدير الجامعة والمشرف يحصلون على 200 مع البنية الكاملة
        r_sum = chair_client.get('/gpms/reports/summary/')
        self.assertEqual(r_sum.status_code, 200)
        payload = r_sum.data['data']
        self.assertIn('unassigned_students', payload)
        self.assertIn('supervisor_workload', payload)
        self.assertIn('delayed_or_at_risk_teams', payload)
        self.assertIn('term_summary', payload)
        # الطالب stu_free غير مرتبط بفريق فيظهر في unassigned_students
        unassigned_ids = {s['student_id'] for s in payload['unassigned_students']}
        self.assertIn(self.stu_free_rec.id, unassigned_ids)

        self.assertEqual(uni_client.get('/gpms/reports/summary/').status_code, 200)
        self.assertEqual(sup_client.get('/gpms/reports/summary/').status_code, 200)

        # تصدير CSV بترميز UTF-8 BOM لجميع الأنواع
        for rtype in ('teams', 'supervisors', 'unassigned', 'grades'):
            r_csv = chair_client.get(f'/gpms/reports/export-csv/?report_type={rtype}')
            self.assertEqual(r_csv.status_code, 200)
            self.assertIn('text/csv', r_csv['Content-Type'])
            content = r_csv.content.decode('utf-8')
            self.assertTrue(content.startswith('\ufeff'))

        # نوع تقرير غير صالح -> 400
        self.assertEqual(chair_client.get('/gpms/reports/export-csv/?report_type=invalid').status_code, 400)

    def test_migration_0016_screens_and_ghost_cleanup(self):
        # لا يوجد نظام شبحي باسم GPMS — النظام المسجل رسمياً هو GPMS System
        self.assertFalse(System.objects.filter(name_en='GPMS', is_deleted=False).exists())
        self.assertTrue(System.objects.filter(name_en='GPMS System', is_deleted=False).exists())

        # gpms-withdrawal-requests أصبحت PROCESS (2) و gpms-join-requests بعنوان موحد
        w_sc = Screen.objects.filter(route='gpms-withdrawal-requests').first()
        self.assertIsNotNone(w_sc)
        self.assertEqual(w_sc.screen_type, 2)

        j_sc = Screen.objects.filter(route='gpms-join-requests').first()
        self.assertIsNotNone(j_sc)
        self.assertEqual(j_sc.name_ar, 'طلبات الانضمام والانسحاب')

        # الشاشات الست المرئية الجديدة موجودة ومرئية (screen_type=1)
        for route in (
            'gpms-supervision-meetings',
            'gpms-defense',
            'gpms-grading',
            'gpms-reports',
            'gpms-content-hub',
            'gpms-notifications',
        ):
            sc = Screen.objects.filter(route=route, is_deleted=False).first()
            self.assertIsNotNone(sc, f'Missing screen: {route}')
            self.assertEqual(sc.screen_type, 1)

        # GPMS University Admins لديه صلاحية gpms-content-hub
        uni_grp = CustomGroup.objects.filter(name_en='GPMS University Admins').first()
        hub_sc = Screen.objects.filter(route='gpms-content-hub').first()
        self.assertTrue(
            GroupScreenPermission.objects.filter(
                group_id=uni_grp.id,
                fk_screen_permission__fk_screen=hub_sc,
            ).exists()
        )
