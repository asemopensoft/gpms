"""
gpms/tests/test_models.py
اختبارات الموديلات الأساسية
"""
from django.contrib.auth.hashers import make_password
from django.test import TestCase
from django.core.exceptions import ValidationError
from OpenSoftCoreV41.common.models.Branch import Organization
from OpenSoftCoreV41.usermanager.models.User import User
from config.levels import CompanyLevel, TypeOfMainSystemChoices
from gpms.models import (
    OutputType, ProjectTrack, DifficultyLevel,
    SuggestedProject, ProjectTeam, TeamMember,
    StudentProposal, ProposalVersion, CriteriaSet, SelectionCriterion
)
from gpms.choices import TeamStatusChoices, MemberStatusChoices, ProposalStatusChoices
from gpms.tests.ums_fixtures import (
    create_ums_academic_year,
    create_ums_batch_level,
    create_ums_foundation,
    create_ums_section_and_spec,
    create_ums_student,
)

_PW = make_password('Test@123456')


def _create_test_org():
    org = Organization.objects.filter(branch_no='TM-01').first()
    if not org:
        org = Organization.objects.create(
            name_ar='كلية الاختبار',
            name_en='Test College',
            company_level=CompanyLevel.COLLEGE,
            type_of_main_system=TypeOfMainSystemChoices.UNIVERSITY,
            branch_no='TM-01',
        )
    return org


def create_output_type(name='تطبيق جوال', prefix='APP'):
    return OutputType.objects.create(
        name_ar=name, name_en='Mobile App', code_prefix=prefix
    )


def create_project_track(name='تطوير البرمجيات'):
    return ProjectTrack.objects.create(
        name_ar=name, name_en='Software Development'
    )


def create_suggested_project(output_type=None, track=None, min_size=2, max_size=5):
    if not output_type:
        output_type = create_output_type()
    if not track:
        track = create_project_track()
    return SuggestedProject.objects.create(
        number='P-001',
        title='مشروع اختبار',
        fk_output_type=output_type,
        fk_track=track,
        description='وصف المشروع',
        problem='المشكلة',
        min_team_size=min_size,
        max_team_size=max_size,
    )


def create_team(project=None, org=None, ay=None):
    if not project:
        project = create_suggested_project()
    org = org or _create_test_org()
    ay = ay or create_ums_academic_year('2026-2027', is_cournt=True)
    return ProjectTeam.objects.create(
        fk_project=project,
        fk_branch=org,
        fk_academic_year=ay,
        min_size_at_creation=project.min_team_size,
        capacity_snapshot=project.max_team_size,
        status=TeamStatusChoices.FORMING,
    )


def _create_test_student(idx, org, foundation, spec, batch, lvl, sem, ay):
    ut_model = User._meta.get_field('fk_user_type').related_model
    ut_stu, _ = ut_model.objects.get_or_create(id=2, defaults={'name_ar': 'طالب', 'name_en': 'student', 'is_active': True})
    u = User.objects.create(
        username=f'tm_stu_{idx}',
        email=f'tm_stu_{idx}@gpms.test',
        password=_PW,
        fk_organization=org,
        fk_user_type=ut_stu,
        is_active=True,
        is_approved=True,
    )
    return create_ums_student(u, org, foundation, spec, batch, lvl, sem, ay)


class OutputTypeModelTest(TestCase):
    databases = '__all__'

    def test_create_output_type(self):
        ot = create_output_type()
        self.assertEqual(ot.name_ar, 'تطبيق جوال')
        self.assertEqual(ot.code_prefix, 'APP')
        self.assertFalse(ot.is_deleted)

    def test_str_representation(self):
        ot = create_output_type('موقع ويب')
        self.assertEqual(str(ot), 'موقع ويب')


class SuggestedProjectModelTest(TestCase):
    databases = '__all__'

    def test_create_project(self):
        project = create_suggested_project()
        self.assertEqual(project.number, 'P-001')
        self.assertFalse(project.is_published)
        self.assertEqual(project.min_team_size, 2)

    def test_min_max_validation(self):
        project = create_suggested_project(min_size=5, max_size=2)
        with self.assertRaises(ValidationError):
            project.clean()

    def test_str_representation(self):
        project = create_suggested_project()
        self.assertIn('P-001', str(project))


class ProjectTeamModelTest(TestCase):
    databases = '__all__'

    def test_create_team(self):
        team = create_team()
        self.assertEqual(team.status, TeamStatusChoices.FORMING)
        self.assertEqual(team.active_members_count, 0)
        self.assertFalse(team.is_full)

    def test_active_members_count(self):
        org = _create_test_org()
        ay = create_ums_academic_year('2026-2027', is_cournt=True)
        foundation = create_ums_foundation(org)
        _sec, spec = create_ums_section_and_spec(org, foundation)
        batch, lvl, sem = create_ums_batch_level(spec, ay)
        stu1, sb1 = _create_test_student(1, org, foundation, spec, batch, lvl, sem, ay)
        stu2, sb2 = _create_test_student(2, org, foundation, spec, batch, lvl, sem, ay)
        team = create_team(org=org, ay=ay)
        TeamMember.objects.create(
            fk_team=team,
            fk_student=stu1,
            fk_student_batch=sb1,
            status=MemberStatusChoices.ACTIVE,
        )
        TeamMember.objects.create(
            fk_team=team,
            fk_student=stu2,
            fk_student_batch=sb2,
            status=MemberStatusChoices.ACTIVE,
        )
        self.assertEqual(team.active_members_count, 2)

    def test_team_is_full(self):
        org = _create_test_org()
        ay = create_ums_academic_year('2026-2027', is_cournt=True)
        foundation = create_ums_foundation(org)
        _sec, spec = create_ums_section_and_spec(org, foundation)
        batch, lvl, sem = create_ums_batch_level(spec, ay)
        project = create_suggested_project(min_size=1, max_size=2)
        team = create_team(project=project, org=org, ay=ay)
        for i in range(2):
            stu, sb = _create_test_student(10 + i, org, foundation, spec, batch, lvl, sem, ay)
            TeamMember.objects.create(
                fk_team=team,
                fk_student=stu,
                fk_student_batch=sb,
                status=MemberStatusChoices.ACTIVE,
            )
        self.assertTrue(team.is_full)


class CriteriaSetModelTest(TestCase):
    databases = '__all__'

    def test_weight_validation_on_publish(self):
        """يجب أن يرفض النشر إذا مجموع الأوزان ≠ 100"""
        ot = create_output_type()
        criteria_set = CriteriaSet.objects.create(
            name_ar='معايير التقييم',
            fk_output_type=ot,
        )
        SelectionCriterion.objects.create(
            fk_set=criteria_set,
            name_ar='جودة الكود',
            weight=60,
        )
        SelectionCriterion.objects.create(
            fk_set=criteria_set,
            name_ar='التوثيق',
            weight=30,  # المجموع 90 ≠ 100
        )
        criteria_set.is_published = True
        with self.assertRaises(ValidationError):
            criteria_set.clean()

    def test_valid_weights_allow_publish(self):
        ot = create_output_type()
        criteria_set = CriteriaSet.objects.create(name_ar='معايير كاملة', fk_output_type=ot)
        SelectionCriterion.objects.create(fk_set=criteria_set, name_ar='جودة', weight=60)
        SelectionCriterion.objects.create(fk_set=criteria_set, name_ar='توثيق', weight=40)
        criteria_set.is_published = True
        criteria_set.clean()  # يجب ألا يرفع استثناء
        criteria_set.save()
        self.assertTrue(criteria_set.is_published)

