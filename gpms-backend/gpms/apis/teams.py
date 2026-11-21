"""
gpms/apis/teams.py
APIs للفرق وطلبات العضوية وسجل القرارات
تطبق القواعد: BR12–BR24, BR38 والمسارات: WF07–WF11, WF17–WF19.
"""
from django.db.models import Q
from rest_framework.decorators import action
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.models import (
    SuggestedProject,
    ProjectTeam,
    TeamMember,
    TeamJoinRequest,
    TeamWithdrawalRequest,
    TeamDecisionLog,
)
from gpms.serializers import (
    ProjectTeamSerializer,
    ProjectTeamListSerializer,
    TeamMemberSerializer,
    TeamJoinRequestSerializer,
    TeamWithdrawalRequestSerializer,
    TeamDecisionLogSerializer,
)
from gpms.services import TeamService, ExecutionService, UMSIntegrationBridge
from gpms.choices import TeamStatusChoices, MemberStatusChoices


def _is_student_user(user) -> bool:
    """هل المستخدم طالب؟"""
    if not user or not getattr(user, 'is_authenticated', False):
        return False
    ut_name = (getattr(getattr(user, 'fk_user_type', None), 'name_en', '') or '').lower()
    ut_id = getattr(user, 'fk_user_type_id', None)
    uname = (getattr(user, 'username', '') or '').lower()
    return ut_id == 2 or ut_name == 'student' or uname.startswith('student')


def _is_supervisor_user(user) -> bool:
    """هل المستخدم مشرف أكاديمي؟"""
    if not user or not getattr(user, 'is_authenticated', False):
        return False
    ut_name = (getattr(getattr(user, 'fk_user_type', None), 'name_en', '') or '').lower()
    return 'supervisor' in ut_name or 'teacher' in ut_name


def _is_privileged_user(user) -> bool:
    """هل المستخدم مدير مركزي أو سوبريوزر؟"""
    return getattr(user, 'is_superuser', False) or getattr(user, 'is_manager', False)


class ProjectTeamMVS(GPMSScopedMVS):
    queryset = ProjectTeam.objects.filter(
        is_deleted=False
    ).select_related('fk_project', 'fk_branch').prefetch_related('members')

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
            s_dto = UMSIntegrationBridge.get_student_by_user(user)
            if s_dto:
                return qs.filter(
                    Q(fk_branch_id=s_dto.branch_id)
                    | Q(members__fk_student_id=s_dto.student_id, members__is_deleted=False)
                ).distinct()
            return qs

        # المشرف الأكاديمي فقط (غير رئيس قسم) يرى الفرق المسندة إليه أو فرق جامعته
        if _is_supervisor_user(user):
            emp = UMSIntegrationBridge.get_employee_by_user(user)
            if emp:
                return qs.filter(
                    Q(fk_supervisor_employee_id=emp.employee_id)
                    | Q(fk_section_id=emp.section_id)
                ).distinct()

        return qs

    def perform_create(self, serializer):
        """إذا أنشأ الطالب فريقاً عبر POST القياسي، يمر عبر TeamService.create_team_by_student"""
        user = self.request.user
        project = serializer.validated_data.get('fk_project')

        # الطلاب فقط يمرون عبر مسار create_team_by_student
        # المدراء/المشرفون يمرون عبر المسار الإداري مباشرة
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

        # إنشاء إداري مباشر بدون طالب
        serializer.validated_data['status'] = TeamStatusChoices.FORMING
        serializer.validated_data.setdefault('min_size_at_creation', project.min_team_size)
        serializer.validated_data.setdefault('capacity_snapshot', project.max_team_size)
        serializer.validated_data.setdefault('fk_academic_year_id', 2026)
        return super().perform_create(serializer)

    @action(detail=False, methods=['get'], url_path='my-team')
    def my_team(self, request):
        """استرجاع الفريق النشط الحالي للطالب المتصل"""
        s_dto = UMSIntegrationBridge.get_student_by_user(request.user)
        if not s_dto:
            return ResponseHandler.success(data=None)

        membership = TeamMember.objects.filter(
            fk_student_id=s_dto.student_id,
            status=MemberStatusChoices.ACTIVE,
            is_deleted=False,
            fk_team__is_deleted=False,
        ).select_related('fk_team__fk_project', 'fk_team__fk_branch').first()

        if not membership:
            return ResponseHandler.success(data=None)

        return ResponseHandler.success(
            data=ProjectTeamSerializer(membership.fk_team).data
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
            data=ProjectTeamSerializer(team).data,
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
                'member': TeamMemberSerializer(member).data,
                'team': ProjectTeamSerializer(team).data,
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
            data=ProjectTeamSerializer(team).data,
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
            data=ProjectTeamSerializer(team).data,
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
            data=ProjectTeamSerializer(team).data,
            message='تم اعتماد الفريق وتعيين المشرف الأكاديمي بنجاح'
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
            data=ProjectTeamSerializer(team).data,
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
            data=ProjectTeamSerializer(team).data,
            message='تم الانسحاب المباشر من الفريق وتحديث حالة المقاعد بنجاح'
        )

    @action(detail=True, methods=['post', 'patch'], url_path='complete-project')
    def complete_project(self, request, pk=None):
        """WF26: إتمام تنفيذ المشروع وأرشفته في سجل المشاريع المنفذة"""
        team = self.get_object()
        executed = ExecutionService.complete_and_archive_project(
            team=team,
            actor_user=request.user,
            outcome_summary=request.data.get('outcome_summary', ''),
            recommendations=request.data.get('recommendations', ''),
            methodologies=request.data.get('methodologies', []),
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
        members = team.members.filter(is_deleted=False).order_by('-is_representative', 'joined_at')
        return ResponseHandler.success(
            data=TeamMemberSerializer(members, many=True).data
        )

    @action(detail=True, methods=['get'], url_path='join-requests')
    def join_requests(self, request, pk=None):
        """طلبات الانضمام للفريق مرتبة حسب الأسبقية FIFO"""
        team = self.get_object()
        requests_qs = team.join_requests.filter(is_deleted=False).order_by('submitted_at', 'id')
        return ResponseHandler.success(
            data=TeamJoinRequestSerializer(requests_qs, many=True).data
        )


class TeamMemberMVS(GPMSScopedMVS):
    queryset = TeamMember.objects.filter(
        is_deleted=False
    ).select_related('fk_team__fk_project')
    serializer_class = TeamMemberSerializer
    branch_lookup_field = 'fk_team__fk_branch_id'


class TeamJoinRequestMVS(GPMSScopedMVS):
    queryset = TeamJoinRequest.objects.filter(
        is_deleted=False
    ).select_related('fk_team__fk_project').order_by('submitted_at', 'id')
    serializer_class = TeamJoinRequestSerializer
    branch_lookup_field = 'fk_team__fk_branch_id'

    def perform_create(self, serializer):
        team = serializer.validated_data.get('fk_team')
        reason = serializer.validated_data.get('reason') or self.request.data.get('notes', '')
        student_id = serializer.validated_data.get('fk_student_id') or self.request.data.get('student_id')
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


class TeamWithdrawalRequestMVS(GPMSScopedMVS):
    queryset = TeamWithdrawalRequest.objects.filter(
        is_deleted=False
    ).select_related('fk_team__fk_project', 'fk_member').order_by('-created_at')
    serializer_class = TeamWithdrawalRequestSerializer
    branch_lookup_field = 'fk_team__fk_branch_id'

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


class TeamDecisionLogMVS(GPMSScopedMVS):
    queryset = TeamDecisionLog.objects.filter(
        is_deleted=False
    ).select_related('fk_team__fk_project', 'fk_actor').order_by('-created_at')
    serializer_class = TeamDecisionLogSerializer
    branch_lookup_field = 'fk_team__fk_branch_id'
    enable_actions = ['list', 'retrieve', 'filter']
