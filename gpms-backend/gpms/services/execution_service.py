"""
gpms/services/execution_service.py
خدمة إدارة الخارطة السنوية، تتبع تقدم الفرق على المراحل، وإتمام وأرشفة المشاريع المنفذة
تطبق القواعد: BR31–BR32 والمسارات: WF23–WF26.
"""
import os
from typing import Dict, Any, Optional, List
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from gpms.models import (
    RoadmapTemplate,
    YearlyRoadmap,
    YearlyRoadmapPhase,
    ProjectTeam,
    TeamJoinRequest,
    TeamWithdrawalRequest,
    TeamProgressUpdate,
    ExecutedProject,
    StudentProposal,
)
from gpms.choices import (
    GPMSRoleChoices,
    TeamStatusChoices,
    MemberStatusChoices,
    JoinRequestStatusChoices,
    WithdrawalRequestStatusChoices,
    ProposalStatusChoices,
    ProgressUpdateStatusChoices,
    DeliverableTypeChoices,
    ExecutedProjectStatusChoices,
    NotificationCategoryChoices,
    NotificationSeverityChoices,
)
from gpms.permissions import GPMSAccessControl
from .audit_service import AuditService
from .notification_service import NotificationService
from .proposal_service import ProposalService


class ExecutionService:
    """الخدمة المركزية للخرائط السنوية وتتبع التنفيذ وأرشفة المشاريع المكتملة"""

    ALLOWED_ATTACHMENT_EXTS = {'.pdf', '.doc', '.docx', '.png', '.jpg', '.jpeg', '.zip'}
    ALLOWED_SUMMARY_EXTS = {'.pdf', '.doc', '.docx', '.zip'}
    MAX_ATTACHMENT_MB = 15

    @classmethod
    def _validate_gpms_file(cls, uploaded_file, allowed_exts: set, label: str = 'المرفق'):
        """QA-018: التحقق من امتداد وحجم مرفقات GPMS قبل الحفظ."""
        if not uploaded_file:
            return
        filename = getattr(uploaded_file, 'name', '') or ''
        ext = os.path.splitext(filename)[1].lower()
        if ext not in allowed_exts:
            raise ValidationException(
                f'نوع {label} ({ext or "غير معروف"}) غير مسموح به. الامتدادات المسموحة: {", ".join(sorted(allowed_exts))}.'
            )
        size = getattr(uploaded_file, 'size', 0) or 0
        if size <= 0:
            raise ValidationException(f'ملف {label} المرفق فارغ.')
        if size > cls.MAX_ATTACHMENT_MB * 1024 * 1024:
            raise ValidationException(
                f'حجم {label} يتجاوز الحد الأقصى المسموح به ({cls.MAX_ATTACHMENT_MB} ميجابايت).'
            )
        if ext == '.pdf' and hasattr(uploaded_file, 'read'):
            pos = uploaded_file.tell() if hasattr(uploaded_file, 'tell') else 0
            header = uploaded_file.read(5)
            if hasattr(uploaded_file, 'seek'):
                uploaded_file.seek(pos)
            if isinstance(header, bytes) and not header.startswith(b'%PDF-'):
                raise ValidationException(f'ملف PDF المرفق ({label}) غير صالح (توقيع %PDF- غير مطابق).')

    @classmethod
    @transaction.atomic
    def clone_template_to_yearly_roadmap(
        cls,
        *,
        template: RoadmapTemplate,
        academic_year_id: int,
        branch_id: Optional[int],
        actor_user,
        request=None,
    ) -> YearlyRoadmap:
        """
        WF23 & BR32:
        استنساخ قالب الخارطة الرئيسية ومراحله إلى خطة سنوية مخصصة لجامعة وسنة أكاديمية.
        """
        GPMSAccessControl.require_roles(
            actor_user,
            [
                GPMSRoleChoices.R01_ADMIN,
                GPMSRoleChoices.R02_MINISTRY,
                GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
            ],
            'إنشاء وتخصيص الخارطة السنوية محصور بإدارة الجامعة أو الإدارة المركزية.',
        )

        # التحقق من ملكية الفرع لمسؤول الجامعة (R04) — منع إنشاء خارطة عامة أو لفرع جامعة أخرى
        if not GPMSAccessControl.is_central_actor(actor_user):
            allowed_branches = GPMSAccessControl.get_user_branch_ids(actor_user)
            if not allowed_branches or branch_id is None or int(branch_id) not in allowed_branches:
                raise PermissionDenied('لا يمكنك استنساخ خارطة سنوية لفرع خارج نطاق جامعتك/كليتك أو كخارطة عامة.')

        existing = YearlyRoadmap.objects.filter(
            fk_template=template,
            fk_academic_year_id=academic_year_id,
            fk_branch_id=branch_id,
            is_deleted=False,
        ).first()
        if existing:
            raise ValidationException('توجد خطة سنوية مفعلة بالفعل لهذا القالب والسنة الأكاديمية والجامعة.')

        roadmap = YearlyRoadmap.objects.create(
            fk_template=template,
            fk_academic_year_id=int(academic_year_id),
            fk_branch_id=branch_id,
            is_customized=False,
        )

        master_phases = list(template.phases.filter(is_deleted=False).order_by('order'))
        for mp in master_phases:
            YearlyRoadmapPhase.objects.create(
                fk_yearly_roadmap=roadmap,
                fk_master_phase=mp,
                phase_label=mp.phase_label,
                title_ar=mp.title_ar,
                subtitle_ar=mp.subtitle_ar,
                description=mp.description,
                goal=mp.goal,
                technologies=mp.technologies,
                deliverables=mp.deliverables,
                icon=mp.icon,
                order=mp.order,
            )

        AuditService.log(
            actor_user=actor_user,
            action='CLONE_YEARLY_ROADMAP',
            entity_type='YearlyRoadmap',
            entity_id=roadmap.id,
            new_values={
                'template_id': template.id,
                'academic_year_id': academic_year_id,
                'branch_id': branch_id,
                'phases_count': len(master_phases),
            },
            reason='استنساخ قالب الخارطة الزمنية للعام الأكاديمي',
            branch_id=branch_id,
            request=request,
        )
        return roadmap

    @classmethod
    @transaction.atomic
    def submit_progress_update(
        cls,
        *,
        team: ProjectTeam,
        phase: YearlyRoadmapPhase,
        actor_user,
        progress_percent: int,
        description: str,
        deliverables: Optional[List[str]] = None,
        deliverable_type: int = DeliverableTypeChoices.GENERAL,
        repository_url: Optional[str] = None,
        attachment=None,
        request=None,
    ) -> TeamProgressUpdate:
        """
        WF25:
        رفع تحديث تقدم الفريق على مرحلة من مراحل الخارطة السنوية بواسطة ممثل الفريق النشط.
        """
        team = ProjectTeam.objects.select_for_update().get(pk=team.pk)
        if not GPMSAccessControl.is_central_actor(actor_user):
            student_id = GPMSAccessControl.require_team_representative(actor_user, team)
        else:
            rep = (
                team.members.filter(is_representative=True, is_deleted=False).first()
                or team.members.filter(is_deleted=False).first()
            )
            if not rep:
                raise ValidationException('لا يوجد عضو طالب نشط في الفريق لتسجيل تحديث التقدم باسمه.')
            student_id = rep.fk_student_id

        if team.status not in (TeamStatusChoices.APPROVED, TeamStatusChoices.IN_PROGRESS):
            raise ValidationException('لا يمكن رفع تحديثات التقدم إلا للفرق المعتمدة أو قيد التنفيذ.')

        # WF25 / QA-016: التحقق من أن المرحلة تتبع الخارطة السنوية لنفس السنة والفرع/أو خارطة عامة
        phase = YearlyRoadmapPhase.objects.select_related('fk_yearly_roadmap').filter(
            pk=phase.pk, is_deleted=False
        ).first()
        if not phase or not phase.fk_yearly_roadmap or phase.fk_yearly_roadmap.is_deleted:
            raise ValidationException('مرحلة الخارطة السنوية المحددة غير صالحة أو تم حذفها.')
        roadmap = phase.fk_yearly_roadmap
        if team.fk_academic_year_id and roadmap.fk_academic_year_id and roadmap.fk_academic_year_id != team.fk_academic_year_id:
            raise ValidationException(
                f'المرحلة المختارة تتبع خارطة السنة ({roadmap.fk_academic_year_id}) ولا تطابق السنة الأكاديمية للفريق ({team.fk_academic_year_id}).'
            )
        if team.fk_branch_id and roadmap.fk_branch_id and roadmap.fk_branch_id != team.fk_branch_id:
            raise ValidationException('المرحلة المختارة تتبع خارطة كلية/فرع آخر ولا تطابق فرع الفريق.')

        if not (0 <= int(progress_percent) <= 100):
            raise ValidationException('نسبة الإنجاز يجب أن تكون بين 0 و 100%.')

        cls._validate_gpms_file(attachment, cls.ALLOWED_ATTACHMENT_EXTS, label='مرفق تقرير التقدم')

        dtype = int(deliverable_type or DeliverableTypeChoices.GENERAL)
        valid_dtypes = {c[0] for c in DeliverableTypeChoices.choices}
        if dtype not in valid_dtypes:
            raise ValidationException('نوع المخرج المحدد غير صالح.')

        update = TeamProgressUpdate.objects.create(
            fk_team=team,
            fk_yearly_roadmap_phase=phase,
            fk_submitted_by_student_id=student_id,
            progress_percent=int(progress_percent),
            description=description,
            deliverable_type=dtype,
            repository_url=(repository_url or '').strip() or None,
            deliverables=deliverables or [],
            attachment=attachment,
            status=ProgressUpdateStatusChoices.PENDING_REVIEW,
        )

        AuditService.log(
            actor_user=actor_user,
            action='SUBMIT_TEAM_PROGRESS_UPDATE',
            entity_type='TeamProgressUpdate',
            entity_id=update.id,
            new_values={
                'team_id': team.id,
                'phase_id': phase.id,
                'progress_percent': update.progress_percent,
                'deliverable_type': update.deliverable_type,
            },
            reason='رفع تحديث تقدم الفريق',
            branch_id=team.fk_branch_id,
            request=request,
        )
        sup_uid = NotificationService.get_employee_user_id(team.fk_supervisor_employee_id)
        if sup_uid:
            NotificationService.notify(
                recipients=[sup_uid],
                title_ar=f'تحديث تقدم جديد من الفريق #{team.id}',
                title_en=f'New Progress Update from Team #{team.id}',
                body_ar=f'رفع الفريق #{team.id} ({update.get_deliverable_type_display()}) بنسبة إنجاز {update.progress_percent}% لمرحلة ({phase.title_ar}).',
                body_en=f'Team #{team.id} submitted a progress update ({update.progress_percent}%) for phase "{phase.title_ar}".',
                category=NotificationCategoryChoices.ROADMAP,
                severity=NotificationSeverityChoices.INFO,
                action_route='gpms-yearly-roadmaps',
                entity_type='TeamProgressUpdate',
                entity_id=update.id,
            )
        return update

    @classmethod
    @transaction.atomic
    def review_progress_update(
        cls,
        *,
        progress_update: TeamProgressUpdate,
        actor_user,
        status: int,
        supervisor_feedback: str = '',
        request=None,
    ) -> TeamProgressUpdate:
        """
        WF25:
        مراجعة المشرف الأكاديمي المعين لتحديث تقدم الفريق.
        """
        progress_update = (
            TeamProgressUpdate.objects.select_for_update()
            .select_related('fk_team')
            .get(pk=progress_update.pk)
        )
        team = progress_update.fk_team

        if not GPMSAccessControl.is_central_actor(actor_user):
            emp_id = GPMSAccessControl.require_assigned_supervisor(actor_user, team)
        else:
            from .ums_queries import UMSDataService
            emp_dto = UMSDataService.get_employee_by_user(actor_user)
            emp_id = team.fk_supervisor_employee_id or (emp_dto.employee_id if emp_dto else None)

        if progress_update.status in (
            ProgressUpdateStatusChoices.APPROVED,
            ProgressUpdateStatusChoices.REJECTED,
        ):
            raise ValidationException(
                'تمت مراجعة واعتماد/رفض تحديث التقدم هذا نهائياً ولا يمكن إعادة مراجعته.'
            )

        status = int(status)
        if status not in (
            ProgressUpdateStatusChoices.APPROVED,
            ProgressUpdateStatusChoices.CHANGES_REQUESTED,
            ProgressUpdateStatusChoices.REJECTED,
        ):
            raise ValidationException('قرار مراجعة التقدم غير صالح.')

        if status in (ProgressUpdateStatusChoices.CHANGES_REQUESTED, ProgressUpdateStatusChoices.REJECTED):
            if not supervisor_feedback or not str(supervisor_feedback).strip():
                raise ValidationException('يجب كتابة ملاحظات المشرف عند طلب الاستكمال أو الرفض.')

        progress_update.status = status
        progress_update.supervisor_feedback = supervisor_feedback or ''
        progress_update.fk_reviewed_by_employee_id = emp_id
        progress_update.reviewed_at = timezone.now()
        progress_update.save()

        AuditService.log(
            actor_user=actor_user,
            action='REVIEW_TEAM_PROGRESS_UPDATE',
            entity_type='TeamProgressUpdate',
            entity_id=progress_update.id,
            new_values={
                'team_id': team.id,
                'status': progress_update.status,
            },
            reason=supervisor_feedback,
            branch_id=team.fk_branch_id,
            request=request,
        )
        NotificationService.notify(
            recipients=NotificationService.get_team_member_user_ids(team),
            title_ar='مراجعة المشرف لتحديث التقدم',
            title_en='Progress Update Reviewed',
            body_ar=f'قام المشرف بمراجعة تحديث التقدم الخاص بالفريق #{team.id}: {progress_update.get_status_display()}.',
            body_en=f'Your supervisor reviewed Team #{team.id} progress update.',
            category=NotificationCategoryChoices.ROADMAP,
            severity=(
                NotificationSeverityChoices.SUCCESS
                if progress_update.status == ProgressUpdateStatusChoices.APPROVED
                else NotificationSeverityChoices.WARNING
            ),
            action_route='gpms-yearly-roadmaps',
            entity_type='TeamProgressUpdate',
            entity_id=progress_update.id,
        )
        return progress_update

    @classmethod
    @transaction.atomic
    def complete_and_archive_project(
        cls,
        *,
        team: ProjectTeam,
        actor_user,
        outcome_summary: str,
        recommendations: str = '',
        methodologies: Optional[List[str]] = None,
        final_score=None,
        summary_file=None,
        fk_thesis_id: Optional[int] = None,
        request=None,
    ) -> ExecutedProject:
        """
        WF26 & BR31:
        إتمام تنفيذ المشروع وأرشفته في سجل المشاريع المنفذة (ExecutedProject)
        مع حفظ لقطة كاملة لأعضاء الفريق والمشرف وخطة المشروع المعتمدة.
        """
        team = ProjectTeam.objects.select_for_update().select_related('fk_project').get(pk=team.pk)

        if not GPMSAccessControl.is_central_actor(actor_user):
            GPMSAccessControl.require_department_head_for_section(
                actor_user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
            )

        if team.status == TeamStatusChoices.COMPLETED:
            raise ValidationException('تم إتمام وأرشفة هذا المشروع مسبقاً ولا يمكن تكرار العملية.')

        if team.status not in (TeamStatusChoices.IN_PROGRESS, TeamStatusChoices.APPROVED):
            raise ValidationException('لا يمكن إتمام وأرشفة المشروع إلا لفريق معتمد أو قيد التنفيذ.')

        if ExecutedProject.objects.filter(fk_team=team, is_deleted=False).exists():
            raise ValidationException('يوجد سجل أرشيف مكتمل بالفعل لهذا الفريق ولا يمكن تكرار الأرشفة.')

        if not team.fk_supervisor_employee_id:
            raise ValidationException('لا يمكن إتمام المشروع وأرشفته قبل تعيين المشرف الأكاديمي للفريق.')

        proposal = StudentProposal.objects.filter(fk_team=team, is_deleted=False).first()
        if not proposal:
            raise ValidationException(
                'لا يمكن إتمام المشروع وأرشفته لعدم وجود خطة مشروع مسجلة ومعتمدة نهائياً للفريق (WF26).'
            )
        if proposal.status != ProposalStatusChoices.FINAL_APPROVED:
            raise ValidationException(
                'لا يمكن إتمام المشروع وأرشفته قبل الحصول على الاعتماد النهائي لخطة المشروع (FINAL_APPROVED).'
            )

        if final_score is not None and str(final_score).strip() != '':
            from decimal import Decimal, InvalidOperation
            try:
                score_val = Decimal(str(final_score))
            except (InvalidOperation, ValueError, TypeError):
                raise ValidationException('قيمة الدرجة النهائية غير صالحة.')
            if score_val < Decimal('0') or score_val > Decimal('100'):
                raise ValidationException('الدرجة النهائية يجب أن تكون بين 0 و 100.')
            final_score = score_val
        else:
            final_score = None

        snapshot = ProposalService.build_team_snapshot(team)
        if not snapshot:
            raise ValidationException('لا يمكن أرشفة مشروع لفريق لا يحتوي على أعضاء نشطين.')

        title = (proposal.title or '').strip() or team.fk_project.title

        all_mgr = getattr(ExecutedProject.objects, 'all_objects', None)
        soft_deleted_exec = (
            all_mgr().filter(fk_team=team, is_deleted=True).first()
            if callable(all_mgr)
            else ExecutedProject.objects.filter(fk_team=team, is_deleted=True).first()
        )
        exec_fields = {
            'fk_proposal': proposal,
            'fk_suggested_project': team.fk_project,
            'fk_branch_id': team.fk_branch_id,
            'fk_academic_year_id': team.fk_academic_year_id,
            'fk_section_id': team.fk_section_id,
            'fk_supervisor_employee_id': team.fk_supervisor_employee_id,
            'fk_thesis_id': fk_thesis_id,
            'title': title,
            'team_members_snapshot': snapshot,
            'methodologies': methodologies or [],
            'status': ExecutedProjectStatusChoices.COMPLETED,
            'outcome_summary': outcome_summary or '',
            'recommendations': recommendations or '',
            'final_score': final_score,
            'completed_at': timezone.now(),
        }
        if soft_deleted_exec:
            for k, v in exec_fields.items():
                setattr(soft_deleted_exec, k, v)
            soft_deleted_exec.is_deleted = False
            soft_deleted_exec.save()
            executed = soft_deleted_exec
        else:
            executed = ExecutedProject.objects.create(fk_team=team, **exec_fields)
        if summary_file:
            cls._validate_gpms_file(summary_file, cls.ALLOWED_SUMMARY_EXTS, label='ملف ملخص المشروع المنفذ')
            executed.summary_file = summary_file
            executed.save(update_fields=['summary_file'])

        now_ts = timezone.now()
        team.status = TeamStatusChoices.COMPLETED
        team.version = (team.version or 1) + 1
        team.save(update_fields=['status', 'version'])

        # تحرير عضويات الطلاب المكتملين إلى COMPLETED حتى لا يبقوا محجوزين بقيد BR12
        team.members.filter(
            status=MemberStatusChoices.ACTIVE,
            is_deleted=False,
        ).update(
            status=MemberStatusChoices.COMPLETED,
            left_at=now_ts,
        )

        # إلغاء أي طلبات انضمام أو انسحاب معلقة متبقية عند إتمام المشروع
        TeamJoinRequest.objects.filter(
            fk_team=team,
            status=JoinRequestStatusChoices.PENDING,
            is_deleted=False,
        ).update(
            status=JoinRequestStatusChoices.CANCELLED,
            fk_reviewed_by=actor_user if getattr(actor_user, 'is_authenticated', False) else None,
            reviewed_at=now_ts,
            decision_reason='تم إلغاء الطلب تلقائياً لإتمام وأرشفة المشروع.',
        )
        TeamWithdrawalRequest.objects.filter(
            fk_team=team,
            status=WithdrawalRequestStatusChoices.PENDING,
            is_deleted=False,
        ).update(
            status=WithdrawalRequestStatusChoices.CANCELLED,
            fk_reviewed_by=actor_user if getattr(actor_user, 'is_authenticated', False) else None,
            reviewed_at=now_ts,
            decision_reason='تم إلغاء الطلب تلقائياً لإتمام وأرشفة المشروع.',
        )

        AuditService.log(
            actor_user=actor_user,
            action='COMPLETE_AND_ARCHIVE_PROJECT',
            entity_type='ExecutedProject',
            entity_id=executed.id,
            new_values={
                'team_id': team.id,
                'executed_project_id': executed.id,
                'final_score': str(final_score) if final_score is not None else None,
            },
            reason='إتمام تنفيذ المشروع وأرشفته رسمياً',
            branch_id=team.fk_branch_id,
            request=request,
        )
        member_uids = NotificationService.get_team_member_user_ids(team, include_completed=True)
        sup_uid = NotificationService.get_employee_user_id(team.fk_supervisor_employee_id)
        NotificationService.notify(
            recipients=member_uids + ([sup_uid] if sup_uid else []),
            title_ar=f'تم إتمام وأرشفة المشروع ({executed.title})',
            title_en='Project Completed & Archived',
            body_ar=f'مبارك! تم إتمام وأرشفة مشروع الفريق #{team.id} في سجل المشاريع المنفذة رسمياً.',
            body_en=f'Project "{executed.title}" for Team #{team.id} has been completed and archived.',
            category=NotificationCategoryChoices.ROADMAP,
            severity=NotificationSeverityChoices.SUCCESS,
            action_route='gpms-executed-projects',
            entity_type='ExecutedProject',
            entity_id=executed.id,
        )
        return executed
