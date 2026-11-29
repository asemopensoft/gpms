"""
gpms/services/suggestion_service.py
خدمة إدارة اقتراحات الأفكار الطلابية وتحويل المقبول منها إلى مسودات مشاريع في بنك المشاريع
تطبق القاعدة BR39 والمسار WF20.
"""
import uuid
from typing import Dict, Any, Optional
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from gpms.models import (
    StudentSuggestion,
    SuggestedProject,
    SuggestedProjectRevision,
    SuggestedProjectSpecialization,
    SuggestedProjectLevel,
    SuggestedProjectUniversity,
    OutputType,
    ProjectTrack,
    DifficultyLevel,
    TargetSector,
)
from gpms.choices import (
    GPMSRoleChoices,
    SuggestionStatusChoices,
    PublicationStatusChoices,
    RevisionReviewStatusChoices,
)
from gpms.permissions import GPMSAccessControl
from .audit_service import AuditService
from .eligibility_service import EligibilityService


class SuggestionService:
    """الخدمة المركزية لتقديم ومراجعة أفكار المشاريع المقترحة من الطلاب"""

    @classmethod
    @transaction.atomic
    def submit_suggestion(
        cls,
        *,
        actor_user,
        validated_data: Dict[str, Any],
        request=None,
    ) -> StudentSuggestion:
        """
        تقديم مقترح فكرة مشروع جديدة من طالب مؤهل أكاديمياً (WF20).
        """
        raw_student = validated_data.pop('fk_student', None)
        explicit_student_id = getattr(raw_student, 'id', None) or validated_data.pop('fk_student_id', None)
        validated_data.pop('fk_student_batch', None)
        validated_data.pop('fk_specialization', None)

        if GPMSAccessControl.is_central_actor(actor_user) and explicit_student_id:
            sb = EligibilityService.require_eligible_student(int(explicit_student_id))
        else:
            sb = EligibilityService.require_eligible_student(actor_user)

        spec = EligibilityService.get_specialization(sb)
        branch_id = EligibilityService.get_branch_id(sb)
        validated_data['fk_student_id'] = sb.fk_student_id
        validated_data['fk_student_batch_id'] = sb.id
        validated_data['fk_specialization_id'] = spec.id if spec else None
        validated_data['status'] = SuggestionStatusChoices.PENDING
        validated_data.pop('fk_approved_project', None)
        validated_data.pop('fk_reviewer', None)
        validated_data.pop('reviewed_at', None)

        suggestion = StudentSuggestion.objects.create(**validated_data)

        AuditService.log(
            actor_user=actor_user,
            action='SUBMIT_STUDENT_SUGGESTION',
            entity_type='StudentSuggestion',
            entity_id=suggestion.id,
            new_values={
                'student_id': sb.fk_student_id,
                'title': suggestion.title,
                'status': suggestion.status,
            },
            reason='تقديم فكرة مشروع من طالب',
            branch_id=branch_id,
            request=request,
        )
        return suggestion

    @classmethod
    @transaction.atomic
    def review_suggestion(
        cls,
        *,
        suggestion: StudentSuggestion,
        actor_user,
        decision_status: int,
        admin_feedback: str = '',
        project_defaults: Optional[Dict[str, Any]] = None,
        request=None,
    ) -> StudentSuggestion:
        """
        WF20 & BR39:
        مراجعة فكرة طالب من قبل رئيس القسم أو المنسق المركزي:
        - عند قبولها (APPROVED أو CONVERTED): تتحول تلقائياً إلى مسودة مشروع مقترح (SuggestedProject بحالة DRAFT)
          وترتبط بـ `fk_approved_project` ولا تُنشر مباشرة إلا بعد دورة الاعتماد المركزي (BR01, BR39).
        - يمنع التحويل المكرر لنفس الفكرة.
        """
        suggestion = StudentSuggestion.objects.select_for_update().get(pk=suggestion.pk)

        sb = EligibilityService.get_current_student_batch(suggestion.fk_student_id)
        stu_branch_id = EligibilityService.get_branch_id(sb) if sb else None
        stu_section_id = EligibilityService.get_section_id(sb) if sb else None
        stu_level_number = EligibilityService.get_level_number(sb) if sb else None
        if not GPMSAccessControl.is_central_actor(actor_user):
            GPMSAccessControl.require_roles(
                actor_user,
                [
                    GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
                    GPMSRoleChoices.R05_DEPT_HEAD,
                ],
                'مراجعة مقترحات أفكار الطلاب محصورة برئيس القسم أو الإدارة المركزية.',
            )
            allowed_branches = GPMSAccessControl.get_user_branch_ids(actor_user)
            if not allowed_branches:
                raise PermissionDenied('حساب المراجع غير مرتبط بنطاق جامعة/كلية صالح.')
            if stu_branch_id and stu_branch_id not in allowed_branches:
                raise PermissionDenied('لا يمكنك مراجعة فكرة طالب خارج نطاق جامعتك/كليتك.')
            if sb and GPMSRoleChoices.R05_DEPT_HEAD in GPMSAccessControl.get_user_roles(actor_user) and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in GPMSAccessControl.get_user_roles(actor_user):
                GPMSAccessControl.require_department_head_for_section(
                    actor_user, stu_section_id, branch_id=stu_branch_id
                )

        if suggestion.status == SuggestionStatusChoices.CONVERTED or suggestion.fk_approved_project_id:
            raise ValidationException(
                f'تم تحويل هذه الفكرة مسبقاً إلى مسودة مشروع (#{suggestion.fk_approved_project_id}) ولا يمكن تغيير حالتها أو رفضها (BR39).'
            )

        decision_status = int(decision_status)
        valid_statuses = {
            SuggestionStatusChoices.UNDER_REVIEW,
            SuggestionStatusChoices.APPROVED,
            SuggestionStatusChoices.CONVERTED,
            SuggestionStatusChoices.REJECTED,
            SuggestionStatusChoices.CHANGES_REQUESTED,
        }
        if decision_status not in valid_statuses:
            raise ValidationException('قرار مراجعة الفكرة غير صالح.')

        if decision_status in (SuggestionStatusChoices.REJECTED, SuggestionStatusChoices.CHANGES_REQUESTED):
            if not admin_feedback or not str(admin_feedback).strip():
                raise ValidationException('يجب كتابة ملاحظات المراجعة عند رفض الفكرة أو طلب تعديلها.')

        old_status = suggestion.status

        if decision_status in (SuggestionStatusChoices.APPROVED, SuggestionStatusChoices.CONVERTED):

            defaults = project_defaults or {}
            output_type = (
                suggestion.fk_output_type
                or OutputType.objects.filter(is_deleted=False).first()
            )
            track = (
                suggestion.fk_track
                or ProjectTrack.objects.filter(is_deleted=False).first()
            )
            difficulty = (
                DifficultyLevel.objects.filter(pk=defaults.get('fk_difficulty'), is_deleted=False).first()
                or DifficultyLevel.objects.filter(is_deleted=False).first()
            )
            sector = (
                TargetSector.objects.filter(pk=defaults.get('fk_sector'), is_deleted=False).first()
                or TargetSector.objects.filter(is_deleted=False).first()
            )

            if not output_type or not track:
                raise ValidationException('يجب توفر نوع المخرج والمسار الإرشادي لتحويل الفكرة إلى مسودة مشروع.')

            proj_number = defaults.get('number') or f"PRJ-ST-{suggestion.id:03d}-{uuid.uuid4().hex[:3].upper()}"
            org_id = stu_branch_id or getattr(actor_user, 'fk_organization_id', None)

            draft_project = SuggestedProject.objects.create(
                number=proj_number,
                title=suggestion.title,
                fk_output_type=output_type,
                fk_track=track,
                fk_difficulty=difficulty,
                fk_sector=sector,
                description=suggestion.description,
                problem=suggestion.problem,
                example=suggestion.proposed_solution,
                student_benefits=[suggestion.objectives] if suggestion.objectives else [],
                suggested_tech=suggestion.suggested_tech or [],
                min_team_size=int(defaults.get('min_team_size', 2)),
                max_team_size=int(defaults.get('max_team_size', 5)),
                is_all_specializations=bool(defaults.get('is_all_specializations', False if suggestion.fk_specialization_id else True)),
                is_all_levels=True,
                is_all_universities=bool(defaults.get('is_all_universities', False if org_id else True)),
                is_published=False,
                publication_status=PublicationStatusChoices.DRAFT,
                current_revision=1,
                fk_created_by=actor_user,
                fk_created_by_org_id=org_id,
            )

            if suggestion.fk_specialization_id and not draft_project.is_all_specializations:
                SuggestedProjectSpecialization.objects.create(
                    fk_project=draft_project,
                    fk_specialization_id=suggestion.fk_specialization_id,
                )
            if org_id and not draft_project.is_all_universities:
                SuggestedProjectUniversity.objects.create(
                    fk_project=draft_project,
                    fk_branch_id=org_id,
                )
            if stu_level_number:
                SuggestedProjectLevel.objects.get_or_create(
                    fk_project=draft_project,
                    level_number=stu_level_number,
                )

            SuggestedProjectRevision.objects.create(
                fk_project=draft_project,
                revision_no=1,
                snapshot_json={
                    'title': draft_project.title,
                    'description': draft_project.description,
                    'problem': draft_project.problem,
                    'source_suggestion_id': suggestion.id,
                },
                fk_changed_by=actor_user,
                review_status=RevisionReviewStatusChoices.APPROVED,
                fk_decided_by=actor_user,
                decided_at=timezone.now(),
                reason=f'نسخة تأسيسية محولة من مقترح الطالب #{suggestion.id}',
            )

            suggestion.fk_approved_project = draft_project
            suggestion.status = SuggestionStatusChoices.CONVERTED
        else:
            suggestion.status = decision_status

        suggestion.fk_reviewer = actor_user
        suggestion.admin_feedback = admin_feedback or ''
        suggestion.reviewed_at = timezone.now()
        suggestion.save()

        AuditService.log(
            actor_user=actor_user,
            action='REVIEW_STUDENT_SUGGESTION',
            entity_type='StudentSuggestion',
            entity_id=suggestion.id,
            old_values={'status': old_status},
            new_values={
                'status': suggestion.status,
                'fk_approved_project_id': suggestion.fk_approved_project_id,
            },
            reason=admin_feedback,
            branch_id=stu_branch_id,
            request=request,
        )
        return suggestion

    @classmethod
    @transaction.atomic
    def resubmit_suggestion(
        cls,
        *,
        suggestion: StudentSuggestion,
        actor_user,
        validated_data: Dict[str, Any],
        request=None,
    ) -> StudentSuggestion:
        """
        إعادة تعديل وإرسال فكرة طالب بعد طلب التعديلات (CHANGES_REQUESTED -> PENDING).
        """
        suggestion = StudentSuggestion.objects.select_for_update().get(pk=suggestion.pk)

        if not GPMSAccessControl.is_central_actor(actor_user):
            sb = EligibilityService.require_eligible_student(actor_user)
            if sb.fk_student_id != suggestion.fk_student_id:
                raise PermissionDenied('لا يمكنك تعديل أو إعادة إرسال فكرة طالب آخر.')
            branch_id = EligibilityService.get_branch_id(sb)
        else:
            sb = EligibilityService.get_current_student_batch(suggestion.fk_student_id)
            branch_id = EligibilityService.get_branch_id(sb) if sb else None

        if suggestion.status != SuggestionStatusChoices.CHANGES_REQUESTED:
            raise ValidationException(
                'إعادة إرسال فكرة الطالب متاحة فقط عندما تكون بحالة مطلوب تعديلات (CHANGES_REQUESTED).'
            )

        editable_fields = (
            'title', 'description', 'objectives', 'problem',
            'proposed_solution', 'suggested_tech', 'fk_output_type', 'fk_track',
        )
        for field in editable_fields:
            if field in validated_data:
                setattr(suggestion, field, validated_data[field])

        old_status = suggestion.status
        suggestion.status = SuggestionStatusChoices.PENDING
        suggestion.save()

        AuditService.log(
            actor_user=actor_user,
            action='RESUBMIT_STUDENT_SUGGESTION',
            entity_type='StudentSuggestion',
            entity_id=suggestion.id,
            old_values={'status': old_status},
            new_values={'status': suggestion.status, 'title': suggestion.title},
            reason='إعادة إرسال فكرة الطالب بعد إجراء التعديلات المطلوبة',
            branch_id=branch_id,
            request=request,
        )
        return suggestion
