"""
gpms/services/grading_service.py
منطق الأعمال لنظام الدرجات الموزون متعدد المراحل والدرجات الفردية وقفل الاعتماد النهائي (P2)
"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Dict, List, Optional
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from gpms.models import (
    ProjectTeam,
    TeamMember,
    ExecutedProject,
    GradeScheme,
    TeamGradeRecord,
    StudentIndividualGrade,
)
from gpms.choices import (
    GPMSRoleChoices,
    MemberStatusChoices,
    GradeRatificationStatusChoices,
    NotificationCategoryChoices,
    NotificationSeverityChoices,
)
from gpms.permissions import GPMSAccessControl
from .audit_service import AuditService
from .notification_service import NotificationService


_Q01 = Decimal('0.01')
_ZERO = Decimal('0.00')
_HUNDRED = Decimal('100.00')


class GradingService:
    """الخدمة المركزية لإدارة مخططات الدرجات وحساب الدرجات الموزونة والفردية واعتمادها"""

    RATIFIER_ROLES = [
        GPMSRoleChoices.R01_ADMIN,
        GPMSRoleChoices.R02_MINISTRY,
        GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
        GPMSRoleChoices.R05_DEPT_HEAD,
    ]

    SCHEME_MANAGER_ROLES = [
        GPMSRoleChoices.R01_ADMIN,
        GPMSRoleChoices.R02_MINISTRY,
        GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
    ]

    @classmethod
    def _to_decimal(cls, val: Any, field_label: str, allow_none: bool = True, allow_negative: bool = False) -> Optional[Decimal]:
        if val is None or (isinstance(val, str) and val.strip() == ''):
            if allow_none:
                return None
            raise ValidationException(f'قيمة {field_label} مطلوبة.')
        try:
            d = Decimal(str(val)).quantize(_Q01, rounding=ROUND_HALF_UP)
        except (InvalidOperation, ValueError, TypeError):
            raise ValidationException(f'قيمة {field_label} غير صالحة.')
        min_v = Decimal('-100.00') if allow_negative else _ZERO
        if d < min_v or d > _HUNDRED:
            raise ValidationException(f'قيمة {field_label} يجب أن تكون بين {min_v} و 100.')
        return d

    @classmethod
    def validate_scheme_weights(cls, supervisor_weight, midterm_weight, defense_weight):
        sw = cls._to_decimal(supervisor_weight, 'وزن المشرف', allow_none=False)
        mw = cls._to_decimal(midterm_weight, 'وزن التقييم النصفي', allow_none=False)
        dw = cls._to_decimal(defense_weight, 'وزن لجنة المناقشة', allow_none=False)
        total = (sw + mw + dw).quantize(_Q01, rounding=ROUND_HALF_UP)
        if total != _HUNDRED:
            raise ValidationException(
                f'مجموع أوزان مخطط الدرجات يجب أن يساوي 100.00% بالضبط (المجموع الحالي: {total}%).'
            )
        return sw, mw, dw

    @classmethod
    def compute_letter_grade(cls, score: Optional[Decimal]) -> str:
        if score is None:
            return ''
        s = Decimal(str(score))
        if s >= Decimal('95.00'):
            return 'A+'
        if s >= Decimal('90.00'):
            return 'A'
        if s >= Decimal('85.00'):
            return 'B+'
        if s >= Decimal('80.00'):
            return 'B'
        if s >= Decimal('75.00'):
            return 'C+'
        if s >= Decimal('70.00'):
            return 'C'
        if s >= Decimal('65.00'):
            return 'D+'
        if s >= Decimal('60.00'):
            return 'D'
        return 'F'

    @classmethod
    def compute_weighted_score(
        cls,
        scheme: GradeScheme,
        supervisor_score: Optional[Decimal],
        midterm_score: Optional[Decimal],
        defense_score: Optional[Decimal],
    ) -> Optional[Decimal]:
        if supervisor_score is None and midterm_score is None and defense_score is None:
            return None
        s_val = Decimal(str(supervisor_score)) if supervisor_score is not None else _ZERO
        m_val = Decimal(str(midterm_score)) if midterm_score is not None else _ZERO
        d_val = Decimal(str(defense_score)) if defense_score is not None else _ZERO
        weighted = (
            (s_val * scheme.supervisor_weight)
            + (m_val * scheme.midterm_weight)
            + (d_val * scheme.defense_weight)
        ) / _HUNDRED
        weighted = max(_ZERO, min(_HUNDRED, weighted))
        return weighted.quantize(_Q01, rounding=ROUND_HALF_UP)

    @classmethod
    def _recalculate_student_grade(cls, sg: StudentIndividualGrade, team_grade: TeamGradeRecord):
        scheme = team_grade.fk_scheme
        eff_sup = sg.supervisor_score if sg.supervisor_score is not None else team_grade.supervisor_score
        eff_mid = sg.midterm_score if sg.midterm_score is not None else team_grade.midterm_score
        eff_def = sg.defense_score if sg.defense_score is not None else team_grade.defense_score

        base = cls.compute_weighted_score(scheme, eff_sup, eff_mid, eff_def)
        if base is None:
            sg.final_score = None
            sg.letter_grade = ''
            sg.is_passed = False
        else:
            adj = sg.individual_adjustment or _ZERO
            clamped = max(_ZERO, min(_HUNDRED, base + adj)).quantize(_Q01, rounding=ROUND_HALF_UP)
            sg.final_score = clamped
            sg.letter_grade = cls.compute_letter_grade(clamped)
            sg.is_passed = clamped >= scheme.passing_score

    @classmethod
    def _require_grader_access(cls, actor_user, team: ProjectTeam, allow_supervisor: bool = True):
        if GPMSAccessControl.is_central_actor(actor_user):
            return
        roles = GPMSAccessControl.get_user_roles(actor_user)
        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            allowed_branches = GPMSAccessControl.get_user_branch_ids(actor_user)
            if not allowed_branches or (team.fk_branch_id and team.fk_branch_id not in allowed_branches):
                raise PermissionDenied('لا يمكنك إدارة درجات فريق خارج نطاق جامعتك.')
            return
        if GPMSRoleChoices.R05_DEPT_HEAD in roles:
            GPMSAccessControl.require_department_head_for_section(
                actor_user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
            )
            return
        if allow_supervisor and GPMSRoleChoices.R06_SUPERVISOR in roles:
            GPMSAccessControl.require_assigned_supervisor(actor_user, team)
            return
        raise PermissionDenied('لا تملك الصلاحية لإدارة أو تعديل درجات هذا الفريق.')

    @classmethod
    def _ensure_not_ratified(cls, team_grade: TeamGradeRecord):
        if team_grade.status == GradeRatificationStatusChoices.RATIFIED:
            raise ValidationException('سجل الدرجات معتمد ومقفل نهائياً (RATIFIED) ولا يمكن تعديله.')

    @classmethod
    @transaction.atomic
    def create_team_grade_record(
        cls,
        *,
        team: ProjectTeam,
        scheme: GradeScheme,
        notes: str = '',
        actor_user=None,
        request=None,
    ) -> TeamGradeRecord:
        team = ProjectTeam.objects.select_for_update().get(pk=team.pk)
        cls._require_grader_access(actor_user, team, allow_supervisor=True)

        if TeamGradeRecord.objects.filter(fk_team=team, is_deleted=False).exists():
            raise ValidationException('يوجد سجل درجات نشط بالفعل لهذا الفريق.')

        record = TeamGradeRecord.objects.create(
            fk_team=team,
            fk_branch_id=team.fk_branch_id,
            fk_scheme=scheme,
            status=GradeRatificationStatusChoices.DRAFT,
            notes=notes or '',
        )
        cls.initialize_students(team_grade=record, actor_user=actor_user, request=request)

        AuditService.log(
            actor_user=actor_user,
            action='CREATE_TEAM_GRADE_RECORD',
            entity_type='TeamGradeRecord',
            entity_id=record.id,
            new_values={'team_id': team.id, 'scheme_id': scheme.id},
            reason='إنشاء سجل درجات الفريق',
            branch_id=team.fk_branch_id,
            request=request,
        )
        return record

    @classmethod
    @transaction.atomic
    def initialize_students(
        cls,
        *,
        team_grade: TeamGradeRecord,
        actor_user=None,
        request=None,
    ) -> List[StudentIndividualGrade]:
        team_grade = TeamGradeRecord.objects.select_for_update().select_related('fk_team', 'fk_scheme').get(pk=team_grade.pk)
        cls._require_grader_access(actor_user, team_grade.fk_team, allow_supervisor=True)
        cls._ensure_not_ratified(team_grade)

        members = list(
            TeamMember.objects.filter(
                fk_team=team_grade.fk_team,
                status__in=[MemberStatusChoices.ACTIVE, MemberStatusChoices.COMPLETED],
                is_deleted=False,
            ).order_by('-is_representative', 'joined_at', 'id')
        )
        existing_member_ids = set(
            StudentIndividualGrade.objects.filter(
                fk_team_grade=team_grade,
                is_deleted=False,
            ).values_list('fk_team_member_id', flat=True)
        )

        created_rows = []
        for m in members:
            if m.id in existing_member_ids:
                continue
            sg = StudentIndividualGrade(
                fk_team_grade=team_grade,
                fk_team_member=m,
                fk_student_id=m.fk_student_id,
                supervisor_score=team_grade.supervisor_score,
                midterm_score=team_grade.midterm_score,
                defense_score=team_grade.defense_score,
                individual_adjustment=_ZERO,
            )
            cls._recalculate_student_grade(sg, team_grade)
            sg.save()
            created_rows.append(sg)

        return list(
            StudentIndividualGrade.objects.filter(
                fk_team_grade=team_grade,
                is_deleted=False,
            ).select_related('fk_team_member').order_by('id')
        )

    @classmethod
    @transaction.atomic
    def save_scores(
        cls,
        *,
        team_grade: TeamGradeRecord,
        supervisor_score: Any = ...,
        midterm_score: Any = ...,
        defense_score: Any = ...,
        notes: Optional[str] = None,
        student_grades: Optional[List[Dict[str, Any]]] = None,
        actor_user=None,
        request=None,
    ) -> TeamGradeRecord:
        team_grade = TeamGradeRecord.objects.select_for_update().select_related('fk_team', 'fk_scheme').get(pk=team_grade.pk)
        cls._ensure_not_ratified(team_grade)

        # في حالة SUBMITTED لا يحق للمشرف وحده التعديل بل رئيس القسم/الإدارة فقط
        allow_sup = team_grade.status == GradeRatificationStatusChoices.DRAFT
        cls._require_grader_access(actor_user, team_grade.fk_team, allow_supervisor=allow_sup)

        if supervisor_score is not ...:
            team_grade.supervisor_score = cls._to_decimal(supervisor_score, 'درجة المشرف', allow_none=True)
        if midterm_score is not ...:
            team_grade.midterm_score = cls._to_decimal(midterm_score, 'درجة التقييم النصفي', allow_none=True)
        if defense_score is not ...:
            team_grade.defense_score = cls._to_decimal(defense_score, 'درجة المناقشة', allow_none=True)
        if notes is not None:
            team_grade.notes = str(notes)

        team_grade.weighted_total = cls.compute_weighted_score(
            team_grade.fk_scheme,
            team_grade.supervisor_score,
            team_grade.midterm_score,
            team_grade.defense_score,
        )
        team_grade.save()

        # تهيئة صفوف الطلاب تلقائياً إن لم تُنشأ بعد
        existing_rows = list(
            StudentIndividualGrade.objects.select_for_update().filter(
                fk_team_grade=team_grade,
                is_deleted=False,
            )
        )
        if not existing_rows:
            existing_rows = cls.initialize_students(team_grade=team_grade, actor_user=actor_user, request=request)

        by_id = {sg.id: sg for sg in existing_rows}
        by_member = {sg.fk_team_member_id: sg for sg in existing_rows}
        by_student = {sg.fk_student_id: sg for sg in existing_rows}

        if student_grades and isinstance(student_grades, list):
            for item in student_grades:
                if not isinstance(item, dict):
                    continue
                sg = (
                    by_id.get(item.get('id'))
                    or by_member.get(item.get('fk_team_member'))
                    or by_student.get(item.get('fk_student_id'))
                )
                if not sg:
                    continue
                if 'supervisor_score' in item:
                    sg.supervisor_score = cls._to_decimal(item['supervisor_score'], 'درجة المشرف للطالب', allow_none=True)
                if 'midterm_score' in item:
                    sg.midterm_score = cls._to_decimal(item['midterm_score'], 'درجة النصفي للطالب', allow_none=True)
                if 'defense_score' in item:
                    sg.defense_score = cls._to_decimal(item['defense_score'], 'درجة المناقشة للطالب', allow_none=True)
                if 'individual_adjustment' in item:
                    sg.individual_adjustment = cls._to_decimal(
                        item['individual_adjustment'],
                        'التعديل الفردي',
                        allow_none=False,
                        allow_negative=True,
                    )
                if 'notes' in item:
                    sg.notes = str(item['notes'] or '')

        for sg in existing_rows:
            cls._recalculate_student_grade(sg, team_grade)
            sg.save()

        AuditService.log(
            actor_user=actor_user,
            action='SAVE_TEAM_GRADES',
            entity_type='TeamGradeRecord',
            entity_id=team_grade.id,
            new_values={
                'team_id': team_grade.fk_team_id,
                'weighted_total': str(team_grade.weighted_total) if team_grade.weighted_total is not None else None,
            },
            reason='حفظ وحساب درجات الفريق والطلاب الفردية',
            branch_id=team_grade.fk_branch_id,
            request=request,
        )
        return team_grade

    @classmethod
    @transaction.atomic
    def submit_for_ratification(
        cls,
        *,
        team_grade: TeamGradeRecord,
        actor_user=None,
        request=None,
    ) -> TeamGradeRecord:
        team_grade = TeamGradeRecord.objects.select_for_update().select_related('fk_team', 'fk_scheme').get(pk=team_grade.pk)
        cls._ensure_not_ratified(team_grade)
        cls._require_grader_access(actor_user, team_grade.fk_team, allow_supervisor=True)

        if team_grade.weighted_total is None:
            team_grade.weighted_total = cls.compute_weighted_score(
                team_grade.fk_scheme,
                team_grade.supervisor_score,
                team_grade.midterm_score,
                team_grade.defense_score,
            )
        if team_grade.weighted_total is None:
            raise ValidationException('يجب إدخال درجات الفريق قبل رفع السجل للاعتماد.')

        if not StudentIndividualGrade.objects.filter(fk_team_grade=team_grade, is_deleted=False).exists():
            cls.initialize_students(team_grade=team_grade, actor_user=actor_user, request=request)

        team_grade.status = GradeRatificationStatusChoices.SUBMITTED
        team_grade.save(update_fields=['weighted_total', 'status'])

        AuditService.log(
            actor_user=actor_user,
            action='SUBMIT_GRADES_FOR_RATIFICATION',
            entity_type='TeamGradeRecord',
            entity_id=team_grade.id,
            new_values={'status': team_grade.status, 'weighted_total': str(team_grade.weighted_total)},
            reason='رفع سجل الدرجات للاعتماد الرسمي',
            branch_id=team_grade.fk_branch_id,
            request=request,
        )

        recipients = NotificationService.get_branch_chairs_and_admins_user_ids(
            branch_id=team_grade.fk_branch_id,
            section_id=team_grade.fk_team.fk_section_id,
        )
        NotificationService.notify(
            recipients=recipients,
            title_ar='سجل درجات بانتظار الاعتماد',
            title_en='Team Grades Submitted for Ratification',
            body_ar=f'تم رفع سجل درجات فريق #{team_grade.fk_team_id} بمجموع موزون ({team_grade.weighted_total}) بانتظار الاعتماد.',
            body_en=f'Grades for Team #{team_grade.fk_team_id} ({team_grade.weighted_total}) submitted for ratification.',
            category=NotificationCategoryChoices.GRADING,
            severity=NotificationSeverityChoices.INFO,
            action_route='gpms-grading',
            entity_type='TeamGradeRecord',
            entity_id=team_grade.id,
        )
        return team_grade

    @classmethod
    @transaction.atomic
    def ratify_and_lock(
        cls,
        *,
        team_grade: TeamGradeRecord,
        actor_user=None,
        request=None,
    ) -> TeamGradeRecord:
        team_grade = TeamGradeRecord.objects.select_for_update().select_related('fk_team', 'fk_scheme').get(pk=team_grade.pk)
        cls._ensure_not_ratified(team_grade)

        GPMSAccessControl.require_roles(
            actor_user,
            cls.RATIFIER_ROLES,
            'اعتماد وقفل الدرجات النهائي محصور برئيس القسم أو إدارة الجامعة أو الإدارة المركزية فقط.',
        )
        cls._require_grader_access(actor_user, team_grade.fk_team, allow_supervisor=False)

        team_grade.weighted_total = cls.compute_weighted_score(
            team_grade.fk_scheme,
            team_grade.supervisor_score,
            team_grade.midterm_score,
            team_grade.defense_score,
        )
        if team_grade.weighted_total is None:
            raise ValidationException('لا يمكن اعتماد سجل درجات فارغ؛ يجب إدخال الدرجات أولاً.')

        student_rows = list(
            StudentIndividualGrade.objects.select_for_update().filter(
                fk_team_grade=team_grade,
                is_deleted=False,
            )
        )
        if not student_rows:
            student_rows = cls.initialize_students(team_grade=team_grade, actor_user=actor_user, request=request)
        for sg in student_rows:
            cls._recalculate_student_grade(sg, team_grade)
            sg.save()

        team_grade.status = GradeRatificationStatusChoices.RATIFIED
        team_grade.fk_ratified_by = actor_user if getattr(actor_user, 'is_authenticated', False) else None
        team_grade.ratified_at = timezone.now()
        team_grade.save(update_fields=['weighted_total', 'status', 'fk_ratified_by', 'ratified_at'])

        # مزامنة ExecutedProject.final_score تلقائياً إذا وُجد مشروع منفذ للفريق
        exec_proj = ExecutedProject.objects.filter(fk_team=team_grade.fk_team, is_deleted=False).first()
        if exec_proj:
            exec_proj.final_score = team_grade.weighted_total
            exec_proj.save(update_fields=['final_score'])

        AuditService.log(
            actor_user=actor_user,
            action='RATIFY_AND_LOCK_GRADES',
            entity_type='TeamGradeRecord',
            entity_id=team_grade.id,
            new_values={
                'team_id': team_grade.fk_team_id,
                'status': team_grade.status,
                'weighted_total': str(team_grade.weighted_total),
                'synced_executed_project': bool(exec_proj),
            },
            reason='اعتماد وقفل درجات الفريق نهائياً',
            branch_id=team_grade.fk_branch_id,
            request=request,
        )

        recipients = NotificationService.get_team_member_user_ids(team_grade.fk_team, include_completed=True)
        sup_uid = NotificationService.get_employee_user_id(team_grade.fk_team.fk_supervisor_employee_id)
        if sup_uid:
            recipients.append(sup_uid)
        NotificationService.notify(
            recipients=recipients,
            title_ar='تم اعتماد الدرجات النهائية رسمياً',
            title_en='Final Grades Ratified',
            body_ar=f'تم اعتماد وقفل الدرجات النهائية لفريق #{team_grade.fk_team_id}. يمكنك الآن الاطلاع على نتيجتك الفردية.',
            body_en=f'Final grades for Team #{team_grade.fk_team_id} have been ratified and published.',
            category=NotificationCategoryChoices.GRADING,
            severity=NotificationSeverityChoices.SUCCESS,
            action_route='gpms-grading',
            entity_type='TeamGradeRecord',
            entity_id=team_grade.id,
        )
        return team_grade
