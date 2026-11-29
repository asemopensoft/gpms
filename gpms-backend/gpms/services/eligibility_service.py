"""
gpms/services/eligibility_service.py
خدمة التحقق من الأهلية الأكاديمية للطالب والمشروع والفريق (EligibilityService)
تتعامل مباشرةً مع موديلات UMS (`student_affairs.Student`, `student_affairs.StudentBatch`) عبر Django ORM
وتطبق القواعد المعتمدة BR06–BR12 و WF06.
"""
from typing import Any, Dict, Optional, Union
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException
from student_affairs.models.Student import Student
from student_affairs.models.StudentBatch import StudentBatch
from system_management.choices.choices import StudentStatusChoice
from system_management.models.Specialization import Specialization

from gpms.choices import MemberStatusChoices, PublicationStatusChoices
from gpms.models import ProjectTeam, ProjectTrackSpecialization, SuggestedProject, TeamMember
from .settings_service import SettingsService


ALLOWED_STUDENT_STATUSES = {
    StudentStatusChoice.ACTIVE,
    StudentStatusChoice.UNDER_REVIEW,
}


class EligibilityService:
    """التحقق الصارم من أهلية الطالب الأكاديمية للانضمام أو تكوين فرق المشاريع"""

    @staticmethod
    def _student_batch_qs():
        return StudentBatch.objects.select_related(
            'fk_student__fk_user__fk_organization',
            'fk_student__fk_coordinations_specialization__fk_section',
            'fk_student__fk_enrollment_year',
            'fk_batch__fk_specialization__fk_section',
            'fk_current_level',
            'fk_academic_year',
            'fk_branch',
        ).filter(is_deleted=False)

    @classmethod
    def get_current_student_batch(cls, student_or_user) -> Optional[StudentBatch]:
        """
        استرجاع سجل القيد الحالي للطالب (`student_affairs.StudentBatch`) من UMS مباشرةً عبر ORM.
        يقبل: `StudentBatch` أو `Student` أو `User` أو `int` (`Student.id`).
        """
        if student_or_user is None:
            return None
        if isinstance(student_or_user, StudentBatch):
            return student_or_user
        if isinstance(student_or_user, Student):
            return (
                cls._student_batch_qs()
                .filter(fk_student_id=student_or_user.id)
                .order_by('-is_current', '-id')
                .first()
            )
        if isinstance(student_or_user, int):
            return (
                cls._student_batch_qs()
                .filter(fk_student_id=student_or_user)
                .order_by('-is_current', '-id')
                .first()
            )
        # User object
        if not getattr(student_or_user, 'is_authenticated', False):
            return None
        uid = getattr(student_or_user, 'id', None)
        if not uid:
            return None
        return (
            cls._student_batch_qs()
            .filter(fk_student__fk_user_id=uid, fk_student__is_deleted=False)
            .order_by('-is_current', '-id')
            .first()
        )

    @staticmethod
    def get_specialization(student_batch: StudentBatch) -> Optional[Specialization]:
        batch = getattr(student_batch, 'fk_batch', None)
        spec = getattr(batch, 'fk_specialization', None) if batch else None
        if spec is None:
            stu = getattr(student_batch, 'fk_student', None)
            spec = getattr(stu, 'fk_coordinations_specialization', None) if stu else None
        return spec

    @classmethod
    def get_section_id(cls, student_batch: StudentBatch) -> Optional[int]:
        spec = cls.get_specialization(student_batch)
        return spec.fk_section_id if spec else None

    @staticmethod
    def get_branch_id(student_batch: StudentBatch) -> Optional[int]:
        if student_batch.fk_branch_id:
            return student_batch.fk_branch_id
        stu = getattr(student_batch, 'fk_student', None)
        u = getattr(stu, 'fk_user', None) if stu else None
        return getattr(u, 'fk_organization_id', None) if u else None

    @staticmethod
    def get_level_number(student_batch: StudentBatch) -> Optional[int]:
        lvl = getattr(student_batch, 'fk_current_level', None)
        if lvl and getattr(lvl, 'level', None) is not None:
            return int(lvl.level)
        return None

    @staticmethod
    def is_eligible_status(student_batch: StudentBatch) -> bool:
        return student_batch.student_status in ALLOWED_STUDENT_STATUSES

    @staticmethod
    def status_label(student_batch: StudentBatch) -> str:
        try:
            return str(StudentStatusChoice(student_batch.student_status).label)
        except ValueError:
            return 'غير معروف'

    @classmethod
    def require_eligible_student(cls, user_or_student_id) -> StudentBatch:
        """
        استرجاع قيد الطالب الحالي (`StudentBatch`) من UMS والتحقق من حالته الدراسية (BR10 / WF06).
        يرفض العملية فوراً إذا لم يكن المستخدم طالباً مسجلاً أو كانت حالته الدراسية موقوفة/منسحبة/مفصولة.
        """
        sb = cls.get_current_student_batch(user_or_student_id)
        if not sb or not sb.fk_student_id:
            raise ValidationException(
                'لم يتم العثور على سجل أكاديمي صالح للطالب في نظام الجامعات (UMS).'
            )
        if not cls.is_eligible_status(sb):
            raise ValidationException(
                f'حالة الطالب الأكاديمية الحالية ({cls.status_label(sb)}) غير مؤهلة للمشاركة في مشاريع التخرج.'
            )
        return sb

    @classmethod
    def check_no_active_membership(cls, student_id: int, exclude_team_id: Optional[int] = None, lock: bool = False):
        """التحقق من قاعدة BR12: للطالب عضوية نشطة واحدة فقط في النظام كله منذ لحظة انضمامه."""
        qs = TeamMember.objects.filter(
            fk_student_id=student_id,
            status=MemberStatusChoices.ACTIVE,
            is_deleted=False,
        )
        if lock:
            qs = qs.select_for_update()
        if exclude_team_id:
            qs = qs.exclude(fk_team_id=exclude_team_id)

        existing = qs.first()
        if existing:
            raise ValidationException(
                f'الطالب لديه عضوية نشطة بالفعل في فريق آخر (فريق #{existing.fk_team_id}). '
                f'لا يُسمح بأكثر من عضوية نشطة واحدة.'
            )

    @classmethod
    def check_project_eligibility(
        cls,
        student_batch: Union[StudentBatch, Student],
        project: SuggestedProject,
    ) -> Dict[str, Any]:
        """
        التحقق من أهلية الطالب لمشروع مقترح محدد (BR06, BR07, BR08):
        1. أن يكون المشروع منشوراً (PUBLISHED).
        2. مطابقة الجامعة/الفرع إن لم يكن متاحاً لجميع الجامعات.
        3. مطابقة التخصص الأكاديمي إن لم يكن متاحاً لجميع التخصصات.
        4. مطابقة المستوى الدراسي إن لم يكن متاحاً لجميع المستويات.
        """
        sb = cls.get_current_student_batch(student_batch)
        if not sb:
            raise ValidationException('لم يتم العثور على سجل قيد أكاديمي للطالب.')

        if not cls.is_eligible_status(sb):
            raise ValidationException(
                f'الطالب غير مؤهل بسبب حالته الدراسية ({cls.status_label(sb)}).'
            )

        if project.publication_status != PublicationStatusChoices.PUBLISHED or not project.is_published:
            raise ValidationException('هذا المشروع غير منشور حالياً لتشكيل الفرق.')

        branch_id = cls.get_branch_id(sb)
        spec = cls.get_specialization(sb)
        spec_id = spec.id if spec else None
        spec_name = spec.name_ar if spec else ''
        section_id = spec.fk_section_id if spec else None
        level_number = cls.get_level_number(sb)

        # 1. فحص الجامعة/الفرع (BR06 — Fail-Closed إذا فُعّل التقييد بدون صفوف)
        if not project.is_all_universities:
            allowed_branches = set(
                project.universities.filter(is_deleted=False).values_list('fk_branch_id', flat=True)
            )
            if not allowed_branches or branch_id not in allowed_branches:
                raise ValidationException(
                    'هذا المشروع غير متاح لجامعة/كلية الطالب الحالية.'
                )

        # 2. فحص التخصص الأكاديمي (BR07 — Fail-Closed إذا فُعّل التقييد بدون صفوف)
        if not project.is_all_specializations:
            allowed_specs = set(
                project.specializations.filter(is_deleted=False).values_list('fk_specialization_id', flat=True)
            )
            if not allowed_specs or spec_id not in allowed_specs:
                raise ValidationException(
                    f'تخصص الطالب ({spec_name}) غير مدرج ضمن التخصصات المسموحة لهذا المشروع.'
                )

        # 3. فحص المستوى الدراسي (BR08 — Fail-Closed إذا فُعّل التقييد بدون صفوف)
        if not project.is_all_levels:
            allowed_levels = set(
                project.levels.filter(is_deleted=False).values_list('level_number', flat=True)
            )
            if not allowed_levels or level_number not in allowed_levels:
                raise ValidationException(
                    f'المستوى الدراسي للطالب (المستوى {level_number}) غير مدرج ضمن المستويات المسموحة لهذا المشروع.'
                )

        # 4. P3: فحص توافق تخصص الطالب مع مسار المشروع (ProjectTrackSpecialization)
        project_track = getattr(project, 'fk_track', None)
        if project_track:
            cls.check_track_specialization_eligibility(sb, project_track)

        return {
            'eligible': True,
            'student_id': sb.fk_student_id,
            'branch_id': branch_id,
            'section_id': section_id,
            'specialization_id': spec_id,
            'level_number': level_number,
        }

    @classmethod
    def check_track_specialization_eligibility(cls, student_batch: StudentBatch, track) -> None:
        """
        P3: التحقق من أن تخصص الطالب ضمن التخصصات المسموحة لمسار المشروع.
        إذا لم يُعرَّف أي تخصص للمسار → مفتوح للجميع.
        """
        if not track:
            return
        track_specs = ProjectTrackSpecialization.objects.filter(fk_track=track)
        if not track_specs.exists():
            return

        spec = cls.get_specialization(student_batch)
        spec_id = spec.id if spec else None
        spec_name = spec.name_ar if spec else ''
        allowed_spec_ids = set(track_specs.values_list('fk_ums_specialization_id', flat=True))
        if spec_id not in allowed_spec_ids:
            allowed_names = list(track_specs.values_list('specialization_name_ar', flat=True))
            readable = ', '.join(filter(None, allowed_names)) or 'انظر إدارة النظام'
            raise ValidationException(
                f'تخصص الطالب ({spec_name}) غير مؤهل للانضمام إلى مسار '
                f'"{getattr(track, "name_ar", track)}".'
                f' التخصصات المسموحة: {readable}.'
            )

    @classmethod
    def check_team_compatibility(
        cls,
        student_batch: Union[StudentBatch, Student],
        team: ProjectTeam,
        lock_membership: bool = False,
    ) -> Dict[str, Any]:
        """التحقق الكامل من توافق الطالب للانضمام إلى فريق قائم (BR06–BR13)."""
        sb = cls.get_current_student_batch(student_batch)
        if not sb:
            raise ValidationException('لم يتم العثور على سجل قيد أكاديمي للطالب.')

        branch_id = cls.get_branch_id(sb)
        spec = cls.get_specialization(sb)
        spec_id = spec.id if spec else None

        # 1. التحقق من الجامعة (BR06: كل أعضاء الفريق من الجامعة/الفرع نفسه)
        if team.fk_branch_id and branch_id != team.fk_branch_id:
            raise ValidationException(
                'لا يمكن الانضمام للفريق: جميع أعضاء الفريق يجب أن ينتموا إلى نفس الجامعة/الفرع الأكاديمي.'
            )

        # 1b. QA-014: التحقق من سياسة السماح بتعدد التخصصات داخل الفريق (ALLOW_CROSS_SPECIALIZATION)
        if not SettingsService.allow_cross_specialization(branch_id=team.fk_branch_id):
            existing_members = team.members.filter(
                status=MemberStatusChoices.ACTIVE,
                is_deleted=False,
            ).select_related(
                'fk_student_batch__fk_batch__fk_specialization',
                'fk_student__fk_coordinations_specialization',
            )
            existing_specs = set()
            for m in existing_members:
                m_spec = (
                    getattr(getattr(getattr(m, 'fk_student_batch', None), 'fk_batch', None), 'fk_specialization', None)
                    or getattr(getattr(m, 'fk_student', None), 'fk_coordinations_specialization', None)
                )
                if m_spec:
                    existing_specs.add(m_spec.id)
            if existing_specs and spec_id not in existing_specs:
                raise ValidationException(
                    'لا يُسمح حالياً بتكوين فرق تضم تخصصات مختلفة وفق إعدادات المنظومة (ALLOW_CROSS_SPECIALIZATION).'
                )

        # 2. التحقق من أهلية المشروع
        cls.check_project_eligibility(sb, team.fk_project)

        # 2b. P3: فحص مسار الفريق (إن كان مختلفاً عن مسار المشروع)
        team_track = getattr(team, 'fk_track', None)
        if team_track:
            cls.check_track_specialization_eligibility(sb, team_track)

        # 3. التحقق من سعة الفريق
        if team.is_full:
            raise ValidationException(
                f'الفريق وصل إلى الحد الأقصى المسموح به للأعضاء ({team.capacity_snapshot}).'
            )

        # 4. التحقق من عدم وجود عضوية نشطة أخرى
        cls.check_no_active_membership(sb.fk_student_id, lock=lock_membership)

        return {
            'compatible': True,
            'student_batch': sb,
            'team_id': team.id,
        }
