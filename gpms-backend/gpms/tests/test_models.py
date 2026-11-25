"""
gpms/tests/test_models.py
اختبارات الموديلات الأساسية
"""
from django.test import TestCase
from django.core.exceptions import ValidationError
from gpms.models import (
    OutputType, ProjectTrack, DifficultyLevel,
    SuggestedProject, ProjectTeam, TeamMember,
    StudentProposal, ProposalVersion, CriteriaSet, SelectionCriterion
)
from gpms.choices import TeamStatusChoices, MemberStatusChoices, ProposalStatusChoices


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


def create_team(project=None, branch_id=1, year_id=1):
    if not project:
        project = create_suggested_project()
    return ProjectTeam.objects.create(
        fk_project=project,
        fk_branch_id=branch_id,
        fk_academic_year_id=year_id,
        min_size_at_creation=project.min_team_size,
        capacity_snapshot=project.max_team_size,
        status=TeamStatusChoices.FORMING,
    )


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
        team = create_team()
        TeamMember.objects.create(
            fk_team=team,
            fk_student_id=1,
            fk_student_batch_id=1,
            status=MemberStatusChoices.ACTIVE,
        )
        TeamMember.objects.create(
            fk_team=team,
            fk_student_id=2,
            fk_student_batch_id=2,
            status=MemberStatusChoices.ACTIVE,
        )
        self.assertEqual(team.active_members_count, 2)

    def test_team_is_full(self):
        project = create_suggested_project(min_size=1, max_size=2)
        team = create_team(project=project)
        for i in range(2):
            TeamMember.objects.create(
                fk_team=team,
                fk_student_id=i + 1,
                fk_student_batch_id=i + 1,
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

