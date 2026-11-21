"""
gpms/services/execution_service.py
خدمة إدارة الخارطة السنوية، تتبع تقدم الفرق على المراحل، وإتمام وأرشفة المشاريع المنفذة
تطبق القواعد: BR31–BR32 والمسارات: WF23–WF26.
"""
from typing import Dict, Any, Optional, List
from django.db import transaction
from django.utils import timezone
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from gpms.models import (
    RoadmapTemplate,
    YearlyRoadmap,
    YearlyRoadmapPhase,
    ProjectTeam,
    TeamProgressUpdate,
    ExecutedProject,
    StudentProposal,
)
from gpms.choices import (
    GPMSRoleChoices,
    TeamStatusChoices,
    ProposalStatusChoices,
    ProgressUpdateStatusChoices,
    ExecutedProjectStatusChoices,
)
from gpms.permissions import GPMSAccessControl
from .audit_service import AuditService
from .proposal_service import ProposalService


class ExecutionService:
    """الخدمة المركزية للخرائط السنوية وتتبع التنفيذ وأرشفة المشاريع المكتملة"""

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
            rep = team.members.filter(is_representative=True, is_deleted=False).first()
            student_id = rep.fk_student_id if rep else actor_user.id

        if team.status not in (TeamStatusChoices.APPROVED, TeamStatusChoices.IN_PROGRESS):
            raise ValidationException('لا يمكن رفع تحديثات التقدم إلا للفرق المعتمدة أو قيد التنفيذ.')

        if not (0 <= int(progress_percent) <= 100):
            raise ValidationException('نسبة الإنجاز يجب أن تكون بين 0 و 100%.')

        update = TeamProgressUpdate.objects.create(
            fk_team=team,
            fk_yearly_roadmap_phase=phase,
            fk_submitted_by_student_id=student_id,
            progress_percent=int(progress_percent),
            description=description,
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
            },
            reason='رفع تحديث تقدم الفريق',
            branch_id=team.fk_branch_id,
            request=request,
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
            emp_id = team.fk_supervisor_employee_id or actor_user.id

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
        مع حفظ لقطة كاملة لأعضاء الفريق والمشرف والبروبوزل المعتمد.
        """
        team = ProjectTeam.objects.select_for_update().select_related('fk_project').get(pk=team.pk)

        if not GPMSAccessControl.is_central_actor(actor_user):
            GPMSAccessControl.require_department_head_for_section(
                actor_user, team.fk_section_id, branch_id=team.fk_branch_id
            )

        if team.status not in (TeamStatusChoices.IN_PROGRESS, TeamStatusChoices.APPROVED):
            raise ValidationException('لا يمكن إتمام وأرشفة المشروع إلا لفريق معتمد أو قيد التنفيذ.')

        proposal = StudentProposal.objects.filter(fk_team=team, is_deleted=False).first()
        if proposal and proposal.status != ProposalStatusChoices.FINAL_APPROVED:
            raise ValidationException(
                'لا يمكن إتمام المشروع وأرشفته قبل الحصول على الاعتماد النهائي للبروبوزل (FINAL_APPROVED).'
            )

        snapshot = ProposalService.build_team_snapshot(team)
        title = (proposal.title if proposal else None) or team.fk_project.title

        executed, _ = ExecutedProject.objects.update_or_create(
            fk_team=team,
            defaults={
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
            },
        )
        if summary_file:
            executed.summary_file = summary_file
            executed.save(update_fields=['summary_file'])

        team.status = TeamStatusChoices.COMPLETED
        team.version = (team.version or 1) + 1
        team.save(update_fields=['status', 'version'])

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
        return executed
