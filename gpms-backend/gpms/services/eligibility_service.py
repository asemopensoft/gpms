"""
gpms/services/eligibility_service.py
خدمة التحقق من الأهلية الأكاديمية للطالب والمشروع والفريق (EligibilityService)
تطبق القواعد المعتمدة BR06–BR12 و WF06.
"""
from typing import Dict, Any, Optional
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException
from gpms.models import SuggestedProject, ProjectTeam, TeamMember, ProjectTrackSpecialization
from gpms.choices import PublicationStatusChoices, MemberStatusChoices
from .ums_bridge import UMSIntegrationBridge, StudentProfileDTO
from .settings_service import SettingsService


class EligibilityService:
    """التحقق الصارم من أهلية الطالب الأكاديمية للانضمام أو تكوين فرق المشاريع"""

    @classmethod
    def require_eligible_student(cls, user_or_student_id) -> StudentProfileDTO:
        """
        استرجاع ملف الطالب الأكاديمي من UMS والتحقق من حالته الدراسية (BR10 / WF06).
        يرفض العملية فوراً إذا لم يكن المستخدم طالباً مسجلاً أو كانت حالته الدراسية موقوفة/منسحبة/مفصولة.
        """
        if isinstance(user_or_student_id, int):
            student = UMSIntegrationBridge.get_student_by_id(user_or_student_id)
        else:
            student = UMSIntegrationBridge.get_student_by_user(user_or_student_id)

        if not student:
            raise ValidationException(
                'لم يتم العثور على سجل أكاديمي صالح للطالب في نظام الجامعات (UMS).'
            )

        if not student.is_eligible_status:
            raise ValidationException(
                f'حالة الطالب الأكاديمية الحالية ({student.status_label}) غير مؤهلة للمشاركة في مشاريع التخرج.'
            )

        return student

    @classmethod
    def check_no_active_membership(cls, student_id: int, exclude_team_id: Optional[int] = None, lock: bool = False):
        """
        التحقق من قاعدة BR12: للطالب عضوية نشطة واحدة فقط في النظام كله منذ لحظة انضمامه.
        """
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
    def check_project_eligibility(cls, student: StudentProfileDTO, project: SuggestedProject) -> Dict[str, Any]:
        """
        التحقق من أهلية الطالب لمشروع مقترح محدد (BR06, BR07, BR08):
        1. أن يكون المشروع منشوراً (PUBLISHED).
        2. مطابقة الجامعة/الفرع إن لم يكن متاحاً لجميع الجامعات.
        3. مطابقة التخصص الأكاديمي إن لم يكن متاحاً لجميع التخصصات.
        4. مطابقة المستوى الدراسي إن لم يكن متاحاً لجميع المستويات.
        """
        if not student.is_eligible_status:
            raise ValidationException(
                f'الطالب غير مؤهل بسبب حالته الدراسية ({student.status_label}).'
            )

        if project.publication_status != PublicationStatusChoices.PUBLISHED or not project.is_published:
            raise ValidationException('هذا المشروع غير منشور حالياً لتشكيل الفرق.')

        # 1. فحص الجامعة/الفرع (BR06 — Fail-Closed إذا فُعّل التقييد بدون صفوف)
        if not project.is_all_universities:
            allowed_branches = set(
                project.universities.filter(is_deleted=False).values_list('fk_branch_id', flat=True)
            )
            if not allowed_branches or student.branch_id not in allowed_branches:
                raise ValidationException(
                    'هذا المشروع غير متاح لجامعة/كلية الطالب الحالية.'
                )

        # 2. فحص التخصص الأكاديمي (BR07 — Fail-Closed إذا فُعّل التقييد بدون صفوف)
        if not project.is_all_specializations:
            allowed_specs = set(
                project.specializations.filter(is_deleted=False).values_list('fk_specialization_id', flat=True)
            )
            if not allowed_specs or student.specialization_id not in allowed_specs:
                raise ValidationException(
                    f'تخصص الطالب ({student.specialization_name}) غير مدرج ضمن التخصصات المسموحة لهذا المشروع.'
                )

        # 3. فحص المستوى الدراسي (BR08 — Fail-Closed إذا فُعّل التقييد بدون صفوف)
        if not project.is_all_levels:
            allowed_levels = set(
                project.levels.filter(is_deleted=False).values_list('level_number', flat=True)
            )
            if not allowed_levels or student.level_number not in allowed_levels:
                raise ValidationException(
                    f'المستوى الدراسي للطالب (المستوى {student.level_number}) غير مدرج ضمن المستويات المسموحة لهذا المشروع.'
                )

        # 4. P3: فحص توافق تخصص الطالب مع مسار المشروع (ProjectTrackSpecialization)
        project_track = getattr(project, 'fk_track', None)
        if project_track:
            cls.check_track_specialization_eligibility(student, project_track)

        return {
            'eligible': True,
            'student_id': student.student_id,
            'branch_id': student.branch_id,
            'section_id': student.section_id,
            'specialization_id': student.specialization_id,
            'level_number': student.level_number,
        }

    @classmethod
    def check_track_specialization_eligibility(cls, student: 'StudentProfileDTO', track) -> None:
        """
        P3: التحقق من أن تخصص الطالب ضمن التخصصات المسموحة لمسار المشروع.
        إذا لم يُعرَّف أي تخصص للمسار → مفتوح للجميع (open to all specializations).
        """
        if not track:
            return
        track_specs = ProjectTrackSpecialization.objects.filter(fk_track=track)
        if not track_specs.exists():
            return  # لا قيود — المسار مفتوح لجميع التخصصات

        allowed_spec_ids = set(track_specs.values_list('fk_ums_specialization_id', flat=True))
        if student.specialization_id not in allowed_spec_ids:
            allowed_names = list(
                track_specs.values_list('specialization_name_ar', flat=True)
            )
            readable = ', '.join(filter(None, allowed_names)) or 'انظر إدارة النظام'
            raise ValidationException(
                f'تخصص الطالب ({student.specialization_name}) غير مؤهل للانضمام إلى مسار '
                f'"{getattr(track, "name_ar", track)}".'
                f' التخصصات المسموحة: {readable}.'
            )

    @classmethod
    def check_team_compatibility(
        cls,
        student: StudentProfileDTO,
        team: ProjectTeam,
        lock_membership: bool = False,
    ) -> Dict[str, Any]:
        """
        التحقق الكامل من توافق الطالب للانضمام إلى فريق قائم (BR06–BR13):
        - أن يكون من نفس جامعة/فرع الفريق (BR06).
        - أن يستوفي شروط المشروع المرتبط بالفريق (BR07, BR08).
        - ألا يكون الفريق ممتلئاً (BR05, BR13).
        - ألا يملك الطالب عضوية نشطة في أي فريق آخر (BR12).
        """
        # 1. التحقق من الجامعة (BR06: كل أعضاء الفريق من الجامعة/الفرع نفسه)
        if team.fk_branch_id and student.branch_id != team.fk_branch_id:
            raise ValidationException(
                'لا يمكن الانضمام للفريق: جميع أعضاء الفريق يجب أن ينتموا إلى نفس الجامعة/الفرع الأكاديمي.'
            )

        # 1b. QA-014: التحقق من سياسة السماح بتعدد التخصصات داخل الفريق (ALLOW_CROSS_SPECIALIZATION)
        if not SettingsService.allow_cross_specialization(branch_id=team.fk_branch_id):
            active_ids = list(
                team.members.filter(
                    status=MemberStatusChoices.ACTIVE,
                    is_deleted=False,
                ).values_list('fk_student_id', flat=True)
            )
            if active_ids:
                existing_map = UMSIntegrationBridge.get_students_map(active_ids)
                existing_specs = {
                    dto.specialization_id
                    for dto in existing_map.values()
                    if dto and dto.specialization_id
                }
                if existing_specs and student.specialization_id not in existing_specs:
                    raise ValidationException(
                        'لا يُسمح حالياً بتكوين فرق تضم تخصصات مختلفة وفق إعدادات المنظومة (ALLOW_CROSS_SPECIALIZATION).'
                    )

        # 2. التحقق من أهلية المشروع (يشمل P3: فحص مسار المشروع داخل check_project_eligibility)
        cls.check_project_eligibility(student, team.fk_project)

        # 2b. P3: فحص إضافي مباشر على مسار الفريق (إن كان مختلفاً عن مسار المشروع)
        team_track = getattr(team, 'fk_track', None)
        if team_track:
            cls.check_track_specialization_eligibility(student, team_track)

        # 3. التحقق من سعة الفريق
        if team.is_full:
            raise ValidationException(
                f'الفريق وصل إلى الحد الأقصى المسموح به للأعضاء ({team.capacity_snapshot}).'
            )

        # 4. التحقق من عدم وجود عضوية نشطة أخرى
        cls.check_no_active_membership(student.student_id, lock=lock_membership)

        return {
            'compatible': True,
            'student': student,
            'team_id': team.id,
        }

