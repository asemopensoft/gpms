"""
gpms/services/team_service.py
منطق الأعمال للفرق: إنشاء الفريق، الانضمام المباشر، رفع الفريق للاعتماد، تحديد القسم المسؤول،
اعتماد الفريق وتعيين المشرف، طلبات الانضمام (FIFO)، والانسحاب قبل/بعد الاعتماد.
يطبق القواعد: BR12–BR24, BR38 والمسارات: WF07–WF11, WF17–WF19.
"""
from datetime import timedelta
from typing import Optional, Set
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from gpms.models import (
    SuggestedProject,
    ProjectTeam,
    TeamMember,
    TeamJoinRequest,
    TeamWithdrawalRequest,
    TeamInvitation,
    TeamDecisionLog,
    StudentProposal,
    YearlyRoadmap,
)
from gpms.choices import (
    GPMSRoleChoices,
    TeamStatusChoices,
    MemberStatusChoices,
    JoinRequestStatusChoices,
    WithdrawalRequestStatusChoices,
    InvitationStatusChoices,
    DecisionChoices,
    ProposalStatusChoices,
    NotificationCategoryChoices,
    NotificationSeverityChoices,
)
from gpms.permissions import GPMSAccessControl
from .audit_service import AuditService
from .notification_service import NotificationService
from .settings_service import SettingsService
from .ums_bridge import UMSIntegrationBridge
from .eligibility_service import EligibilityService


class TeamService:
    """الخدمة المركزية الموحدة لإدارة الفرق الأكاديمية وعضويات الطلاب"""

    PRE_APPROVAL_STATUSES = {
        TeamStatusChoices.FORMING,
        TeamStatusChoices.PENDING_SECTION,
        TeamStatusChoices.PENDING_APPROVAL,
    }

    POST_APPROVAL_ACTIVE_STATUSES = {
        TeamStatusChoices.APPROVED,
        TeamStatusChoices.IN_PROGRESS,
    }

    @classmethod
    def _resolve_active_member_sections(cls, team: ProjectTeam) -> Set[int]:
        student_ids = list(
            team.members.filter(
                status=MemberStatusChoices.ACTIVE,
                is_deleted=False,
            ).values_list('fk_student_id', flat=True)
        )
        students_map = UMSIntegrationBridge.get_students_map(student_ids)
        sections: Set[int] = set()
        for sid in student_ids:
            dto = students_map.get(sid)
            if dto and dto.section_id:
                sections.add(dto.section_id)
        return sections

    @classmethod
    def _advance_team_from_forming(cls, team: ProjectTeam, actor_user=None):
        """
        تحويل الفريق من FORMING إلى المسار المناسب حسب تخصصات/أقسام الأعضاء:
        - إذا كان جميع الأعضاء النشطين من قسم علمي واحد: ينتقل مباشرة إلى PENDING_APPROVAL مع تعيين القسم.
        - إذا كان الأعضاء من عدة أقسام علمية: ينتقل إلى PENDING_SECTION بانتظار تحديد القسم المسؤول من إدارة الجامعة (BR16 / WF10).
        """
        sections = cls._resolve_active_member_sections(team)
        if len(sections) > 1:
            team.status = TeamStatusChoices.PENDING_SECTION
            team.fk_section_id = None
            team.requires_policy_review = True
        else:
            team.status = TeamStatusChoices.PENDING_APPROVAL
            if len(sections) == 1:
                team.fk_section_id = next(iter(sections))
            team.requires_policy_review = False
        team.version = (team.version or 1) + 1
        team.save()

    @classmethod
    def _ensure_representative_continuity(cls, team: ProjectTeam) -> Optional[TeamMember]:
        """
        BR24: ضمان استمرارية وجود ممثل نشط للفريق؛ عند انسحاب الممثل تنتقل الصفة تلقائياً لأقدم عضو نشط.
        """
        current_rep = team.members.filter(
            status=MemberStatusChoices.ACTIVE,
            is_representative=True,
            is_deleted=False,
        ).first()
        if current_rep:
            return current_rep

        oldest_active = (
            team.members.filter(
                status=MemberStatusChoices.ACTIVE,
                is_deleted=False,
            )
            .order_by('joined_at', 'id')
            .first()
        )
        if oldest_active:
            oldest_active.is_representative = True
            oldest_active.save(update_fields=['is_representative'])
        return oldest_active

    @classmethod
    @transaction.atomic
    def transfer_representative(
        cls,
        *,
        team: ProjectTeam,
        new_representative_member_id: int,
        actor_user,
        reason: str = '',
        request=None,
    ) -> ProjectTeam:
        """
        QA-019 / BR24:
        نقل صفة ممثل الفريق طوعياً إلى عضو نشط آخر في نفس الفريق بواسطة الممثل الحالي أو الإدارة.
        """
        team = ProjectTeam.objects.select_for_update().get(pk=team.pk)
        if team.status in (TeamStatusChoices.REJECTED, TeamStatusChoices.ARCHIVED, TeamStatusChoices.COMPLETED):
            raise ValidationException('لا يمكن نقل صفة ممثل الفريق في الحالة الحالية للفريق.')

        if not GPMSAccessControl.is_central_actor(actor_user):
            GPMSAccessControl.require_team_representative(actor_user, team)

        target = TeamMember.objects.select_for_update().filter(
            pk=new_representative_member_id,
            fk_team=team,
            status=MemberStatusChoices.ACTIVE,
            is_deleted=False,
        ).first()
        if not target:
            raise ValidationException('العضو المختار ليس عضواً نشطاً في هذا الفريق.')
        if target.is_representative:
            raise ValidationException('العضو المختار هو ممثل الفريق الحالي بالفعل.')

        old_rep = team.members.filter(
            status=MemberStatusChoices.ACTIVE,
            is_representative=True,
            is_deleted=False,
        ).first()

        team.members.filter(is_representative=True, is_deleted=False).update(is_representative=False)
        target.is_representative = True
        target.save(update_fields=['is_representative'])

        AuditService.log(
            actor_user=actor_user,
            action='TRANSFER_TEAM_REPRESENTATIVE',
            entity_type='ProjectTeam',
            entity_id=team.id,
            old_values={'representative_student_id': old_rep.fk_student_id if old_rep else None},
            new_values={'representative_student_id': target.fk_student_id},
            reason=reason or 'نقل صفة ممثل الفريق إلى عضو نشط آخر',
            branch_id=team.fk_branch_id,
            request=request,
        )
        return team

    # ─────────────────────────────────────────────────────────────────────────
    # 1. تكوين الفريق والانضمام المباشر ورفع الفريق للاعتماد (WF07, WF08, WF09)
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    @transaction.atomic
    def create_team_by_student(
        cls,
        *,
        project: SuggestedProject,
        actor_user,
        student_id: Optional[int] = None,
        request=None,
    ) -> ProjectTeam:
        """
        WF07 & BR12–BR13:
        إنشاء فريق جديد على مشروع منشور من قبل طالب مؤهل، وتعيينه ممثلاً للفريق تلقائياً.
        """
        target_user_or_id = student_id if (student_id and GPMSAccessControl.is_central_actor(actor_user)) else actor_user
        student_dto = EligibilityService.require_eligible_student(target_user_or_id)

        project = SuggestedProject.objects.select_for_update().get(pk=project.pk)
        EligibilityService.check_project_eligibility(student_dto, project)
        EligibilityService.check_no_active_membership(student_dto.student_id, lock=True)

        team = ProjectTeam.objects.create(
            fk_project=project,
            fk_branch_id=student_dto.branch_id,
            fk_section_id=student_dto.section_id,
            fk_academic_year_id=student_dto.academic_year_id or SettingsService.get_current_academic_year_id(branch_id=student_dto.branch_id),
            min_size_at_creation=project.min_team_size,
            capacity_snapshot=project.max_team_size,
            status=TeamStatusChoices.FORMING,
            version=1,
        )

        TeamMember.objects.create(
            fk_team=team,
            fk_student_id=student_dto.student_id,
            fk_student_batch_id=student_dto.student_batch_id,
            status=MemberStatusChoices.ACTIVE,
            is_representative=True,
            joined_at=timezone.now(),
        )

        # إذا كان الحد الأقصى للفريق = 1، يُرفع تلقائياً للاعتماد
        if team.capacity_snapshot <= 1:
            cls._advance_team_from_forming(team, actor_user=actor_user)

        AuditService.log(
            actor_user=actor_user,
            action='CREATE_TEAM',
            entity_type='ProjectTeam',
            entity_id=team.id,
            new_values={
                'project_id': project.id,
                'representative_student_id': student_dto.student_id,
                'status': team.status,
            },
            reason='تشكيل فريق مشروع جديد بواسطة الطالب',
            branch_id=team.fk_branch_id,
            request=request,
        )
        return team

    @classmethod
    @transaction.atomic
    def direct_join_team(
        cls,
        *,
        team: ProjectTeam,
        actor_user,
        student_id: Optional[int] = None,
        request=None,
    ) -> TeamMember:
        """
        WF08 & BR14–BR15:
        الانضمام المباشر للفريق أثناء مرحلة التشكيل (FORMING) دون الحاجة لطلب انضمام،
        مع التحويل التلقائي للاعتماد عند الوصول للحد الأقصى (capacity_snapshot).
        """
        team = ProjectTeam.objects.select_for_update().select_related('fk_project').get(pk=team.pk)
        if team.status != TeamStatusChoices.FORMING:
            raise ValidationException(
                'الانضمام المباشر متاح فقط للفرق التي في مرحلة التشكيل (FORMING). يمكنك تقديم طلب انضمام رسمي (BR14/BR18).'
            )

        target_user_or_id = student_id if (student_id and GPMSAccessControl.is_central_actor(actor_user)) else actor_user
        student_dto = EligibilityService.require_eligible_student(target_user_or_id)
        EligibilityService.check_team_compatibility(student_dto, team, lock_membership=True)

        # P2: فحص سياسة إلزامية الدعوة المسبقة عند الانضمام المباشر (REQUIRE_TEAM_INVITATION)
        matched_invitation = None
        if (
            not GPMSAccessControl.is_central_actor(actor_user)
            and SettingsService.get_bool(SettingsService.KEY_REQUIRE_TEAM_INVITATION, branch_id=team.fk_branch_id)
        ):
            matched_invitation = TeamInvitation.objects.select_for_update().filter(
                fk_team=team,
                fk_invited_student_id=student_dto.student_id,
                status=InvitationStatusChoices.PENDING,
                is_deleted=False,
            ).first()
            if not matched_invitation:
                raise ValidationException(
                    'سياسة الجامعة الحالية تتطلب وجود دعوة انضمام نشطة من ممثل الفريق قبل الانضمام المباشر.'
                )

        has_rep = team.members.filter(
            status=MemberStatusChoices.ACTIVE,
            is_representative=True,
            is_deleted=False,
        ).exists()

        existing_member = TeamMember.objects.filter(
            fk_team=team,
            fk_student_id=student_dto.student_id,
        ).first()

        if existing_member:
            existing_member.status = MemberStatusChoices.ACTIVE
            existing_member.fk_student_batch_id = student_dto.student_batch_id
            existing_member.is_representative = not has_rep
            existing_member.is_deleted = False
            existing_member.joined_at = timezone.now()
            existing_member.left_at = None
            existing_member.save()
            member = existing_member
        else:
            member = TeamMember.objects.create(
                fk_team=team,
                fk_student_id=student_dto.student_id,
                fk_student_batch_id=student_dto.student_batch_id,
                status=MemberStatusChoices.ACTIVE,
                is_representative=not has_rep,
                joined_at=timezone.now(),
            )

        # BR15: عند اكتمال الحد الأقصى ينتقل الفريق تلقائياً إلى مسار الاعتماد
        if team.active_members_count >= team.capacity_snapshot:
            cls._advance_team_from_forming(team, actor_user=actor_user)

        if matched_invitation is not None:
            matched_invitation.status = InvitationStatusChoices.ACCEPTED
            matched_invitation.responded_at = timezone.now()
            matched_invitation.save(update_fields=['status', 'responded_at'])

        AuditService.log(
            actor_user=actor_user,
            action='DIRECT_JOIN_TEAM',
            entity_type='ProjectTeam',
            entity_id=team.id,
            new_values={
                'student_id': student_dto.student_id,
                'active_members_count': team.active_members_count,
                'team_status': team.status,
            },
            reason='انضمام مباشر للفريق أثناء التشكيل',
            branch_id=team.fk_branch_id,
            request=request,
        )
        return member

    @classmethod
    @transaction.atomic
    def submit_team_for_approval(
        cls,
        *,
        team: ProjectTeam,
        actor_user,
        request=None,
    ) -> ProjectTeam:
        """
        WF09 & BR15:
        رفع الفريق للاعتماد يدوياً من قبل ممثل الفريق بعد تحقيق الحد الأدنى للأعضاء (min_size_at_creation).
        """
        team = ProjectTeam.objects.select_for_update().select_related('fk_project').get(pk=team.pk)
        if not GPMSAccessControl.is_central_actor(actor_user):
            GPMSAccessControl.require_team_representative(actor_user, team)

        if team.status != TeamStatusChoices.FORMING:
            raise ValidationException('الفريق ليس في مرحلة التشكيل (FORMING).')

        active_count = team.active_members_count
        if active_count < team.min_size_at_creation:
            raise ValidationException(
                f'لا يمكن رفع الفريق للاعتماد قبل استيفاء الحد الأدنى للأعضاء ({team.min_size_at_creation})؛ '
                f'العدد الحالي ({active_count}) (BR15).'
            )

        old_status = team.status
        cls._advance_team_from_forming(team, actor_user=actor_user)

        AuditService.log(
            actor_user=actor_user,
            action='SUBMIT_TEAM_FOR_APPROVAL',
            entity_type='ProjectTeam',
            entity_id=team.id,
            old_values={'status': old_status},
            new_values={'status': team.status, 'fk_section_id': team.fk_section_id},
            reason='رفع الفريق للاعتماد بعد تحقيق الحد الأدنى',
            branch_id=team.fk_branch_id,
            request=request,
        )
        return team

    # ─────────────────────────────────────────────────────────────────────────
    # 2. تحديد القسم المسؤول واعتماد/رفض الفريق (WF10, WF11, BR16, BR17, BR38)
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    @transaction.atomic
    def assign_responsible_section(
        cls,
        *,
        team: ProjectTeam,
        actor_user,
        section_id: int,
        reason: str = '',
        request=None,
    ) -> ProjectTeam:
        """
        WF10 & BR16:
        تحديد القسم العلمي المسؤول عن فريق متعدد التخصصات/الأقسام من قبل إدارة الجامعة (R04)
        أو الإدارة المركزية، بشرط أن يكون القسم المختار من ضمن أقسام أعضاء الفريق النشطين.
        """
        GPMSAccessControl.require_roles(
            actor_user,
            [
                GPMSRoleChoices.R01_ADMIN,
                GPMSRoleChoices.R02_MINISTRY,
                GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
            ],
            'تحديد القسم العلمي المسؤول محصور بمسؤول الجامعة (R04) أو الإدارة المركزية فقط (BR16).',
        )

        team = ProjectTeam.objects.select_for_update().get(pk=team.pk)
        if not GPMSAccessControl.is_central_actor(actor_user):
            allowed_branches = GPMSAccessControl.get_user_branch_ids(actor_user)
            if not allowed_branches or (team.fk_branch_id and team.fk_branch_id not in allowed_branches):
                raise PermissionDenied('لا يمكنك تحديد القسم لفريق خارج نطاق جامعتك.')

        if team.status not in (TeamStatusChoices.PENDING_SECTION, TeamStatusChoices.PENDING_APPROVAL):
            raise ValidationException('تحديد القسم المسؤول متاح فقط للفرق التي بانتظار تحديد القسم أو الاعتماد.')

        section_id = int(section_id)
        member_sections = cls._resolve_active_member_sections(team)
        if member_sections and section_id not in member_sections:
            raise ValidationException(
                f'القسم العلمي المختار (#{section_id}) يجب أن يكون أحد الأقسام الممثلة في أعضاء الفريق النشطين '
                f'{sorted(list(member_sections))} (BR16).'
            )

        old_status = team.status
        old_section = team.fk_section_id
        team.fk_section_id = section_id
        team.status = TeamStatusChoices.PENDING_APPROVAL
        team.requires_policy_review = False
        team.version = (team.version or 1) + 1
        team.save()

        TeamDecisionLog.objects.create(
            fk_team=team,
            decision=DecisionChoices.APPROVED,
            reason=reason or f'تحديد القسم العلمي المسؤول #{section_id}',
            fk_actor=actor_user,
        )

        AuditService.log(
            actor_user=actor_user,
            action='ASSIGN_TEAM_SECTION',
            entity_type='ProjectTeam',
            entity_id=team.id,
            old_values={'status': old_status, 'fk_section_id': old_section},
            new_values={'status': team.status, 'fk_section_id': team.fk_section_id},
            reason=reason or f'تعيين القسم المسؤول #{section_id}',
            branch_id=team.fk_branch_id,
            request=request,
        )
        return team

    @classmethod
    @transaction.atomic
    def approve_team(
        cls,
        team: ProjectTeam,
        actor_user_id: int,
        supervisor_employee_id: int,
        reason: str = '',
        actor_user=None,
        request=None,
    ) -> ProjectTeam:
        """
        WF11, BR17, BR38:
        اعتماد الفريق وتعيين المشرف الأكاديمي في عملية ذرية واحدة بواسطة رئيس القسم المسؤول (R05).
        يفك حجب خطة المشروع المرتبطة (WAITING_TEAM_APPROVAL -> PENDING_SUPERVISOR_REVIEW).
        """
        from OpenSoftCoreV41.usermanager.models.User import User

        user = actor_user or User.objects.filter(id=actor_user_id).first()
        team = ProjectTeam.objects.select_for_update().select_related('fk_project').get(pk=team.pk)

        if team.status != TeamStatusChoices.PENDING_APPROVAL:
            raise ValidationException(
                f'لا يمكن اعتماد الفريق إلا في حالة بانتظار الاعتماد (الحالة الحالية: {team.get_status_display()}).'
            )

        # التحقق من صلاحية رئيس القسم المختص (أو المدير العام)
        if user and not GPMSAccessControl.is_central_actor(user):
            GPMSAccessControl.require_department_head_for_section(
                user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
            )

        if not supervisor_employee_id:
            raise ValidationException('لا يمكن اعتماد الفريق بدون تعيين مشرف أكاديمي (BR17).')

        supervisor_employee_id = int(supervisor_employee_id)
        if not UMSIntegrationBridge.is_valid_supervisor(supervisor_employee_id, branch_id=team.fk_branch_id):
            raise ValidationException(
                f'المعرف المحدد (#{supervisor_employee_id}) لا يعود لمشرف أكاديمي مؤهل في هذه الجامعة.'
            )

        # التحقق من الحد الأقصى للفرق النشطة لكل مشرف (MAX_TEAMS_PER_SUPERVISOR)
        max_teams_limit = SettingsService.get_max_teams_per_supervisor(branch_id=team.fk_branch_id)
        active_counts = UMSIntegrationBridge.get_supervisor_active_team_counts()
        current_load = active_counts.get(supervisor_employee_id, 0)
        if current_load >= max_teams_limit:
            raise ValidationException(
                f'تجاوز المشرف الأكاديمي (#{supervisor_employee_id}) الحد الأقصى للفرق النشطة المسموح بها ({max_teams_limit}).'
            )

        active_count = team.active_members_count
        if active_count < team.min_size_at_creation:
            raise ValidationException(
                f'عدد أعضاء الفريق النشطين ({active_count}) أقل من الحد الأدنى المطلوب ({team.min_size_at_creation}).'
            )

        old_status = team.status
        team.status = TeamStatusChoices.APPROVED
        team.fk_supervisor_employee_id = supervisor_employee_id
        team.fk_approved_by_id = actor_user_id
        team.approved_at = timezone.now()
        team.decision_reason = reason or 'تم اعتماد الفريق وتعيين المشرف الأكاديمي'
        team.version = (team.version or 1) + 1
        team.save()

        TeamDecisionLog.objects.create(
            fk_team=team,
            decision=DecisionChoices.APPROVED,
            reason=reason or 'اعتماد الفريق وتعيين المشرف',
            fk_actor_id=actor_user_id,
            fk_supervisor_employee_id=supervisor_employee_id,
        )

        # WF13 / BR26: تحويل خطة المشروع المنتظرة إلى مراجعة المشرف تلقائياً
        proposal = StudentProposal.objects.select_for_update().filter(
            fk_team=team,
            is_deleted=False,
        ).first()
        if proposal and proposal.status == ProposalStatusChoices.WAITING_TEAM_APPROVAL:
            proposal.status = ProposalStatusChoices.PENDING_SUPERVISOR_REVIEW
            proposal.save(update_fields=['status'])

        AuditService.log(
            actor_user=user,
            actor_user_id=actor_user_id,
            action='APPROVE_TEAM',
            entity_type='ProjectTeam',
            entity_id=team.id,
            old_values={'status': old_status},
            new_values={
                'status': team.status,
                'fk_supervisor_employee_id': supervisor_employee_id,
                'proposal_status': proposal.status if proposal else None,
            },
            reason=reason,
            branch_id=team.fk_branch_id,
            request=request,
        )
        member_uids = NotificationService.get_team_member_user_ids(team)
        sup_uid = NotificationService.get_employee_user_id(supervisor_employee_id)
        NotificationService.notify(
            recipients=member_uids + ([sup_uid] if sup_uid else []),
            title_ar=f'تم اعتماد الفريق #{team.id} وتعيين المشرف',
            title_en=f'Team #{team.id} Approved',
            body_ar=f'تم اعتماد فريق المشروع #{team.id} وتعيين المشرف الأكاديمي رسمياً.',
            body_en=f'Project Team #{team.id} has been approved and assigned a supervisor.',
            category=NotificationCategoryChoices.TEAM,
            severity=NotificationSeverityChoices.SUCCESS,
            action_route='gpms-teams',
            entity_type='ProjectTeam',
            entity_id=team.id,
        )
        return team

    @classmethod
    @transaction.atomic
    def reassign_supervisor(
        cls,
        *,
        team: ProjectTeam,
        new_supervisor_id: int,
        reason: str,
        actor_user,
        request=None,
    ) -> ProjectTeam:
        """
        إعادة تعيين المشرف الأكاديمي لفريق معتمد أو قيد التنفيذ مع التحقق من الصلاحية والحد الأقصى للفرق.
        """
        if not reason or not str(reason).strip():
            raise ValidationException('يجب تحديد مبرر إعادة تعيين المشرف الأكاديمي.')
        if not new_supervisor_id:
            raise ValidationException('يجب تحديد معرف المشرف الأكاديمي الجديد.')

        team = ProjectTeam.objects.select_for_update().get(pk=team.pk)
        if team.status not in cls.POST_APPROVAL_ACTIVE_STATUSES:
            raise ValidationException('إعادة تعيين المشرف متاحة فقط للفرق المعتمدة أو قيد التنفيذ.')

        if not GPMSAccessControl.is_central_actor(actor_user):
            roles = GPMSAccessControl.get_user_roles(actor_user)
            if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
                allowed_branches = GPMSAccessControl.get_user_branch_ids(actor_user)
                if not allowed_branches or (team.fk_branch_id and team.fk_branch_id not in allowed_branches):
                    raise PermissionDenied('لا يمكنك تعديل مشرف فريق خارج نطاق جامعتك.')
            else:
                GPMSAccessControl.require_department_head_for_section(
                    actor_user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
                )

        new_supervisor_id = int(new_supervisor_id)
        old_supervisor_id = team.fk_supervisor_employee_id
        if new_supervisor_id == old_supervisor_id:
            raise ValidationException('المشرف المختار هو المشرف الحالي للفريق بالفعل.')

        if not UMSIntegrationBridge.is_valid_supervisor(new_supervisor_id, branch_id=team.fk_branch_id):
            raise ValidationException(
                f'المعرف المحدد (#{new_supervisor_id}) لا يعود لمشرف أكاديمي مؤهل في هذه الجامعة.'
            )

        max_teams_limit = SettingsService.get_max_teams_per_supervisor(branch_id=team.fk_branch_id)
        active_counts = UMSIntegrationBridge.get_supervisor_active_team_counts()
        if active_counts.get(new_supervisor_id, 0) >= max_teams_limit:
            raise ValidationException(
                f'تجاوز المشرف الأكاديمي (#{new_supervisor_id}) الحد الأقصى للفرق النشطة المسموح بها ({max_teams_limit}).'
            )

        team.fk_supervisor_employee_id = new_supervisor_id
        team.version = (team.version or 1) + 1
        team.save(update_fields=['fk_supervisor_employee_id', 'version'])

        TeamDecisionLog.objects.create(
            fk_team=team,
            decision=DecisionChoices.APPROVED,
            reason=f'إعادة تعيين المشرف الأكاديمي: {reason}',
            fk_actor=actor_user,
            fk_supervisor_employee_id=new_supervisor_id,
        )

        AuditService.log(
            actor_user=actor_user,
            action='REASSIGN_SUPERVISOR',
            entity_type='ProjectTeam',
            entity_id=team.id,
            old_values={'fk_supervisor_employee_id': old_supervisor_id},
            new_values={'fk_supervisor_employee_id': new_supervisor_id},
            reason=reason,
            branch_id=team.fk_branch_id,
            request=request,
        )
        member_uids = NotificationService.get_team_member_user_ids(team)
        extra_uids = [
            uid for uid in (
                NotificationService.get_employee_user_id(new_supervisor_id),
                NotificationService.get_employee_user_id(old_supervisor_id),
            ) if uid
        ]
        NotificationService.notify(
            recipients=member_uids + extra_uids,
            title_ar=f'تم تغيير المشرف الأكاديمي للفريق #{team.id}',
            title_en=f'Team #{team.id} Supervisor Reassigned',
            body_ar=f'تمت إعادة تعيين المشرف الأكاديمي لفريق #{team.id}. السبب: {reason}',
            body_en=f'Academic supervisor for Team #{team.id} has been reassigned.',
            category=NotificationCategoryChoices.TEAM,
            severity=NotificationSeverityChoices.INFO,
            action_route='gpms-teams',
            entity_type='ProjectTeam',
            entity_id=team.id,
        )
        return team

    @classmethod
    @transaction.atomic
    def reject_team(
        cls,
        team: ProjectTeam,
        actor_user_id: int,
        reason: str,
        actor_user=None,
        request=None,
    ) -> ProjectTeam:
        """
        WF11:
        رفض اعتماد الفريق من قبل رئيس القسم المسؤول، وتحرير مقاعد الطلاب النشطين
        بحيث يتمكنون من الانضمام لفرق أخرى، وتحويل أي خطة مشروع معلقة إلى BLOCKED_TEAM_REJECTED.
        """
        from OpenSoftCoreV41.usermanager.models.User import User

        if not reason or not str(reason).strip():
            raise ValidationException('يجب تحديد سبب رفض الفريق.')

        user = actor_user or User.objects.filter(id=actor_user_id).first()
        team = ProjectTeam.objects.select_for_update().get(pk=team.pk)

        if team.status not in (TeamStatusChoices.PENDING_APPROVAL, TeamStatusChoices.PENDING_SECTION):
            raise ValidationException('لا يمكن رفض الفريق في حالته الحالية.')

        if user and not GPMSAccessControl.is_central_actor(user):
            if team.status == TeamStatusChoices.PENDING_APPROVAL:
                GPMSAccessControl.require_department_head_for_section(
                    user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
                )
            else:
                roles = GPMSAccessControl.get_user_roles(user)
                if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
                    allowed_branches = GPMSAccessControl.get_user_branch_ids(user)
                    if not allowed_branches or (team.fk_branch_id and team.fk_branch_id not in allowed_branches):
                        raise PermissionDenied('لا يمكنك رفض فريق خارج نطاق جامعتك.')
                else:
                    GPMSAccessControl.require_department_head_for_section(
                        user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
                    )

        old_status = team.status
        team.status = TeamStatusChoices.REJECTED
        team.decision_reason = reason
        team.version = (team.version or 1) + 1
        team.save()

        # تحرير عضويات الأعضاء النشطين حتى لا يبقوا محجوزين في فريق مرفوض
        affected_member_uids = NotificationService.get_team_member_user_ids(team)
        team.members.filter(status=MemberStatusChoices.ACTIVE, is_deleted=False).update(
            status=MemberStatusChoices.REMOVED,
            is_representative=False,
            left_at=timezone.now(),
        )

        # تحويل أي خطة مشروع غير منتهية مرتبطة بالفريق المرفوض إلى BLOCKED_TEAM_REJECTED (WF11 / QA-016)
        proposal = StudentProposal.objects.select_for_update().filter(
            fk_team=team,
            is_deleted=False,
        ).first()
        if proposal and proposal.status not in (
            ProposalStatusChoices.FINAL_APPROVED,
            ProposalStatusChoices.REJECTED,
            ProposalStatusChoices.BLOCKED_TEAM_REJECTED,
        ):
            proposal.status = ProposalStatusChoices.BLOCKED_TEAM_REJECTED
            proposal.save(update_fields=['status'])

        # إغلاق جميع طلبات الانضمام والانسحاب المعلقة على الفريق المرفوض مع حفظ سجل القرار التاريخي
        now_ts = timezone.now()
        closed_join_count = TeamJoinRequest.objects.filter(
            fk_team=team,
            status=JoinRequestStatusChoices.PENDING,
            is_deleted=False,
        ).update(
            status=JoinRequestStatusChoices.REJECTED,
            fk_reviewed_by_id=actor_user_id,
            reviewed_at=now_ts,
            decision_reason=f'تم إغلاق الطلب تلقائياً لرفض الفريق: {reason}',
        )
        closed_withdraw_count = TeamWithdrawalRequest.objects.filter(
            fk_team=team,
            status=WithdrawalRequestStatusChoices.PENDING,
            is_deleted=False,
        ).update(
            status=WithdrawalRequestStatusChoices.REJECTED,
            fk_reviewed_by_id=actor_user_id,
            reviewed_at=now_ts,
            decision_reason=f'تم إغلاق الطلب تلقائياً لرفض الفريق وتحرير جميع المقاعد: {reason}',
        )

        TeamDecisionLog.objects.create(
            fk_team=team,
            decision=DecisionChoices.REJECTED,
            reason=reason,
            fk_actor_id=actor_user_id,
        )

        AuditService.log(
            actor_user=user,
            actor_user_id=actor_user_id,
            action='REJECT_TEAM',
            entity_type='ProjectTeam',
            entity_id=team.id,
            old_values={'status': old_status},
            new_values={'status': team.status, 'proposal_status': proposal.status if proposal else None},
            reason=reason,
            branch_id=team.fk_branch_id,
            request=request,
        )
        NotificationService.notify(
            recipients=affected_member_uids,
            title_ar=f'تم رفض اعتماد الفريق #{team.id}',
            title_en=f'Team #{team.id} Rejected',
            body_ar=f'تم رفض اعتماد فريق #{team.id} وتحرير مقاعد الأعضاء. السبب: {reason}',
            body_en=f'Team #{team.id} approval was rejected. Reason: {reason}',
            category=NotificationCategoryChoices.TEAM,
            severity=NotificationSeverityChoices.ERROR,
            action_route='gpms-teams',
            entity_type='ProjectTeam',
            entity_id=team.id,
        )
        return team

    # ─────────────────────────────────────────────────────────────────────────
    # 3. الانسحاب المباشر قبل الاعتماد (WF19, BR20)
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    @transaction.atomic
    def withdraw_before_approval(
        cls,
        *,
        team: ProjectTeam,
        actor_user,
        student_id: Optional[int] = None,
        reason: str = '',
        request=None,
    ) -> ProjectTeam:
        """
        WF19 & BR20:
        الانسحاب المباشر قبل اعتماد القسم (FORMING, PENDING_SECTION, PENDING_APPROVAL):
        - يحرر المقعد فوراً دون طلب إداري.
        - ينقل صفة ممثل الفريق تلقائياً لأقدم عضو نشط متبقٍ (BR24).
        - يعيد الفريق إلى FORMING إذا نقص العدد عن الحد الأدنى، أو يحوله إلى ARCHIVED إذا خلا من الأعضاء.
        """
        team = ProjectTeam.objects.select_for_update().get(pk=team.pk)
        if team.status not in cls.PRE_APPROVAL_STATUSES:
            raise ValidationException(
                'الانسحاب المباشر متاح فقط قبل اعتماد الفريق من القسم. بعد الاعتماد يجب تقديم طلب انسحاب رسمي (BR20/BR21).'
            )

        resolved_student_id = student_id if (student_id and GPMSAccessControl.is_central_actor(actor_user)) else None
        if not resolved_student_id:
            s_dto = UMSIntegrationBridge.get_student_by_user(actor_user)
            if not s_dto:
                raise PermissionDenied('حساب المستخدم غير مرتبط بسجل طالب صالح.')
            resolved_student_id = s_dto.student_id

        member = TeamMember.objects.select_for_update().filter(
            fk_team=team,
            fk_student_id=resolved_student_id,
            status=MemberStatusChoices.ACTIVE,
            is_deleted=False,
        ).first()
        if not member:
            raise ValidationException('الطالب ليس عضواً نشطاً في هذا الفريق.')

        was_rep = member.is_representative
        member.status = MemberStatusChoices.WITHDRAWN
        member.is_representative = False
        member.left_at = timezone.now()
        member.save()

        remaining = team.active_members_count
        now_ts = timezone.now()
        if remaining == 0:
            team.status = TeamStatusChoices.ARCHIVED
            team.decision_reason = 'تم أرشفة الفريق لانسحاب جميع أعضائه قبل الاعتماد'
            team.save()

            # إلغاء طلبات الانضمام المعلقة ومعالجة البروبوزل اليتيم
            TeamJoinRequest.objects.filter(
                fk_team=team,
                status=JoinRequestStatusChoices.PENDING,
                is_deleted=False,
            ).update(
                status=JoinRequestStatusChoices.CANCELLED,
                reviewed_at=now_ts,
                decision_reason='تم إلغاء الطلب تلقائياً لأرشفة الفريق بعد انسحاب جميع أعضائه.',
            )
            proposal = StudentProposal.objects.select_for_update().filter(
                fk_team=team,
                is_deleted=False,
            ).first()
            if proposal and proposal.status in (
                ProposalStatusChoices.WAITING_TEAM_APPROVAL,
                ProposalStatusChoices.NOT_SUBMITTED,
            ):
                proposal.status = ProposalStatusChoices.BLOCKED_TEAM_REJECTED
                proposal.save(update_fields=['status'])
        else:
            if was_rep:
                cls._ensure_representative_continuity(team)

            sections = cls._resolve_active_member_sections(team)
            dropped_to_forming = False
            if remaining < team.min_size_at_creation and team.status != TeamStatusChoices.FORMING:
                team.status = TeamStatusChoices.FORMING
                dropped_to_forming = True
                if len(sections) == 1:
                    team.fk_section_id = next(iter(sections))
                    team.requires_policy_review = False
                elif len(sections) > 1:
                    team.fk_section_id = None
                    team.requires_policy_review = True
                team.save()

                TeamJoinRequest.objects.filter(
                    fk_team=team,
                    status=JoinRequestStatusChoices.PENDING,
                    is_deleted=False,
                ).update(
                    status=JoinRequestStatusChoices.CANCELLED,
                    reviewed_at=now_ts,
                    decision_reason='تم إلغاء الطلب تلقائياً لعودة الفريق إلى مرحلة التشكيل.',
                )
                proposal = StudentProposal.objects.select_for_update().filter(
                    fk_team=team,
                    is_deleted=False,
                ).first()
                if proposal and proposal.status == ProposalStatusChoices.WAITING_TEAM_APPROVAL:
                    proposal.status = ProposalStatusChoices.NOT_SUBMITTED
                    proposal.save(update_fields=['status'])
            elif not dropped_to_forming:
                # إعادة احتساب القسم وحالة المراجعة إذا انتفى شرط تعدد الأقسام بعد الانسحاب
                if len(sections) == 1 and (
                    team.requires_policy_review
                    or team.status == TeamStatusChoices.PENDING_SECTION
                    or team.fk_section_id != next(iter(sections))
                ):
                    team.fk_section_id = next(iter(sections))
                    team.requires_policy_review = False
                    if team.status == TeamStatusChoices.PENDING_SECTION:
                        team.status = TeamStatusChoices.PENDING_APPROVAL
                    team.save()

        AuditService.log(
            actor_user=actor_user,
            action='WITHDRAW_BEFORE_APPROVAL',
            entity_type='ProjectTeam',
            entity_id=team.id,
            new_values={
                'student_id': resolved_student_id,
                'remaining_members': remaining,
                'team_status': team.status,
            },
            reason=reason or 'انسحاب مباشر قبل اعتماد الفريق',
            branch_id=team.fk_branch_id,
            request=request,
        )
        return team

    # ─────────────────────────────────────────────────────────────────────────
    # 4. طلبات الانضمام بعد مرحلة التشكيل (WF17, BR18, BR19)
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    @transaction.atomic
    def submit_join_request(
        cls,
        *,
        team: ProjectTeam,
        actor_user,
        reason: str = '',
        student_id: Optional[int] = None,
        request=None,
    ) -> TeamJoinRequest:
        """
        WF17 & BR18:
        تقديم طلب انضمام رسمي لفريق خرج من مرحلة التشكيل (PENDING_SECTION, PENDING_APPROVAL, APPROVED, IN_PROGRESS)
        ولديه مقعد شاغر (< capacity_snapshot).
        """
        team = ProjectTeam.objects.select_for_update().select_related('fk_project').get(pk=team.pk)
        if team.status == TeamStatusChoices.FORMING:
            raise ValidationException(
                'الفريق لا يزال في مرحلة التشكيل (FORMING)؛ يمكنك الانضمام المباشر دون طلب انضمام (BR14).'
            )
        if team.status in (TeamStatusChoices.COMPLETED, TeamStatusChoices.ARCHIVED, TeamStatusChoices.REJECTED):
            raise ValidationException('لا يمكن تقديم طلب انضمام لفريق مكتمل أو مؤرشف أو مرفوض.')

        target_user_or_id = student_id if (student_id and GPMSAccessControl.is_central_actor(actor_user)) else actor_user
        student_dto = EligibilityService.require_eligible_student(target_user_or_id)
        EligibilityService.check_team_compatibility(student_dto, team, lock_membership=True)

        already_pending = TeamJoinRequest.objects.filter(
            fk_team=team,
            fk_student_id=student_dto.student_id,
            status=JoinRequestStatusChoices.PENDING,
            is_deleted=False,
        ).exists()
        if already_pending:
            raise ValidationException('لديك طلب انضمام معلق بالفعل لهذا الفريق.')

        join_req = TeamJoinRequest.objects.create(
            fk_team=team,
            fk_student_id=student_dto.student_id,
            fk_student_batch_id=student_dto.student_batch_id,
            reason=reason or '',
            status=JoinRequestStatusChoices.PENDING,
            submitted_at=timezone.now(),
        )

        AuditService.log(
            actor_user=actor_user,
            action='SUBMIT_JOIN_REQUEST',
            entity_type='TeamJoinRequest',
            entity_id=join_req.id,
            new_values={'team_id': team.id, 'student_id': student_dto.student_id},
            reason=reason,
            branch_id=team.fk_branch_id,
            request=request,
        )
        rep_uid = NotificationService.get_team_representative_user_id(team)
        chair_uids = NotificationService.get_branch_chairs_and_admins_user_ids(
            branch_id=team.fk_branch_id, section_id=team.fk_section_id
        )
        NotificationService.notify(
            recipients=([rep_uid] if rep_uid else []) + chair_uids,
            title_ar=f'طلب انضمام جديد للفريق #{team.id}',
            title_en=f'New Join Request for Team #{team.id}',
            body_ar=f'تقدم الطالب ({student_dto.full_name_ar}) بطلب انضمام إلى الفريق #{team.id}.',
            body_en=f'Student {student_dto.full_name_ar} submitted a join request for Team #{team.id}.',
            category=NotificationCategoryChoices.TEAM,
            severity=NotificationSeverityChoices.INFO,
            action_route='gpms-join-requests',
            entity_type='TeamJoinRequest',
            entity_id=join_req.id,
        )
        return join_req

    @classmethod
    @transaction.atomic
    def process_join_request(
        cls,
        join_request: TeamJoinRequest,
        actor_user_id: int,
        approve: bool,
        reason: str = '',
        actor_user=None,
        request=None,
    ) -> TeamJoinRequest:
        """
        WF17 & BR18–BR19:
        مراجعة طلب انضمام لفريق بواسطة رئيس القسم المسؤول حسب أسبقية التقديم (FIFO - BR19).
        """
        from OpenSoftCoreV41.usermanager.models.User import User

        user = actor_user or User.objects.filter(id=actor_user_id).first()
        join_request = (
            TeamJoinRequest.objects.select_for_update()
            .select_related('fk_team__fk_project')
            .get(pk=join_request.pk)
        )
        if join_request.status != JoinRequestStatusChoices.PENDING:
            raise ValidationException('تم البت في طلب الانضمام هذا مسبقاً.')

        team = ProjectTeam.objects.select_for_update().select_related('fk_project').get(pk=join_request.fk_team_id)

        if team.status not in (
            TeamStatusChoices.APPROVED,
            TeamStatusChoices.IN_PROGRESS,
            TeamStatusChoices.PENDING_APPROVAL,
        ):
            raise ValidationException(
                f'لا يمكن البت في طلب الانضمام لفريق في حالة ({team.get_status_display()}).'
            )

        if user and not GPMSAccessControl.is_central_actor(user):
            GPMSAccessControl.require_department_head_for_section(
                user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
            )

        if approve:
            # BR19: التحقق الصارم من أسبقية التقديم (FIFO) على نفس الفريق
            older_pending = (
                TeamJoinRequest.objects.filter(
                    fk_team=team,
                    status=JoinRequestStatusChoices.PENDING,
                    is_deleted=False,
                )
                .exclude(pk=join_request.pk)
                .filter(
                    submitted_at__lt=join_request.submitted_at
                )
                .exists()
            )
            if not older_pending:
                older_same_ts = (
                    TeamJoinRequest.objects.filter(
                        fk_team=team,
                        status=JoinRequestStatusChoices.PENDING,
                        is_deleted=False,
                        submitted_at=join_request.submitted_at,
                        id__lt=join_request.id,
                    ).exists()
                )
                older_pending = older_same_ts

            if older_pending:
                raise ValidationException(
                    'يوجد طلب انضمام أقدم معلق لهذا الفريق؛ يجب البت في الطلبات حسب أسبقية التقديم (FIFO - BR19).'
                )

            student_dto = EligibilityService.require_eligible_student(join_request.fk_student_id)
            EligibilityService.check_team_compatibility(student_dto, team, lock_membership=True)

            has_rep = team.members.filter(
                status=MemberStatusChoices.ACTIVE,
                is_representative=True,
                is_deleted=False,
            ).exists()

            existing_member = TeamMember.objects.filter(
                fk_team=team,
                fk_student_id=student_dto.student_id,
            ).first()
            if existing_member:
                existing_member.status = MemberStatusChoices.ACTIVE
                existing_member.fk_student_batch_id = student_dto.student_batch_id
                existing_member.is_representative = not has_rep
                existing_member.is_deleted = False
                existing_member.joined_at = timezone.now()
                existing_member.left_at = None
                existing_member.save()
            else:
                TeamMember.objects.create(
                    fk_team=team,
                    fk_student_id=student_dto.student_id,
                    fk_student_batch_id=student_dto.student_batch_id,
                    status=MemberStatusChoices.ACTIVE,
                    is_representative=not has_rep,
                    joined_at=timezone.now(),
                )

            join_request.status = JoinRequestStatusChoices.APPROVED
            join_request.fk_reviewed_by_id = actor_user_id
            join_request.reviewed_at = timezone.now()
            join_request.decision_reason = reason or 'تم قبول طلب الانضمام'
            join_request.save()

            # إذا امتلأ الفريق بعد هذا القبول، تُرفض بقية الطلبات المعلقة تلقائياً
            if team.is_full:
                TeamJoinRequest.objects.filter(
                    fk_team=team,
                    status=JoinRequestStatusChoices.PENDING,
                    is_deleted=False,
                ).exclude(pk=join_request.pk).update(
                    status=JoinRequestStatusChoices.REJECTED,
                    fk_reviewed_by_id=actor_user_id,
                    reviewed_at=timezone.now(),
                    decision_reason='اكتمل الحد الأقصى لأعضاء الفريق.',
                )
        else:
            if not reason or not str(reason).strip():
                raise ValidationException('يجب تحديد سبب رفض طلب الانضمام.')
            join_request.status = JoinRequestStatusChoices.REJECTED
            join_request.fk_reviewed_by_id = actor_user_id
            join_request.reviewed_at = timezone.now()
            join_request.decision_reason = reason
            join_request.save()

        AuditService.log(
            actor_user=user,
            actor_user_id=actor_user_id,
            action='PROCESS_JOIN_REQUEST',
            entity_type='TeamJoinRequest',
            entity_id=join_request.id,
            new_values={
                'team_id': team.id,
                'student_id': join_request.fk_student_id,
                'status': join_request.status,
            },
            reason=reason,
            branch_id=team.fk_branch_id,
            request=request,
        )
        student_uid = NotificationService.get_student_user_id(join_request.fk_student_id)
        NotificationService.notify(
            recipients=[student_uid] if student_uid else [],
            title_ar='قرار بشأن طلب الانضمام للفريق',
            title_en='Team Join Request Decision',
            body_ar=(
                f'تم قبول طلب انضمامك إلى الفريق #{team.id}.'
                if approve
                else f'تم رفض طلب انضمامك إلى الفريق #{team.id}. السبب: {reason}'
            ),
            body_en=(
                f'Your join request for Team #{team.id} was approved.'
                if approve
                else f'Your join request for Team #{team.id} was rejected.'
            ),
            category=NotificationCategoryChoices.TEAM,
            severity=NotificationSeverityChoices.SUCCESS if approve else NotificationSeverityChoices.WARNING,
            action_route='gpms-join-requests',
            entity_type='TeamJoinRequest',
            entity_id=join_request.id,
        )
        return join_request

    @classmethod
    @transaction.atomic
    def cancel_join_request(
        cls,
        *,
        join_request: TeamJoinRequest,
        actor_user,
        reason: str = '',
        request=None,
    ) -> TeamJoinRequest:
        """إلغاء طلب انضمام معلق بواسطة الطالب مقدم الطلب أو الإدارة المركزية."""
        join_request = (
            TeamJoinRequest.objects.select_for_update()
            .select_related('fk_team')
            .get(pk=join_request.pk)
        )
        if join_request.status != JoinRequestStatusChoices.PENDING:
            raise ValidationException('لا يمكن إلغاء طلب الانضمام لأنه تم البت فيه مسبقاً.')

        if not GPMSAccessControl.is_central_actor(actor_user):
            student_dto = UMSIntegrationBridge.get_student_by_user(actor_user)
            if not student_dto or student_dto.student_id != join_request.fk_student_id:
                raise PermissionDenied('لا يمكنك إلغاء طلب انضمام لا يخصك.')

        join_request.status = JoinRequestStatusChoices.CANCELLED
        join_request.fk_reviewed_by = actor_user if getattr(actor_user, 'is_authenticated', False) else None
        join_request.reviewed_at = timezone.now()
        join_request.decision_reason = reason or 'تم إلغاء طلب الانضمام بواسطة الطالب'
        join_request.save()

        AuditService.log(
            actor_user=actor_user,
            action='CANCEL_JOIN_REQUEST',
            entity_type='TeamJoinRequest',
            entity_id=join_request.id,
            new_values={
                'team_id': join_request.fk_team_id,
                'student_id': join_request.fk_student_id,
                'status': join_request.status,
            },
            reason=join_request.decision_reason,
            branch_id=getattr(join_request.fk_team, 'fk_branch_id', None),
            request=request,
        )
        return join_request

    # ─────────────────────────────────────────────────────────────────────────
    # 5. طلبات الانسحاب بعد الاعتماد (WF18, BR21–BR24)
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    def _resolve_team_yearly_roadmap(cls, team: ProjectTeam) -> Optional[YearlyRoadmap]:
        """حل الخارطة السنوية الأنسب للفريق مع مطابقة نوع المخرج والمسار عند توفرهما."""
        project = getattr(team, 'fk_project', None)
        output_type_id = getattr(project, 'fk_output_type_id', None) if project else None
        track_id = getattr(project, 'fk_track_id', None) if project else None

        base_qs = YearlyRoadmap.objects.filter(
            fk_academic_year_id=team.fk_academic_year_id,
            is_deleted=False,
        )

        scopes = []
        if team.fk_branch_id:
            scopes.append(base_qs.filter(fk_branch_id=team.fk_branch_id))
        scopes.append(base_qs.filter(fk_branch__isnull=True))

        for scope_qs in scopes:
            if output_type_id and track_id:
                found = scope_qs.filter(
                    fk_template__fk_output_type_id=output_type_id,
                    fk_template__fk_track_id=track_id,
                ).first()
                if found:
                    return found
            if output_type_id:
                found = scope_qs.filter(
                    fk_template__fk_output_type_id=output_type_id,
                ).first()
                if found:
                    return found
            if track_id:
                found = scope_qs.filter(
                    fk_template__fk_track_id=track_id,
                ).first()
                if found:
                    return found
            found = scope_qs.first()
            if found:
                return found
        return None

    @classmethod
    def _validate_post_approval_withdrawal_rules(cls, team: ProjectTeam, reference_dt=None):
        """
        التحقق الصارم من شروط الانسحاب بعد الاعتماد (BR21, BR22, BR23):
        1. أن يكون الفريق معتمداً أو قيد التنفيذ.
        2. ألا تتجاوز المدة منذ اعتماد الفريق مهلة الانسحاب بالأيام التقويمية (WITHDRAWAL_WINDOW_DAYS)
           مقارنة بوقت تقديم الطلب (reference_dt) وليس وقت مراجعة رئيس القسم.
        3. ألا تكون مرحلة قفل الانسحاب في الخارطة السنوية قد بدأت فعلياً (WITHDRAWAL_LOCK_PHASE_ORDER).
        4. ألا ينخفض عدد الأعضاء النشطين المتبقين عن الحد الأدنى المحفوظ وقت الإنشاء (min_size_at_creation).
        """
        if team.status not in cls.POST_APPROVAL_ACTIVE_STATUSES:
            raise ValidationException(
                'طلبات الانسحاب الرسمية مخصصة للفرق المعتمدة أو قيد التنفيذ فقط. قبل الاعتماد يمكنك الانسحاب المباشر (BR20).'
            )

        eval_dt = reference_dt or timezone.now()

        # BR21: مهلة الانسحاب بالأيام التقويمية (مع أولوية إعداد الكلية P2)
        window_days = SettingsService.get_withdrawal_window_days(branch_id=team.fk_branch_id)
        if team.approved_at:
            deadline = team.approved_at + timedelta(days=window_days)
            if eval_dt > deadline:
                raise ValidationException(
                    f'انتهت المهلة الزمنية المسموح بها للانسحاب ({window_days} يوماً تقويمياً من تاريخ اعتماد الفريق) (BR21).'
                )

        # BR22: التحقق من عدم بدء مرحلة القفل في الخطة السنوية المطابقة للفرع ونوع المخرج/المسار
        lock_phase_order = SettingsService.get_withdrawal_lock_phase_order(branch_id=team.fk_branch_id)
        eval_date = eval_dt.date() if hasattr(eval_dt, 'date') else timezone.now().date()
        roadmap = cls._resolve_team_yearly_roadmap(team)

        if roadmap:
            locked_phase = roadmap.phases.filter(
                is_deleted=False,
                order__gte=lock_phase_order,
                start_date__isnull=False,
                start_date__lte=eval_date,
            ).first()
            if locked_phase:
                raise ValidationException(
                    f'الانسحاب مقفل أكاديمياً لدخول الخارطة السنوية في مرحلة ({locked_phase.title_ar}) (BR22).'
                )

        # BR23: الحفاظ على الحد الأدنى لأعضاء الفريق
        remaining = team.active_members_count - 1
        if remaining < team.min_size_at_creation:
            raise ValidationException(
                f'لا يمكن الانسحاب لأن عدد أعضاء الفريق المتبقين ({remaining}) سيقل عن الحد الأدنى المعتمد ({team.min_size_at_creation}) (BR23).'
            )

    @classmethod
    @transaction.atomic
    def submit_withdrawal_request(
        cls,
        *,
        actor_user,
        reason: str,
        member_id: Optional[int] = None,
        team_id: Optional[int] = None,
        request=None,
    ) -> TeamWithdrawalRequest:
        """
        WF18 & BR21–BR23:
        تقديم طلب انسحاب رسمي بعد اعتماد الفريق.
        """
        if not reason or not str(reason).strip():
            raise ValidationException('يجب كتابة مبررات طلب الانسحاب.')

        member = None
        if member_id:
            member = TeamMember.objects.select_for_update().select_related('fk_team').filter(
                pk=member_id, is_deleted=False
            ).first()
        else:
            student_dto = UMSIntegrationBridge.get_student_by_user(actor_user)
            if student_dto:
                qs = TeamMember.objects.select_for_update().select_related('fk_team').filter(
                    fk_student_id=student_dto.student_id,
                    status=MemberStatusChoices.ACTIVE,
                    is_deleted=False,
                )
                if team_id:
                    qs = qs.filter(fk_team_id=team_id)
                member = qs.first()

        if not member or member.status != MemberStatusChoices.ACTIVE:
            raise ValidationException('لم يتم العثور على عضوية نشطة للطالب لتقديم طلب الانسحاب.')

        if not GPMSAccessControl.is_central_actor(actor_user):
            student_dto = UMSIntegrationBridge.get_student_by_user(actor_user)
            if not student_dto or student_dto.student_id != member.fk_student_id:
                raise PermissionDenied('لا يمكنك تقديم طلب انسحاب نيابة عن طالب آخر.')

        team = ProjectTeam.objects.select_for_update().select_related('fk_project').get(pk=member.fk_team_id)
        cls._validate_post_approval_withdrawal_rules(team, reference_dt=timezone.now())

        already_pending = TeamWithdrawalRequest.objects.filter(
            fk_member=member,
            status=WithdrawalRequestStatusChoices.PENDING,
            is_deleted=False,
        ).exists()
        if already_pending:
            raise ValidationException('يوجد طلب انسحاب معلق بالفعل لهذه العضوية.')

        withdrawal = TeamWithdrawalRequest.objects.create(
            fk_team=team,
            fk_member=member,
            reason=reason,
            status=WithdrawalRequestStatusChoices.PENDING,
        )

        AuditService.log(
            actor_user=actor_user,
            action='SUBMIT_WITHDRAWAL_REQUEST',
            entity_type='TeamWithdrawalRequest',
            entity_id=withdrawal.id,
            new_values={'team_id': team.id, 'member_id': member.id, 'student_id': member.fk_student_id},
            reason=reason,
            branch_id=team.fk_branch_id,
            request=request,
        )
        chair_uids = NotificationService.get_branch_chairs_and_admins_user_ids(
            branch_id=team.fk_branch_id, section_id=team.fk_section_id
        )
        sup_uid = NotificationService.get_employee_user_id(team.fk_supervisor_employee_id)
        NotificationService.notify(
            recipients=chair_uids + ([sup_uid] if sup_uid else []),
            title_ar=f'طلب انسحاب جديد من الفريق #{team.id}',
            title_en=f'New Withdrawal Request from Team #{team.id}',
            body_ar=f'تم تقديم طلب انسحاب من الفريق #{team.id}. السبب: {reason}',
            body_en=f'A withdrawal request was submitted for Team #{team.id}.',
            category=NotificationCategoryChoices.TEAM,
            severity=NotificationSeverityChoices.WARNING,
            action_route='gpms-join-requests',
            entity_type='TeamWithdrawalRequest',
            entity_id=withdrawal.id,
        )
        return withdrawal

    @classmethod
    @transaction.atomic
    def process_withdrawal_request(
        cls,
        withdrawal_request: TeamWithdrawalRequest,
        actor_user_id: int,
        approve: bool,
        reason: str = '',
        actor_user=None,
        request=None,
    ) -> TeamWithdrawalRequest:
        """
        WF18 & BR21–BR24:
        البت في طلب الانسحاب بعد الاعتماد من قبل رئيس القسم المسؤول،
        مع التحقق من نشاط العضو، والمهلة الزمنية مقارنة بوقت تقديم الطلب (created_at)،
        والحد الأدنى للأعضاء (BR23) ونقل صفة ممثل الفريق تلقائياً عند انسحاب الممثل (BR24).
        """
        from OpenSoftCoreV41.usermanager.models.User import User

        user = actor_user or User.objects.filter(id=actor_user_id).first()
        withdrawal_request = (
            TeamWithdrawalRequest.objects.select_for_update()
            .select_related('fk_team__fk_project', 'fk_member')
            .get(pk=withdrawal_request.pk)
        )
        if withdrawal_request.status != WithdrawalRequestStatusChoices.PENDING:
            raise ValidationException('تم البت في طلب الانسحاب هذا مسبقاً.')

        team = ProjectTeam.objects.select_for_update().select_related('fk_project').get(pk=withdrawal_request.fk_team_id)
        member = TeamMember.objects.select_for_update().get(pk=withdrawal_request.fk_member_id)

        if user and not GPMSAccessControl.is_central_actor(user):
            GPMSAccessControl.require_department_head_for_section(
                user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
            )

        if approve:
            if member.is_deleted or member.status != MemberStatusChoices.ACTIVE:
                raise ValidationException('لا يمكن قبول طلب الانسحاب لأن العضوية لم تعد نشطة في هذا الفريق.')

            cls._validate_post_approval_withdrawal_rules(
                team,
                reference_dt=withdrawal_request.created_at or timezone.now(),
            )

            was_rep = member.is_representative
            member.status = MemberStatusChoices.WITHDRAWN
            member.is_representative = False
            member.left_at = timezone.now()
            member.save()

            if was_rep:
                cls._ensure_representative_continuity(team)

            withdrawal_request.status = WithdrawalRequestStatusChoices.APPROVED
            withdrawal_request.fk_reviewed_by_id = actor_user_id
            withdrawal_request.reviewed_at = timezone.now()
            withdrawal_request.decision_reason = reason or 'تم قبول طلب الانسحاب'
            withdrawal_request.save()
        else:
            if not reason or not str(reason).strip():
                raise ValidationException('يجب تحديد سبب رفض طلب الانسحاب.')
            withdrawal_request.status = WithdrawalRequestStatusChoices.REJECTED
            withdrawal_request.fk_reviewed_by_id = actor_user_id
            withdrawal_request.reviewed_at = timezone.now()
            withdrawal_request.decision_reason = reason
            withdrawal_request.save()

        AuditService.log(
            actor_user=user,
            actor_user_id=actor_user_id,
            action='PROCESS_WITHDRAWAL_REQUEST',
            entity_type='TeamWithdrawalRequest',
            entity_id=withdrawal_request.id,
            new_values={
                'team_id': team.id,
                'member_id': member.id,
                'student_id': member.fk_student_id,
                'status': withdrawal_request.status,
            },
            reason=reason,
            branch_id=team.fk_branch_id,
            request=request,
        )
        student_uid = NotificationService.get_student_user_id(member.fk_student_id)
        NotificationService.notify(
            recipients=[student_uid] if student_uid else [],
            title_ar='قرار بشأن طلب الانسحاب من الفريق',
            title_en='Team Withdrawal Request Decision',
            body_ar=(
                f'تم قبول طلب انسحابك من الفريق #{team.id}.'
                if approve
                else f'تم رفض طلب انسحابك من الفريق #{team.id}. السبب: {reason}'
            ),
            body_en=(
                f'Your withdrawal request from Team #{team.id} was approved.'
                if approve
                else f'Your withdrawal request from Team #{team.id} was rejected.'
            ),
            category=NotificationCategoryChoices.TEAM,
            severity=NotificationSeverityChoices.INFO if approve else NotificationSeverityChoices.WARNING,
            action_route='gpms-join-requests',
            entity_type='TeamWithdrawalRequest',
            entity_id=withdrawal_request.id,
        )
        return withdrawal_request

    @classmethod
    @transaction.atomic
    def cancel_withdrawal_request(
        cls,
        *,
        withdrawal_request: TeamWithdrawalRequest,
        actor_user,
        reason: str = '',
        request=None,
    ) -> TeamWithdrawalRequest:
        """إلغاء طلب انسحاب معلق بواسطة الطالب صاحب الطلب أو الإدارة المركزية."""
        withdrawal_request = (
            TeamWithdrawalRequest.objects.select_for_update()
            .select_related('fk_team', 'fk_member')
            .get(pk=withdrawal_request.pk)
        )
        if withdrawal_request.status != WithdrawalRequestStatusChoices.PENDING:
            raise ValidationException('لا يمكن إلغاء طلب الانسحاب لأنه تم البت فيه مسبقاً.')

        if not GPMSAccessControl.is_central_actor(actor_user):
            student_dto = UMSIntegrationBridge.get_student_by_user(actor_user)
            if not student_dto or not withdrawal_request.fk_member or student_dto.student_id != withdrawal_request.fk_member.fk_student_id:
                raise PermissionDenied('لا يمكنك إلغاء طلب انسحاب لا يخصك.')

        withdrawal_request.status = WithdrawalRequestStatusChoices.CANCELLED
        withdrawal_request.fk_reviewed_by = actor_user if getattr(actor_user, 'is_authenticated', False) else None
        withdrawal_request.reviewed_at = timezone.now()
        withdrawal_request.decision_reason = reason or 'تم إلغاء طلب الانسحاب بواسطة الطالب'
        withdrawal_request.save()

        AuditService.log(
            actor_user=actor_user,
            action='CANCEL_WITHDRAWAL_REQUEST',
            entity_type='TeamWithdrawalRequest',
            entity_id=withdrawal_request.id,
            new_values={
                'team_id': withdrawal_request.fk_team_id,
                'member_id': withdrawal_request.fk_member_id,
                'status': withdrawal_request.status,
            },
            reason=withdrawal_request.decision_reason,
            branch_id=getattr(withdrawal_request.fk_team, 'fk_branch_id', None),
            request=request,
        )
        return withdrawal_request

    # ─────────────────────────────────────────────────────────────────────────
    # 6. دعوات الانضمام للفرق (P2: Team Invitations)
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    @transaction.atomic
    def send_team_invitation(
        cls,
        *,
        team: ProjectTeam,
        invited_student_id: int,
        message: str = '',
        actor_user=None,
        request=None,
    ) -> TeamInvitation:
        """إرسال دعوة انضمام رسمية من ممثل الفريق النشط إلى طالب مؤهل."""
        team = ProjectTeam.objects.select_for_update().select_related('fk_project').get(pk=team.pk)
        if team.status != TeamStatusChoices.FORMING:
            raise ValidationException('إرسال دعوات الانضمام متاح فقط للفرق في مرحلة التشكيل (FORMING).')

        if not GPMSAccessControl.is_central_actor(actor_user):
            GPMSAccessControl.require_team_representative(actor_user, team)

        invited_student_id = int(invited_student_id)
        student_dto = EligibilityService.require_eligible_student(invited_student_id)
        EligibilityService.check_team_compatibility(student_dto, team, lock_membership=True)

        already_pending = TeamInvitation.objects.filter(
            fk_team=team,
            fk_invited_student_id=student_dto.student_id,
            status=InvitationStatusChoices.PENDING,
            is_deleted=False,
        ).exists()
        if already_pending:
            raise ValidationException('توجد دعوة انضمام معلقة بالفعل لهذا الطالب من هذا الفريق.')

        invitation = TeamInvitation.objects.create(
            fk_team=team,
            fk_invited_student_id=student_dto.student_id,
            fk_invited_by=actor_user if getattr(actor_user, 'is_authenticated', False) else None,
            status=InvitationStatusChoices.PENDING,
            message=(message or '').strip(),
        )

        AuditService.log(
            actor_user=actor_user,
            action='SEND_TEAM_INVITATION',
            entity_type='TeamInvitation',
            entity_id=invitation.id,
            new_values={'team_id': team.id, 'invited_student_id': student_dto.student_id},
            reason='إرسال دعوة انضمام للفريق',
            branch_id=team.fk_branch_id,
            request=request,
        )

        student_uid = NotificationService.get_student_user_id(student_dto.student_id)
        NotificationService.notify(
            recipients=[student_uid] if student_uid else [],
            title_ar=f'دعوة انضمام إلى الفريق #{team.id}',
            title_en=f'Invitation to Join Team #{team.id}',
            body_ar=f'تلقيت دعوة للانضمام إلى فريق المشروع ({team.fk_project.title}).',
            body_en=f'You have been invited to join Team #{team.id} ({team.fk_project.title}).',
            category=NotificationCategoryChoices.TEAM,
            severity=NotificationSeverityChoices.INFO,
            action_route='gpms-teams',
            entity_type='TeamInvitation',
            entity_id=invitation.id,
        )
        return invitation

    @classmethod
    @transaction.atomic
    def accept_team_invitation(
        cls,
        *,
        invitation: TeamInvitation,
        actor_user,
        request=None,
    ) -> TeamInvitation:
        """قبول دعوة الانضمام من الطالب المدعو وانضمامه للفريق ذرياً مع فحص الأهلية والسعة."""
        invitation = TeamInvitation.objects.select_for_update().select_related('fk_team__fk_project').get(pk=invitation.pk)
        if invitation.status != InvitationStatusChoices.PENDING:
            raise ValidationException('تم البت في هذه الدعوة مسبقاً ولا يمكن قبولها.')

        if not GPMSAccessControl.is_central_actor(actor_user):
            student_dto = UMSIntegrationBridge.get_student_by_user(actor_user)
            if not student_dto or student_dto.student_id != invitation.fk_invited_student_id:
                raise PermissionDenied('لا يمكنك قبول دعوة غير موجهة إليك.')
        else:
            student_dto = EligibilityService.require_eligible_student(invitation.fk_invited_student_id)

        team = ProjectTeam.objects.select_for_update().select_related('fk_project').get(pk=invitation.fk_team_id)
        if team.status != TeamStatusChoices.FORMING:
            raise ValidationException('لم يعد الفريق في مرحلة التشكيل (FORMING) ولا يمكن قبول الدعوة.')

        student_dto = EligibilityService.require_eligible_student(invitation.fk_invited_student_id)
        EligibilityService.check_team_compatibility(student_dto, team, lock_membership=True)

        has_rep = team.members.filter(
            status=MemberStatusChoices.ACTIVE,
            is_representative=True,
            is_deleted=False,
        ).exists()

        existing_member = TeamMember.objects.filter(
            fk_team=team,
            fk_student_id=student_dto.student_id,
        ).first()
        if existing_member:
            existing_member.status = MemberStatusChoices.ACTIVE
            existing_member.fk_student_batch_id = student_dto.student_batch_id
            existing_member.is_representative = not has_rep
            existing_member.is_deleted = False
            existing_member.joined_at = timezone.now()
            existing_member.left_at = None
            existing_member.save()
        else:
            TeamMember.objects.create(
                fk_team=team,
                fk_student_id=student_dto.student_id,
                fk_student_batch_id=student_dto.student_batch_id,
                status=MemberStatusChoices.ACTIVE,
                is_representative=not has_rep,
                joined_at=timezone.now(),
            )

        now_ts = timezone.now()
        invitation.status = InvitationStatusChoices.ACCEPTED
        invitation.responded_at = now_ts
        invitation.save(update_fields=['status', 'responded_at'])

        # إلغاء أي دعوات معلقة أخرى لنفس الطالب على فرق أخرى
        TeamInvitation.objects.filter(
            fk_invited_student_id=student_dto.student_id,
            status=InvitationStatusChoices.PENDING,
            is_deleted=False,
        ).exclude(pk=invitation.pk).update(
            status=InvitationStatusChoices.CANCELLED,
            responded_at=now_ts,
        )

        # إذا اكتمل الحد الأقصى، يتقدم الفريق تلقائياً للاعتماد (BR15)
        if team.active_members_count >= team.capacity_snapshot:
            cls._advance_team_from_forming(team, actor_user=actor_user)

        AuditService.log(
            actor_user=actor_user,
            action='ACCEPT_TEAM_INVITATION',
            entity_type='TeamInvitation',
            entity_id=invitation.id,
            new_values={'team_id': team.id, 'student_id': student_dto.student_id, 'team_status': team.status},
            reason='قبول دعوة الانضمام للفريق',
            branch_id=team.fk_branch_id,
            request=request,
        )

        rep_uid = NotificationService.get_team_representative_user_id(team)
        NotificationService.notify(
            recipients=[rep_uid] if rep_uid else [],
            title_ar=f'تم قبول دعوتك للانضمام للفريق #{team.id}',
            title_en=f'Team #{team.id} Invitation Accepted',
            body_ar=f'قبل الطالب ({student_dto.full_name_ar}) دعوتك وانضم إلى الفريق #{team.id}.',
            body_en=f'Student {student_dto.full_name_ar} accepted your invitation to Team #{team.id}.',
            category=NotificationCategoryChoices.TEAM,
            severity=NotificationSeverityChoices.SUCCESS,
            action_route='gpms-teams',
            entity_type='TeamInvitation',
            entity_id=invitation.id,
        )
        return invitation

    @classmethod
    @transaction.atomic
    def decline_team_invitation(
        cls,
        *,
        invitation: TeamInvitation,
        actor_user,
        request=None,
    ) -> TeamInvitation:
        invitation = TeamInvitation.objects.select_for_update().select_related('fk_team').get(pk=invitation.pk)
        if invitation.status != InvitationStatusChoices.PENDING:
            raise ValidationException('تم البت في هذه الدعوة مسبقاً.')

        if not GPMSAccessControl.is_central_actor(actor_user):
            student_dto = UMSIntegrationBridge.get_student_by_user(actor_user)
            if not student_dto or student_dto.student_id != invitation.fk_invited_student_id:
                raise PermissionDenied('لا يمكنك رفض دعوة غير موجهة إليك.')

        invitation.status = InvitationStatusChoices.DECLINED
        invitation.responded_at = timezone.now()
        invitation.save(update_fields=['status', 'responded_at'])

        AuditService.log(
            actor_user=actor_user,
            action='DECLINE_TEAM_INVITATION',
            entity_type='TeamInvitation',
            entity_id=invitation.id,
            new_values={'team_id': invitation.fk_team_id, 'status': invitation.status},
            reason='رفض دعوة الانضمام للفريق',
            branch_id=invitation.fk_team.fk_branch_id,
            request=request,
        )

        if invitation.fk_invited_by_id:
            NotificationService.notify(
                recipients=[invitation.fk_invited_by_id],
                title_ar=f'تم رفض دعوة الانضمام للفريق #{invitation.fk_team_id}',
                title_en=f'Team #{invitation.fk_team_id} Invitation Declined',
                body_ar=f'رفض الطالب (#{invitation.fk_invited_student_id}) دعوة الانضمام إلى الفريق #{invitation.fk_team_id}.',
                body_en=f'Student #{invitation.fk_invited_student_id} declined the invitation to Team #{invitation.fk_team_id}.',
                category=NotificationCategoryChoices.TEAM,
                severity=NotificationSeverityChoices.WARNING,
                action_route='gpms-teams',
                entity_type='TeamInvitation',
                entity_id=invitation.id,
            )
        return invitation

    @classmethod
    @transaction.atomic
    def cancel_team_invitation(
        cls,
        *,
        invitation: TeamInvitation,
        actor_user,
        request=None,
    ) -> TeamInvitation:
        invitation = TeamInvitation.objects.select_for_update().select_related('fk_team').get(pk=invitation.pk)
        if invitation.status != InvitationStatusChoices.PENDING:
            raise ValidationException('لا يمكن إلغاء دعوة تم البت فيها مسبقاً.')

        if not GPMSAccessControl.is_central_actor(actor_user):
            if invitation.fk_invited_by_id != getattr(actor_user, 'id', None):
                GPMSAccessControl.require_team_representative(actor_user, invitation.fk_team)

        invitation.status = InvitationStatusChoices.CANCELLED
        invitation.responded_at = timezone.now()
        invitation.save(update_fields=['status', 'responded_at'])

        AuditService.log(
            actor_user=actor_user,
            action='CANCEL_TEAM_INVITATION',
            entity_type='TeamInvitation',
            entity_id=invitation.id,
            new_values={'team_id': invitation.fk_team_id, 'status': invitation.status},
            reason='إلغاء دعوة الانضمام للفريق',
            branch_id=invitation.fk_team.fk_branch_id,
            request=request,
        )
        return invitation

