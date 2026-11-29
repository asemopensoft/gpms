"""
gpms/apis/teams.py
APIs للفرق وطلبات العضوية وسجل القرارات
تطبق القواعد: BR12–BR24, BR38 والمسارات: WF07–WF11, WF17–WF19.
"""
from django.db.models import Q
from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions import handle_exceptions
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.permissions import GPMSAccessControl
from gpms.models import (
    SuggestedProject,
    ProjectTeam,
    TeamMember,
    TeamJoinRequest,
    TeamWithdrawalRequest,
    TeamDecisionLog,
    TeamInvitation,
)
from gpms.serializers import (
    ProjectTeamSerializer,
    ProjectTeamListSerializer,
    TeamMemberSerializer,
    TeamJoinRequestSerializer,
    TeamWithdrawalRequestSerializer,
    TeamDecisionLogSerializer,
    TeamInvitationSerializer,
)
from gpms.services import EligibilityService, ExecutionService, TeamService
from gpms.choices import (
    GPMSRoleChoices,
    TeamStatusChoices,
    MemberStatusChoices,
    PublicationStatusChoices,
)


def _is_student_user(user) -> bool:
    """هل المستخدم طالب؟ (يعتمد على Core عبر GPMSAccessControl دون مطابقة اسم المستخدم)"""
    return GPMSAccessControl.is_student_user(user)


def _is_supervisor_user(user) -> bool:
    """هل المستخدم مشرف أكاديمي؟"""
    return GPMSAccessControl.is_supervisor_user(user)


def _is_privileged_user(user) -> bool:
    """هل المستخدم مدير مركزي أو سوبريوزر؟"""
    return GPMSAccessControl.is_privileged_user(user)


class ProjectTeamMVS(GPMSScopedMVS):
    queryset = ProjectTeam.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_project', 'fk_branch', 'fk_section', 'fk_academic_year', 'fk_supervisor_employee', 'proposal'
    ).prefetch_related(
        'members__fk_student',
        'members__fk_student_batch__fk_batch__fk_specialization__fk_section',
    )

    serializer_class = ProjectTeamSerializer
    list_serializer_class = ProjectTeamListSerializer
    branch_lookup_field = 'fk_branch_id'

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if _is_privileged_user(user):
            return qs

        # الطالب يرى فريقه أو الفرق الموجودة في جامعته للانضمام إليها
        if _is_student_user(user):
            sb = EligibilityService.get_current_student_batch(user)
            if sb:
                branch_id = EligibilityService.get_branch_id(sb)
                q = Q(members__fk_student_id=sb.fk_student_id, members__is_deleted=False)
                if branch_id:
                    q |= Q(fk_branch_id=branch_id)
                return qs.filter(q).distinct()
            student = GPMSAccessControl.get_student_for_user(user)
            if student:
                return qs.filter(
                    members__fk_student_id=student.id,
                    members__is_deleted=False,
                ).distinct()
            return qs.none()

        # المشرف الأكاديمي فقط (غير رئيس قسم) يرى الفرق المسندة إليه فقط
        if _is_supervisor_user(user):
            emp = GPMSAccessControl.get_employee_for_user(user)
            if emp:
                return qs.filter(fk_supervisor_employee_id=emp.id).distinct()
            return qs.none()

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed_sections = GPMSAccessControl.get_chair_section_ids(user)
            if not headed_sections:
                return qs.none()
            return qs.filter(
                Q(fk_section_id__in=headed_sections)
                | Q(status=TeamStatusChoices.PENDING_SECTION)
            ).distinct()

        return qs

    def perform_create(self, serializer):
        """إذا أنشأ الطالب فريقاً عبر POST القياسي، يمر عبر TeamService.create_team_by_student"""
        user = self.request.user
        project = serializer.validated_data.get('fk_project')

        # الطلاب فقط يمرون عبر مسار create_team_by_student
        if _is_student_user(user):
            team = TeamService.create_team_by_student(
                project=project,
                actor_user=user,
                student_id=self.request.data.get('student_id'),
                request=self.request,
            )
            serializer.instance = team
            return team

        # في حال الإنشاء الإداري (coordinator / admin / uni_admin)
        # يمكن أن يحدد student_id لإنشاء فريق نيابةً عن طالب
        student_id = self.request.data.get('student_id')
        if student_id:
            team = TeamService.create_team_by_student(
                project=project,
                actor_user=user,
                student_id=int(student_id),
                request=self.request,
            )
            serializer.instance = team
            return team

        # إنشاء إداري مباشر بدون طالب — محصور بالإدارة المركزية أو إدارة الجامعة وعلى مشروع منشور فقط
        GPMSAccessControl.require_roles(
            user,
            [
                GPMSRoleChoices.R01_ADMIN,
                GPMSRoleChoices.R02_MINISTRY,
                GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
            ],
            'إنشاء فريق إداري بدون طالب محصور بالإدارة المركزية أو إدارة الجامعة.',
        )
        if (
            not project
            or project.is_deleted
            or project.publication_status != PublicationStatusChoices.PUBLISHED
            or not project.is_published
        ):
            raise ValidationException('لا يمكن إنشاء فريق على مشروع غير منشور أو مسودة أو مرفوض (BR01).')

        from gpms.services import SettingsService
        branch_obj = serializer.validated_data.get('fk_branch')
        branch_id = getattr(branch_obj, 'id', None) or getattr(user, 'fk_organization_id', None)
        if not branch_obj and branch_id:
            serializer.validated_data['fk_branch_id'] = branch_id
        if not GPMSAccessControl.is_central_actor(user):
            allowed_branches = GPMSAccessControl.get_user_branch_ids(user)
            if not allowed_branches or (branch_id and branch_id not in allowed_branches):
                raise PermissionDenied('لا يمكنك إنشاء فريق خارج نطاق جامعتك.')

        serializer.validated_data['status'] = TeamStatusChoices.FORMING
        serializer.validated_data.setdefault('min_size_at_creation', project.min_team_size)
        serializer.validated_data.setdefault('capacity_snapshot', project.max_team_size)
        if not serializer.validated_data.get('fk_academic_year') and not serializer.validated_data.get('fk_academic_year_id'):
            serializer.validated_data['fk_academic_year_id'] = SettingsService.get_current_academic_year_id(
                branch_id=branch_id
            )
        return super().perform_create(serializer)

    def perform_update(self, serializer):
        """قفل حقول النظام عند التحديث لغير الأدوار المركزية."""
        user = self.request.user
        if not GPMSAccessControl.is_central_actor(user):
            for field in ProjectTeamSerializer.SYSTEM_LOCKED_UPDATE_FIELDS:
                serializer.validated_data.pop(field, None)
        return super().perform_update(serializer)

    def validate_destroy(self, instance):
        """منع حذف الفريق لغير الأدوار المركزية أو عند وجود أعضاء نشطين."""
        GPMSAccessControl.require_roles(
            self.request.user,
            [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY],
            'حذف فرق المشاريع محصور بالإدارة المركزية فقط.',
        )
        if instance.active_members_count > 0:
            raise ValidationException(
                'لا يمكن حذف فريق يضم أعضاء نشطين حالياً؛ يجب تحرير أو انسحاب الأعضاء أولاً.'
            )

    def perform_destroy(self, instance):
        # تحرير أي صفوف أعضاء نشطة/معلقة إلى REMOVED لضمان عدم تجميد الطالب (BR12)
        instance.members.filter(
            status__in=[MemberStatusChoices.ACTIVE, MemberStatusChoices.PENDING],
            is_deleted=False,
        ).update(
            status=MemberStatusChoices.REMOVED,
            is_representative=False,
            left_at=timezone.now(),
        )
        return super().perform_destroy(instance)

    @action(detail=False, methods=['get'], url_path='my-team')
    def my_team(self, request):
        """استرجاع الفريق النشط الحالي للطالب المتصل"""
        student = GPMSAccessControl.get_student_for_user(request.user)
        if not student:
            return ResponseHandler.success(data=None)

        membership = TeamMember.objects.filter(
            fk_student_id=student.id,
            status=MemberStatusChoices.ACTIVE,
            is_deleted=False,
            fk_team__is_deleted=False,
        ).select_related(
            'fk_team__fk_project',
            'fk_team__fk_branch',
            'fk_team__fk_section',
            'fk_team__fk_academic_year',
            'fk_team__fk_supervisor_employee',
        ).first()

        if not membership:
            return ResponseHandler.success(data=None)

        return ResponseHandler.success(
            data=ProjectTeamSerializer(membership.fk_team, context={'request': request}).data
        )

    @action(detail=False, methods=['post'], url_path='create-by-student')
    def create_by_student(self, request):
        """WF07: إنشاء فريق مشروع جديد بواسطة طالب مؤهل وتعيينه ممثلاً للفريق"""
        project_id = request.data.get('fk_project') or request.data.get('project_id')
        if not project_id:
            raise ValidationException('يجب تحديد معرف المشروع المقترح.')
        project = SuggestedProject.objects.filter(pk=project_id, is_deleted=False).first()
        if not project:
            raise ValidationException('المشروع المحدد غير موجود.')

        raw_sid = request.data.get('student_id')
        student_id = int(raw_sid) if raw_sid not in (None, '') else None

        team = TeamService.create_team_by_student(
            project=project,
            actor_user=request.user,
            student_id=student_id,
            request=request,
        )
        return ResponseHandler.success(
            data=ProjectTeamSerializer(team, context={'request': request}).data,
            message='تم إنشاء الفريق وتعيين ممثله بنجاح'
        )

    @action(detail=True, methods=['post', 'patch'], url_path='direct-join')
    def direct_join(self, request, pk=None):
        """WF08: الانضمام المباشر للفريق أثناء مرحلة التشكيل (FORMING)"""
        team = self.get_object()
        raw_sid = request.data.get('student_id')
        student_id = int(raw_sid) if raw_sid not in (None, '') else None
        member = TeamService.direct_join_team(
            team=team,
            actor_user=request.user,
            student_id=student_id,
            request=request,
        )
        team.refresh_from_db()
        return ResponseHandler.success(
            data={
                'member': TeamMemberSerializer(member, context={'request': request}).data,
                'team': ProjectTeamSerializer(team, context={'request': request}).data,
            },
            message='تم الانضمام للفريق بنجاح'
        )

    @action(detail=True, methods=['post', 'patch'], url_path='submit-for-approval')
    def submit_for_approval(self, request, pk=None):
        """WF09: رفع الفريق للاعتماد بواسطة ممثل الفريق بعد استيفاء الحد الأدنى"""
        team = self.get_object()
        team = TeamService.submit_team_for_approval(
            team=team,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=ProjectTeamSerializer(team, context={'request': request}).data,
            message='تم رفع الفريق لمسار الاعتماد بنجاح'
        )

    @action(detail=True, methods=['post', 'patch'], url_path='assign-section')
    def assign_section(self, request, pk=None):
        """WF10 & BR16: تحديد القسم العلمي المسؤول لفريق متعدد الأقسام من قبل إدارة الجامعة"""
        team = self.get_object()
        section_id = request.data.get('fk_section_id') or request.data.get('section_id')
        if not section_id:
            raise ValidationException('يجب تحديد معرف القسم العلمي المسؤول.')

        team = TeamService.assign_responsible_section(
            team=team,
            actor_user=request.user,
            section_id=int(section_id),
            reason=request.data.get('reason', ''),
            request=request,
        )
        return ResponseHandler.success(
            data=ProjectTeamSerializer(team, context={'request': request}).data,
            message='تم تحديد القسم العلمي المسؤول وإحالة الفريق لرئيس القسم للاعتماد'
        )

    @action(detail=True, methods=['patch', 'post'], url_path='approve')
    def approve(self, request, pk=None):
        """WF11, BR17, BR38: اعتماد الفريق وتعيين المشرف الأكاديمي"""
        team = self.get_object()
        supervisor_id = (
            request.data.get('supervisor_employee_id')
            or request.data.get('fk_supervisor_employee_id')
        )
        reason = request.data.get('reason', '')

        if not supervisor_id:
            raise ValidationException('يجب تحديد المشرف الأكاديمي لاعتماد الفريق (BR17).')

        team = TeamService.approve_team(
            team=team,
            actor_user_id=request.user.id,
            supervisor_employee_id=int(supervisor_id),
            reason=reason,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=ProjectTeamSerializer(team, context={'request': request}).data,
            message='تم اعتماد الفريق وتعيين المشرف الأكاديمي بنجاح'
        )

    @action(detail=True, methods=['post', 'patch'], url_path='reassign-supervisor')
    def reassign_supervisor(self, request, pk=None):
        """إعادة تعيين المشرف الأكاديمي لفريق معتمد أو قيد التنفيذ"""
        team = self.get_object()
        new_supervisor_id = (
            request.data.get('new_supervisor_id')
            or request.data.get('supervisor_employee_id')
            or request.data.get('fk_supervisor_employee_id')
        )
        reason = request.data.get('reason', '')
        if not new_supervisor_id:
            raise ValidationException('يجب تحديد معرف المشرف الأكاديمي الجديد.')
        team = TeamService.reassign_supervisor(
            team=team,
            new_supervisor_id=int(new_supervisor_id),
            reason=reason,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=ProjectTeamSerializer(team, context={'request': request}).data,
            message='تمت إعادة تعيين المشرف الأكاديمي بنجاح'
        )

    @action(detail=True, methods=['patch', 'post'], url_path='reject')
    def reject(self, request, pk=None):
        """WF11: رفض الفريق وتحرير مقاعد الطلاب"""
        team = self.get_object()
        reason = request.data.get('reason', '')
        if not reason or not str(reason).strip():
            raise ValidationException('يجب تحديد سبب رفض الفريق.')

        team = TeamService.reject_team(
            team=team,
            actor_user_id=request.user.id,
            reason=reason,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=ProjectTeamSerializer(team, context={'request': request}).data,
            message='تم رفض الفريق وتحرير مقاعد الأعضاء'
        )

    @action(detail=True, methods=['post', 'patch'], url_path='withdraw-direct')
    def withdraw_direct(self, request, pk=None):
        """WF19 & BR20: الانسحاب المباشر قبل اعتماد الفريق مع نقل صفة الممثل تلقائياً"""
        team = self.get_object()
        team = TeamService.withdraw_before_approval(
            team=team,
            actor_user=request.user,
            student_id=request.data.get('student_id'),
            reason=request.data.get('reason', ''),
            request=request,
        )
        return ResponseHandler.success(
            data=ProjectTeamSerializer(team, context={'request': request}).data,
            message='تم الانسحاب المباشر من الفريق وتحديث حالة المقاعد بنجاح'
        )

    @action(detail=True, methods=['post', 'patch'], url_path='complete-project')
    def complete_project(self, request, pk=None):
        """WF26: إتمام تنفيذ المشروع وأرشفته في سجل المشاريع المنفذة"""
        import json as _json
        team = self.get_object()
        raw_methodologies = request.data.get('methodologies', [])
        if isinstance(raw_methodologies, str):
            raw_str = raw_methodologies.strip()
            if raw_str.startswith('['):
                try:
                    raw_methodologies = _json.loads(raw_str)
                except ValueError:
                    raw_methodologies = [raw_str]
            elif raw_str:
                raw_methodologies = [m.strip() for m in raw_str.split(',') if m.strip()]
            else:
                raw_methodologies = []
        executed = ExecutionService.complete_and_archive_project(
            team=team,
            actor_user=request.user,
            outcome_summary=request.data.get('outcome_summary', ''),
            recommendations=request.data.get('recommendations', ''),
            methodologies=raw_methodologies,
            final_score=request.data.get('final_score'),
            summary_file=request.FILES.get('summary_file'),
            fk_thesis_id=request.data.get('fk_thesis_id'),
            request=request,
        )
        from gpms.serializers import ExecutedProjectSerializer
        return ResponseHandler.success(
            data=ExecutedProjectSerializer(executed).data,
            message='تم إتمام المشروع وأرشفته في سجل المشاريع المنفذة بنجاح'
        )

    @action(detail=True, methods=['get'], url_path='members')
    def members(self, request, pk=None):
        """قائمة أعضاء الفريق"""
        team = self.get_object()
        members = team.members.filter(is_deleted=False).select_related(
            'fk_student',
            'fk_student_batch__fk_batch__fk_specialization__fk_section',
        ).order_by('-is_representative', 'joined_at')
        return ResponseHandler.success(
            data=TeamMemberSerializer(members, many=True).data
        )

    @action(detail=True, methods=['post', 'patch'], url_path='transfer-representative')
    def transfer_representative(self, request, pk=None):
        """QA-019 / BR24: نقل صفة ممثل الفريق إلى عضو نشط آخر"""
        team = self.get_object()
        member_id = request.data.get('member_id') or request.data.get('fk_member')
        if not member_id:
            raise ValidationException('يجب تحديد معرف العضو النشط المراد نقل التمثيل إليه.')
        team = TeamService.transfer_representative(
            team=team,
            new_representative_member_id=int(member_id),
            actor_user=request.user,
            reason=request.data.get('reason', ''),
            request=request,
        )
        return ResponseHandler.success(
            data=ProjectTeamSerializer(team, context={'request': request}).data,
            message='تم نقل صفة ممثل الفريق بنجاح'
        )

    @action(detail=True, methods=['get'], url_path='decision-logs')
    def decision_logs(self, request, pk=None):
        """QA-019: سجل قرارات الفريق التاريخي (مع عزل الطالب لفريقه فقط)"""
        team = self.get_object()
        user = request.user
        if not _is_privileged_user(user) and _is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            is_member = student and team.members.filter(
                fk_student_id=student.id,
                status=MemberStatusChoices.ACTIVE,
                is_deleted=False,
            ).exists()
            if not is_member:
                raise PermissionDenied('لا يمكنك استعراض سجل قرارات فريق لا تنتمي إليه.')
        logs = team.decision_logs.filter(is_deleted=False).select_related('fk_actor').order_by('-created_at')
        return ResponseHandler.success(
            data=TeamDecisionLogSerializer(logs, many=True).data
        )

    @action(detail=True, methods=['get'], url_path='join-requests')
    def join_requests(self, request, pk=None):
        """طلبات الانضمام للفريق مرتبة حسب الأسبقية FIFO (مع عزل الطالب)"""
        team = self.get_object()
        user = request.user
        requests_qs = team.join_requests.filter(is_deleted=False).select_related(
            'fk_student',
            'fk_student_batch__fk_batch__fk_specialization__fk_section',
        ).order_by('submitted_at', 'id')
        if not _is_privileged_user(user) and _is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            if not student:
                return ResponseHandler.success(data=[])
            is_rep = team.members.filter(
                fk_student_id=student.id,
                status=MemberStatusChoices.ACTIVE,
                is_representative=True,
                is_deleted=False,
            ).exists()
            if not is_rep:
                requests_qs = requests_qs.filter(fk_student_id=student.id)
        return ResponseHandler.success(
            data=TeamJoinRequestSerializer(requests_qs, many=True).data
        )


class TeamMemberMVS(GPMSScopedMVS):
    queryset = TeamMember.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_team__fk_project',
        'fk_student',
        'fk_student_batch__fk_batch__fk_specialization__fk_section',
    ).order_by('fk_team_id', '-is_representative', 'joined_at', 'id')
    serializer_class = TeamMemberSerializer
    branch_lookup_field = 'fk_team__fk_branch_id'

    def _require_central_for_direct_mutation(self, request):
        GPMSAccessControl.require_roles(
            request.user,
            [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY],
            'تعديل عضويات الفرق مباشرة محصور بالإدارة المركزية فقط؛ يجب استخدام إجراءات TeamService المعتمدة.',
        )

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if _is_privileged_user(user):
            return qs

        if _is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            if not student:
                return qs.none()
            active_team_ids = list(
                TeamMember.objects.filter(
                    fk_student_id=student.id,
                    status=MemberStatusChoices.ACTIVE,
                    is_deleted=False,
                ).values_list('fk_team_id', flat=True)
            )
            if not active_team_ids:
                return qs.none()
            return qs.filter(fk_team_id__in=active_team_ids)

        if _is_supervisor_user(user):
            emp = GPMSAccessControl.get_employee_for_user(user)
            if not emp:
                return qs.none()
            return qs.filter(fk_team__fk_supervisor_employee_id=emp.id)

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed_sections = GPMSAccessControl.get_chair_section_ids(user)
            if not headed_sections:
                return qs.none()
            return qs.filter(
                Q(fk_team__fk_section_id__in=headed_sections)
                | Q(fk_team__status=TeamStatusChoices.PENDING_SECTION)
            )

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles or GPMSRoleChoices.R03_DATA_ENTRY in roles:
            return qs

        return qs.none()

    @handle_exceptions
    def create(self, request, *args, **kwargs):
        self._require_central_for_direct_mutation(request)
        return super().create(request, *args, **kwargs)

    @handle_exceptions
    def update(self, request, *args, **kwargs):
        self._require_central_for_direct_mutation(request)
        return super().update(request, *args, **kwargs)

    @handle_exceptions
    def partial_update(self, request, *args, **kwargs):
        self._require_central_for_direct_mutation(request)
        return super().partial_update(request, *args, **kwargs)

    def validate_destroy(self, instance):
        self._require_central_for_direct_mutation(self.request)


class TeamJoinRequestMVS(GPMSScopedMVS):
    queryset = TeamJoinRequest.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_team__fk_project',
        'fk_student',
        'fk_student_batch__fk_batch__fk_specialization__fk_section',
    ).order_by('submitted_at', 'id')
    serializer_class = TeamJoinRequestSerializer
    branch_lookup_field = 'fk_team__fk_branch_id'

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if _is_privileged_user(user):
            return qs

        if _is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            if not student:
                return qs.none()
            rep_team_ids = list(
                TeamMember.objects.filter(
                    fk_student_id=student.id,
                    status=MemberStatusChoices.ACTIVE,
                    is_representative=True,
                    is_deleted=False,
                ).values_list('fk_team_id', flat=True)
            )
            q = Q(fk_student_id=student.id)
            if rep_team_ids:
                q |= Q(fk_team_id__in=rep_team_ids)
            return qs.filter(q).distinct()

        if _is_supervisor_user(user):
            emp = GPMSAccessControl.get_employee_for_user(user)
            if not emp:
                return qs.none()
            return qs.filter(fk_team__fk_supervisor_employee_id=emp.id)

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed_sections = GPMSAccessControl.get_chair_section_ids(user)
            if not headed_sections:
                return qs.none()
            return qs.filter(fk_team__fk_section_id__in=headed_sections)

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            return qs

        return qs.none()

    def perform_create(self, serializer):
        team = serializer.validated_data.get('fk_team')
        reason = serializer.validated_data.get('reason') or self.request.data.get('notes', '')
        student_obj = serializer.validated_data.get('fk_student')
        student_id = (
            getattr(student_obj, 'id', None)
            or serializer.validated_data.get('fk_student_id')
            or self.request.data.get('fk_student_id')
            or self.request.data.get('student_id')
        )
        instance = TeamService.submit_join_request(
            team=team,
            actor_user=self.request.user,
            reason=reason,
            student_id=student_id,
            request=self.request,
        )
        serializer.instance = instance
        return instance

    @action(detail=True, methods=['patch', 'post'], url_path='approve')
    def approve(self, request, pk=None):
        """WF17 & BR18–BR19: قبول طلب الانضمام حسب أسبقية التقديم FIFO"""
        join_request = self.get_object()
        reason = request.data.get('reason', 'قبول طلب الانضمام')
        result = TeamService.process_join_request(
            join_request=join_request,
            actor_user_id=request.user.id,
            approve=True,
            reason=reason,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=TeamJoinRequestSerializer(result).data,
            message='تم قبول طلب الانضمام وإضافة العضو للفريق'
        )

    @action(detail=True, methods=['patch', 'post'], url_path='reject')
    def reject(self, request, pk=None):
        """WF17: رفض طلب الانضمام"""
        join_request = self.get_object()
        reason = request.data.get('reason', '')
        if not reason or not str(reason).strip():
            raise ValidationException('يجب تحديد سبب رفض طلب الانضمام.')
        result = TeamService.process_join_request(
            join_request=join_request,
            actor_user_id=request.user.id,
            approve=False,
            reason=reason,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=TeamJoinRequestSerializer(result).data,
            message='تم رفض طلب الانضمام'
        )

    @action(detail=True, methods=['post', 'patch'], url_path='cancel')
    def cancel(self, request, pk=None):
        """إلغاء طلب الانضمام المعلق بواسطة الطالب صاحب الطلب أو الإدارة المركزية"""
        join_request = self.get_object()
        result = TeamService.cancel_join_request(
            join_request=join_request,
            actor_user=request.user,
            reason=request.data.get('reason', ''),
            request=request,
        )
        return ResponseHandler.success(
            data=TeamJoinRequestSerializer(result).data,
            message='تم إلغاء طلب الانضمام بنجاح'
        )


class TeamWithdrawalRequestMVS(GPMSScopedMVS):
    queryset = TeamWithdrawalRequest.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_team__fk_project',
        'fk_member__fk_student',
        'fk_member__fk_student_batch',
    ).order_by('-created_at')
    serializer_class = TeamWithdrawalRequestSerializer
    branch_lookup_field = 'fk_team__fk_branch_id'

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if _is_privileged_user(user):
            return qs

        if _is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            if not student:
                return qs.none()
            rep_team_ids = list(
                TeamMember.objects.filter(
                    fk_student_id=student.id,
                    status=MemberStatusChoices.ACTIVE,
                    is_representative=True,
                    is_deleted=False,
                ).values_list('fk_team_id', flat=True)
            )
            q = Q(fk_member__fk_student_id=student.id)
            if rep_team_ids:
                q |= Q(fk_team_id__in=rep_team_ids)
            return qs.filter(q).distinct()

        if _is_supervisor_user(user):
            emp = GPMSAccessControl.get_employee_for_user(user)
            if not emp:
                return qs.none()
            return qs.filter(fk_team__fk_supervisor_employee_id=emp.id)

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed_sections = GPMSAccessControl.get_chair_section_ids(user)
            if not headed_sections:
                return qs.none()
            return qs.filter(fk_team__fk_section_id__in=headed_sections)

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            return qs

        return qs.none()

    def perform_create(self, serializer):
        reason = serializer.validated_data.get('reason') or self.request.data.get('notes', '')
        member = serializer.validated_data.get('fk_member')
        team = serializer.validated_data.get('fk_team')
        instance = TeamService.submit_withdrawal_request(
            actor_user=self.request.user,
            reason=reason,
            member_id=member.id if member else self.request.data.get('fk_member'),
            team_id=team.id if team else self.request.data.get('fk_team'),
            request=self.request,
        )
        serializer.instance = instance
        return instance

    @action(detail=True, methods=['patch', 'post'], url_path='approve')
    def approve(self, request, pk=None):
        """WF18 & BR21–BR24: قبول طلب الانسحاب بعد الاعتماد"""
        withdrawal = self.get_object()
        reason = request.data.get('reason', 'قبول طلب الانسحاب')
        result = TeamService.process_withdrawal_request(
            withdrawal_request=withdrawal,
            actor_user_id=request.user.id,
            approve=True,
            reason=reason,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=TeamWithdrawalRequestSerializer(result).data,
            message='تم قبول طلب الانسحاب وتحديث عضويات الفريق'
        )

    @action(detail=True, methods=['patch', 'post'], url_path='reject')
    def reject(self, request, pk=None):
        """WF18: رفض طلب الانسحاب"""
        withdrawal = self.get_object()
        reason = request.data.get('reason', '')
        if not reason or not str(reason).strip():
            raise ValidationException('يجب تحديد سبب رفض طلب الانسحاب.')
        result = TeamService.process_withdrawal_request(
            withdrawal_request=withdrawal,
            actor_user_id=request.user.id,
            approve=False,
            reason=reason,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=TeamWithdrawalRequestSerializer(result).data,
            message='تم رفض طلب الانسحاب'
        )

    @action(detail=True, methods=['post', 'patch'], url_path='cancel')
    def cancel(self, request, pk=None):
        """إلغاء طلب الانسحاب المعلق بواسطة الطالب صاحب الطلب أو الإدارة المركزية"""
        withdrawal = self.get_object()
        result = TeamService.cancel_withdrawal_request(
            withdrawal_request=withdrawal,
            actor_user=request.user,
            reason=request.data.get('reason', ''),
            request=request,
        )
        return ResponseHandler.success(
            data=TeamWithdrawalRequestSerializer(result).data,
            message='تم إلغاء طلب الانسحاب بنجاح'
        )


class TeamDecisionLogMVS(GPMSScopedMVS):
    queryset = TeamDecisionLog.objects.filter(
        is_deleted=False
    ).select_related('fk_team__fk_project', 'fk_actor').order_by('-created_at')
    serializer_class = TeamDecisionLogSerializer
    branch_lookup_field = 'fk_team__fk_branch_id'
    enable_actions = ['list', 'retrieve', 'filter']

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if _is_privileged_user(user):
            return qs

        if _is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            if not student:
                return qs.none()
            active_team_ids = list(
                TeamMember.objects.filter(
                    fk_student_id=student.id,
                    status=MemberStatusChoices.ACTIVE,
                    is_deleted=False,
                ).values_list('fk_team_id', flat=True)
            )
            if not active_team_ids:
                return qs.none()
            return qs.filter(fk_team_id__in=active_team_ids)

        if _is_supervisor_user(user):
            emp = GPMSAccessControl.get_employee_for_user(user)
            if not emp:
                return qs.none()
            return qs.filter(fk_team__fk_supervisor_employee_id=emp.id)

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed_sections = GPMSAccessControl.get_chair_section_ids(user)
            if not headed_sections:
                return qs.none()
            return qs.filter(fk_team__fk_section_id__in=headed_sections)

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            return qs

        return qs.none()


class TeamInvitationMVS(GPMSScopedMVS):
    queryset = TeamInvitation.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_team__fk_project',
        'fk_invited_student',
        'fk_invited_by',
    ).order_by('-created_at', '-id')
    serializer_class = TeamInvitationSerializer
    branch_lookup_field = 'fk_team__fk_branch_id'

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if _is_privileged_user(user):
            return qs

        if _is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            if not student:
                return qs.none()
            rep_team_ids = list(
                TeamMember.objects.filter(
                    fk_student_id=student.id,
                    status=MemberStatusChoices.ACTIVE,
                    is_representative=True,
                    is_deleted=False,
                ).values_list('fk_team_id', flat=True)
            )
            q = Q(fk_invited_student_id=student.id)
            if rep_team_ids:
                q |= Q(fk_team_id__in=rep_team_ids)
            return qs.filter(q).distinct()

        if _is_supervisor_user(user):
            emp = GPMSAccessControl.get_employee_for_user(user)
            if not emp:
                return qs.none()
            return qs.filter(fk_team__fk_supervisor_employee_id=emp.id)

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed_sections = GPMSAccessControl.get_chair_section_ids(user)
            if not headed_sections:
                return qs.none()
            return qs.filter(fk_team__fk_section_id__in=headed_sections)

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            return qs

        return qs.none()

    def perform_create(self, serializer):
        team = serializer.validated_data.get('fk_team')
        invited_student = serializer.validated_data.get('fk_invited_student')
        invited_student_id = (
            getattr(invited_student, 'id', None)
            or serializer.validated_data.get('fk_invited_student_id')
            or self.request.data.get('fk_invited_student_id')
            or self.request.data.get('invited_student_id')
        )
        message = serializer.validated_data.get('message', '')
        invitation = TeamService.send_team_invitation(
            team=team,
            invited_student_id=invited_student_id,
            message=message,
            actor_user=self.request.user,
            request=self.request,
        )
        serializer.instance = invitation
        return invitation

    @action(detail=True, methods=['post', 'patch'], url_path='accept')
    @handle_exceptions
    def accept(self, request, pk=None):
        invitation = self.get_object()
        invitation = TeamService.accept_team_invitation(
            invitation=invitation,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=TeamInvitationSerializer(invitation, context={'request': request}).data,
            message='تم قبول الدعوة والانضمام إلى الفريق بنجاح',
        )

    @action(detail=True, methods=['post', 'patch'], url_path='decline')
    @handle_exceptions
    def decline(self, request, pk=None):
        invitation = self.get_object()
        invitation = TeamService.decline_team_invitation(
            invitation=invitation,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=TeamInvitationSerializer(invitation, context={'request': request}).data,
            message='تم رفض دعوة الانضمام',
        )

    @action(detail=True, methods=['post', 'patch'], url_path='cancel')
    @handle_exceptions
    def cancel(self, request, pk=None):
        invitation = self.get_object()
        invitation = TeamService.cancel_team_invitation(
            invitation=invitation,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=TeamInvitationSerializer(invitation, context={'request': request}).data,
            message='تم إلغاء دعوة الانضمام',
        )
