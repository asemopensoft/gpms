"""
gpms/services/proposal_service.py
منطق الأعمال للبروبوزل: تقديم النسخ، التحقق من ملف PDF، مراجعة المشرف، وقرار رئيس القسم.
يطبق القواعد: BR25–BR29 والمسارات: WF12–WF16 والقرار المعماري D-16.
"""
import os
from typing import Dict, Any, Optional, List
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from gpms.models import (
    ProjectTeam,
    StudentProposal,
    ProposalVersion,
    ProposalReview,
    ProposalChairDecision,
    CriteriaSet,
)
from gpms.choices import (
    ProposalStatusChoices,
    DecisionChoices,
    TeamStatusChoices,
    MemberStatusChoices,
)
from gpms.permissions import GPMSAccessControl
from .audit_service import AuditService
from .settings_service import SettingsService
from .ums_bridge import UMSIntegrationBridge


class ProposalService:
    """الخدمة المركزية الموحدة لإدارة دورة حياة البروبوزل ومراجعاته"""

    @classmethod
    def validate_pdf_file(cls, uploaded_file):
        """
        BR27: كل نسخة بروبوزل تتطلب ملف PDF صالحاً بامتداد `.pdf` وترويسة `%PDF-`
        وحجم لا يتجاوز `PROPOSAL_MAX_FILE_SIZE_MB` من `SystemSetting`.
        """
        if not uploaded_file:
            raise ValidationException('إرفاق ملف المقترح بصيغة PDF إلزامي لكل نسخة بروبوزل (BR27).')

        filename = getattr(uploaded_file, 'name', '') or ''
        ext = os.path.splitext(filename)[1].lower()
        if ext != '.pdf':
            raise ValidationException('يجب أن يكون مرفق البروبوزل بصيغة PDF حصراً (.pdf) (BR27).')

        max_mb = SettingsService.get_proposal_max_file_size_mb()
        max_bytes = max_mb * 1024 * 1024
        size = getattr(uploaded_file, 'size', 0) or 0
        if size <= 0:
            raise ValidationException('ملف PDF المرفق فارغ.')
        if size > max_bytes:
            raise ValidationException(
                f'حجم ملف البروبوزل يتجاوز الحد الأقصى المسموح به ({max_mb} ميجابايت) (BR27).'
            )

        if hasattr(uploaded_file, 'read'):
            pos = uploaded_file.tell() if hasattr(uploaded_file, 'tell') else 0
            header = uploaded_file.read(5)
            if hasattr(uploaded_file, 'seek'):
                uploaded_file.seek(pos)
            if isinstance(header, bytes) and not header.startswith(b'%PDF-'):
                raise ValidationException(
                    'الملف المرفق ليس ملف PDF صالحاً (توقيع الملف غير مطابق لـ %PDF-) (BR27).'
                )

    @classmethod
    def build_team_snapshot(cls, team: ProjectTeam) -> List[Dict[str, Any]]:
        active_members = list(
            team.members.filter(
                status=MemberStatusChoices.ACTIVE,
                is_deleted=False,
            ).order_by('-is_representative', 'joined_at', 'id')
        )
        student_ids = [m.fk_student_id for m in active_members]
        students_map = UMSIntegrationBridge.get_students_map(student_ids)
        snapshot = []
        for m in active_members:
            dto = students_map.get(m.fk_student_id)
            snapshot.append({
                'student_id': m.fk_student_id,
                'student_batch_id': m.fk_student_batch_id,
                'full_name_ar': dto.full_name_ar if dto else f'طالب #{m.fk_student_id}',
                'academic_no': dto.academic_no if dto else str(m.fk_student_id),
                'section_id': dto.section_id if dto else team.fk_section_id,
                'specialization_id': dto.specialization_id if dto else None,
                'is_representative': m.is_representative,
            })
        return snapshot

    @classmethod
    @transaction.atomic
    def submit_proposal_version(
        cls,
        proposal: StudentProposal,
        version_data: dict,
        submitted_by_student_id: Optional[int] = None,
        actor_user=None,
        request=None,
    ) -> ProposalVersion:
        """
        WF12, WF16, BR25–BR29:
        تقديم نسخة جديدة (v1, v2, ...) من البروبوزل.
        - يتحقق من أن مقدم النسخة هو ممثل الفريق النشط (BR25).
        - يمنع الرفع إذا كان الفريق لا يزال في حالة FORMING أو REJECTED أو ARCHIVED.
        - إذا كان الفريق في PENDING_SECTION أو PENDING_APPROVAL يدخل البروبوزل في WAITING_TEAM_APPROVAL.
        - إذا كان الفريق APPROVED أو IN_PROGRESS يدخل البروبوزل مباشرة في PENDING_SUPERVISOR_REVIEW.
        """
        proposal = StudentProposal.objects.select_for_update().select_related('fk_team__fk_project').get(pk=proposal.pk)
        team = ProjectTeam.objects.select_for_update().get(pk=proposal.fk_team_id)

        # التحقق من هوية ممثل الفريق النشط
        if actor_user and not GPMSAccessControl.is_central_actor(actor_user):
            rep_student_id = GPMSAccessControl.require_team_representative(actor_user, team)
            submitted_by_student_id = rep_student_id
        else:
            rep_member = team.members.filter(
                status=MemberStatusChoices.ACTIVE,
                is_representative=True,
                is_deleted=False,
            ).first()
            if not rep_member:
                raise ValidationException('لا يوجد ممثل نشط للفريق لتقديم البروبوزل.')
            if submitted_by_student_id and int(submitted_by_student_id) != rep_member.fk_student_id:
                raise PermissionDenied('تقديم نسخ البروبوزل محصور بممثل الفريق النشط فقط (BR25).')
            submitted_by_student_id = rep_member.fk_student_id

        # BR25: لا يُسمح بتقديم البروبوزل أثناء التشكيل الأولي قبل رفع الفريق للاعتماد
        if team.status == TeamStatusChoices.FORMING:
            raise ValidationException(
                'لا يمكن رفع البروبوزل بينما الفريق لا يزال قيد التشكيل (FORMING)؛ يجب رفع الفريق للاعتماد أولاً (BR25).'
            )
        if team.status in (TeamStatusChoices.REJECTED, TeamStatusChoices.ARCHIVED, TeamStatusChoices.COMPLETED):
            raise ValidationException(
                f'لا يمكن تقديم نسخة بروبوزل لفريق في حالة ({team.get_status_display()}).'
            )

        # BR28: التحقق من أن حالة البروبوزل تسمح بتقديم نسخة جديدة
        allowed_proposal_statuses = {
            ProposalStatusChoices.NOT_SUBMITTED,
            ProposalStatusChoices.CHANGES_REQUESTED,
            ProposalStatusChoices.WAITING_TEAM_APPROVAL,
        }
        if proposal.status not in allowed_proposal_statuses:
            raise ValidationException(
                f'لا يمكن تقديم نسخة جديدة في الحالة الحالية للبروبوزل ({proposal.get_status_display()})؛ '
                f'يُسمح بالرفع فقط عند التقديم الأول أو عند طلب تعديلات (BR28).'
            )

        # BR27: التحقق الصارم من ملف PDF
        uploaded_file = version_data.get('file')
        cls.validate_pdf_file(uploaded_file)

        next_version = (proposal.current_version or 0) + 1
        version = ProposalVersion.objects.create(
            fk_proposal=proposal,
            version_number=next_version,
            fk_submitted_by_id=int(submitted_by_student_id),
            file=uploaded_file,
            problem_statement=version_data.get('problem_statement') or 'انظر ملف البروبوزل المرفق',
            proposed_solution=version_data.get('proposed_solution') or 'انظر ملف البروبوزل المرفق',
            methodology=version_data.get('methodology') or 'انظر ملف البروبوزل المرفق',
            technologies=version_data.get('technologies', []),
            work_plan=version_data.get('work_plan', ''),
            team_snapshot=cls.build_team_snapshot(team),
        )

        old_status = proposal.status
        proposal.current_version = next_version
        if team.status in (TeamStatusChoices.APPROVED, TeamStatusChoices.IN_PROGRESS):
            proposal.status = ProposalStatusChoices.PENDING_SUPERVISOR_REVIEW
        else:
            proposal.status = ProposalStatusChoices.WAITING_TEAM_APPROVAL
        proposal.save()

        AuditService.log(
            actor_user=actor_user,
            actor_user_id=actor_user.id if actor_user else int(submitted_by_student_id),
            action='SUBMIT_PROPOSAL_VERSION',
            entity_type='StudentProposal',
            entity_id=proposal.id,
            old_values={'status': old_status, 'version': next_version - 1},
            new_values={'status': proposal.status, 'version': next_version, 'version_id': version.id},
            reason=f'تقديم النسخة v{next_version} من البروبوزل',
            branch_id=team.fk_branch_id,
            request=request,
        )
        return version

    @classmethod
    @transaction.atomic
    def supervisor_review(
        cls,
        proposal: StudentProposal,
        version: ProposalVersion,
        reviewer_employee_id: Optional[int],
        decision: int,
        score=None,
        criterion_scores: dict = None,
        review_notes: str = '',
        criteria_set_id: int = None,
        actor_user=None,
        request=None,
    ) -> ProposalReview:
        """
        WF14 & BR26–BR29:
        مراجعة المشرف الأكاديمي المعين على الفريق لأحدث نسخة من البروبوزل.
        """
        proposal = StudentProposal.objects.select_for_update().select_related('fk_team').get(pk=proposal.pk)
        team = ProjectTeam.objects.select_for_update().get(pk=proposal.fk_team_id)

        if team.status not in (TeamStatusChoices.APPROVED, TeamStatusChoices.IN_PROGRESS):
            raise ValidationException('لا يمكن للمشرف مراجعة البروبوزل قبل اعتماد الفريق وتعيين المشرف رسمياً (BR26).')

        if proposal.status != ProposalStatusChoices.PENDING_SUPERVISOR_REVIEW:
            raise ValidationException(
                f'البروبوزل ليس في حالة انتظار مراجعة المشرف (الحالة الحالية: {proposal.get_status_display()}).'
            )

        if version.fk_proposal_id != proposal.id or version.version_number != proposal.current_version:
            raise ValidationException(
                f'المراجعة يجب أن تتم حصراً على أحدث نسخة مرفوعة (v{proposal.current_version}).'
            )

        # التحقق من أن المراجع هو المشرف الأكاديمي المعين على الفريق فعلياً
        if actor_user and not GPMSAccessControl.is_central_actor(actor_user):
            resolved_emp_id = GPMSAccessControl.require_assigned_supervisor(actor_user, team)
        else:
            resolved_emp_id = int(reviewer_employee_id or team.fk_supervisor_employee_id or 0)
            if not team.fk_supervisor_employee_id or resolved_emp_id != team.fk_supervisor_employee_id:
                raise PermissionDenied('المراجع المحدد ليس هو المشرف الأكاديمي المعين على هذا الفريق.')

        decision = int(decision)
        if decision in (DecisionChoices.CHANGES_REQUESTED, DecisionChoices.REJECTED):
            if not review_notes or not str(review_notes).strip():
                raise ValidationException('يجب إدخال ملاحظات المراجعة عند طلب التعديلات أو الرفض.')

        if criteria_set_id:
            cset = CriteriaSet.objects.filter(pk=criteria_set_id, is_deleted=False).first()
            if not cset or not cset.is_published:
                raise ValidationException('مجموعة المعايير المختارة غير منشورة أو غير موجودة (BR30).')

        review = ProposalReview.objects.create(
            fk_version=version,
            fk_criteria_set_id=criteria_set_id,
            fk_reviewer_employee_id=resolved_emp_id,
            decision=decision,
            score=score,
            criterion_scores=criterion_scores or {},
            review_notes=review_notes or '',
        )

        old_status = proposal.status
        if decision == DecisionChoices.APPROVED:
            proposal.status = ProposalStatusChoices.PENDING_HEAD_DECISION
        elif decision == DecisionChoices.CHANGES_REQUESTED:
            proposal.status = ProposalStatusChoices.CHANGES_REQUESTED
        elif decision == DecisionChoices.REJECTED:
            proposal.status = ProposalStatusChoices.REJECTED
        else:
            raise ValidationException('قرار مراجعة المشرف غير صالح.')

        proposal.save()

        AuditService.log(
            actor_user=actor_user,
            actor_user_id=actor_user.id if actor_user else resolved_emp_id,
            action='SUPERVISOR_PROPOSAL_REVIEW',
            entity_type='StudentProposal',
            entity_id=proposal.id,
            old_values={'status': old_status},
            new_values={'status': proposal.status, 'decision': decision, 'version': version.version_number},
            reason=review_notes,
            branch_id=team.fk_branch_id,
            request=request,
        )
        return review

    @classmethod
    @transaction.atomic
    def chair_decision(
        cls,
        proposal: StudentProposal,
        version: ProposalVersion,
        actor_user_id: int,
        decision: int,
        reason: str = '',
        actor_user=None,
        request=None,
    ) -> ProposalChairDecision:
        """
        WF15 & BR28–BR29:
        قرار رئيس القسم العلمي المسؤول على البروبوزل بعد موافقة المشرف الأكاديمي على نفس النسخة.
        - عند APPROVED: يتحول البروبوزل إلى FINAL_APPROVED ويتحول الفريق إلى IN_PROGRESS.
        - عند CHANGES_REQUESTED: يتحول البروبوزل إلى CHANGES_REQUESTED وتعود النسخة الجديدة للمشرف أولاً (BR29).
        - عند REJECTED: يتحول البروبوزل إلى REJECTED.
        """
        from OpenSoftCoreV41.usermanager.models.User import User

        user = actor_user or User.objects.filter(id=actor_user_id).first()
        proposal = StudentProposal.objects.select_for_update().select_related('fk_team').get(pk=proposal.pk)
        team = ProjectTeam.objects.select_for_update().get(pk=proposal.fk_team_id)

        if user and not GPMSAccessControl.is_central_actor(user):
            GPMSAccessControl.require_department_head_for_section(
                user, team.fk_section_id, branch_id=team.fk_branch_id
            )

        if proposal.status != ProposalStatusChoices.PENDING_HEAD_DECISION:
            raise ValidationException(
                f'البروبوزل ليس في حالة انتظار قرار رئيس القسم (الحالة الحالية: {proposal.get_status_display()}).'
            )

        if version.fk_proposal_id != proposal.id or version.version_number != proposal.current_version:
            raise ValidationException(
                f'قرار رئيس القسم يجب أن يصدر على أحدث نسخة (v{proposal.current_version}).'
            )

        # BR29: التحقق من أن المشرف الأكاديمي وافق فعلياً على هذه النسخة بالتحديد
        sup_approved = ProposalReview.objects.filter(
            fk_version=version,
            decision=DecisionChoices.APPROVED,
            is_deleted=False,
        ).exists()
        if not sup_approved:
            raise ValidationException(
                f'لا يمكن لرئيس القسم اعتماد النسخة (v{version.version_number}) قبل موافقة المشرف الأكاديمي عليها (BR29).'
            )

        decision = int(decision)
        if decision in (DecisionChoices.CHANGES_REQUESTED, DecisionChoices.REJECTED):
            if not reason or not str(reason).strip():
                raise ValidationException('يجب كتابة سبب طلب التعديلات أو الرفض النهائي.')

        chair_dec = ProposalChairDecision.objects.create(
            fk_proposal=proposal,
            fk_version=version,
            fk_actor_id=actor_user_id,
            decision=decision,
            reason=reason or '',
        )

        old_status = proposal.status
        if decision == DecisionChoices.APPROVED:
            proposal.status = ProposalStatusChoices.FINAL_APPROVED
            if team.status == TeamStatusChoices.APPROVED:
                team.status = TeamStatusChoices.IN_PROGRESS
                team.version = (team.version or 1) + 1
                team.save(update_fields=['status', 'version'])
        elif decision == DecisionChoices.CHANGES_REQUESTED:
            proposal.status = ProposalStatusChoices.CHANGES_REQUESTED
        elif decision == DecisionChoices.REJECTED:
            proposal.status = ProposalStatusChoices.REJECTED
        else:
            raise ValidationException('قرار رئيس القسم غير صالح.')

        proposal.save()

        AuditService.log(
            actor_user=user,
            actor_user_id=actor_user_id,
            action='CHAIR_PROPOSAL_DECISION',
            entity_type='StudentProposal',
            entity_id=proposal.id,
            old_values={'status': old_status},
            new_values={
                'status': proposal.status,
                'team_status': team.status,
                'decision': decision,
                'version': version.version_number,
            },
            reason=reason,
            branch_id=team.fk_branch_id,
            request=request,
        )
        return chair_dec

    @classmethod
    @transaction.atomic
    def reopen_rejected_proposal(
        cls,
        *,
        proposal: StudentProposal,
        actor_user,
        reason: str,
        request=None,
    ) -> StudentProposal:
        """
        D-16: إعادة فتح بروبوزل مرفوض (REJECTED -> CHANGES_REQUESTED) بقرار مبرر من رئيس القسم أو المنسق المركزي
        للسماح للفريق بتقديم نسخة مصححة جديدة تمر عبر المشرف.
        """
        if not reason or not str(reason).strip():
            raise ValidationException('يجب إدخال مبرر أكاديمي لإعادة فتح البروبوزل المرفوض.')

        proposal = StudentProposal.objects.select_for_update().select_related('fk_team').get(pk=proposal.pk)
        team = proposal.fk_team

        if not GPMSAccessControl.is_central_actor(actor_user):
            GPMSAccessControl.require_department_head_for_section(
                actor_user, team.fk_section_id, branch_id=team.fk_branch_id
            )

        if proposal.status != ProposalStatusChoices.REJECTED:
            raise ValidationException('إعادة الفتح متاحة فقط للبروبوزلات المرفوضة (REJECTED).')

        old_status = proposal.status
        proposal.status = ProposalStatusChoices.CHANGES_REQUESTED
        proposal.save(update_fields=['status'])

        AuditService.log(
            actor_user=actor_user,
            action='REOPEN_REJECTED_PROPOSAL',
            entity_type='StudentProposal',
            entity_id=proposal.id,
            old_values={'status': old_status},
            new_values={'status': proposal.status},
            reason=reason,
            branch_id=team.fk_branch_id,
            request=request,
        )
        return proposal
