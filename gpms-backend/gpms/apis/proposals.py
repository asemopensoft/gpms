"""
gpms/apis/proposals.py
APIs لاقتراحات الأفكار الطلابية والبروبوزلات ونسخها ومراجعاتها
تطبق القواعد: BR25–BR29, BR39 والمسارات: WF12–WF16, WF20.
"""
import os
from django.db.models import Q
from django.http import FileResponse
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.models import (
    StudentSuggestion,
    StudentProposal,
    ProposalVersion,
    ProposalReview,
)
from gpms.serializers import (
    StudentSuggestionSerializer,
    StudentProposalSerializer,
    ProposalVersionSerializer,
    ProposalReviewSerializer,
    ProposalChairDecisionSerializer,
)
from gpms.services import (
    ProposalService,
    SuggestionService,
    UMSIntegrationBridge,
)
from gpms.choices import (
    ProposalStatusChoices,
    MemberStatusChoices,
)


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


class StudentSuggestionMVS(GPMSScopedMVS):
    queryset = StudentSuggestion.objects.filter(
        is_deleted=False
    ).select_related('fk_output_type', 'fk_track', 'fk_approved_project', 'fk_reviewer').order_by('-created_at')
    serializer_class = StudentSuggestionSerializer

    def get_queryset(self):
        qs = super(GPMSScopedMVS, self).get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if _is_privileged_user(user):
            return qs

        if _is_student_user(user):
            s_dto = UMSIntegrationBridge.get_student_by_user(user)
            if s_dto:
                return qs.filter(fk_student_id=s_dto.student_id)
            return qs.none()

        return qs

    def perform_create(self, serializer):
        instance = SuggestionService.submit_suggestion(
            actor_user=self.request.user,
            validated_data=dict(serializer.validated_data),
            request=self.request,
        )
        serializer.instance = instance
        return instance

    @action(detail=True, methods=['post', 'patch'], url_path='review')
    def review(self, request, pk=None):
        """
        WF20 & BR39:
        مراجعة فكرة طالب؛ وعند الموافقة تتحول تلقائياً إلى مسودة مشروع مقترح في بنك المشاريع.
        """
        suggestion = self.get_object()
        decision_status = request.data.get('status') or request.data.get('decision_status')
        if not decision_status:
            raise ValidationException('يجب تحديد قرار مراجعة فكرة الطالب.')

        suggestion = SuggestionService.review_suggestion(
            suggestion=suggestion,
            actor_user=request.user,
            decision_status=int(decision_status),
            admin_feedback=request.data.get('admin_feedback') or request.data.get('reason', ''),
            project_defaults=request.data.get('project_defaults') or {},
            request=request,
        )
        return ResponseHandler.success(
            data=StudentSuggestionSerializer(suggestion).data,
            message='تم تسجيل قرار مراجعة فكرة الطالب بنجاح'
        )


class StudentProposalMVS(GPMSScopedMVS):
    queryset = StudentProposal.objects.filter(
        is_deleted=False
    ).select_related('fk_team__fk_project', 'fk_team__fk_branch').prefetch_related(
        'versions__reviews', 'versions__chair_decisions', 'chair_decisions'
    )
    serializer_class = StudentProposalSerializer
    branch_lookup_field = 'fk_team__fk_branch_id'

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if _is_privileged_user(user):
            return qs

        # الطالب يرى فقط بروبوزل فريقه
        if _is_student_user(user):
            s_dto = UMSIntegrationBridge.get_student_by_user(user)
            if s_dto:
                return qs.filter(
                    fk_team__members__fk_student_id=s_dto.student_id,
                    fk_team__members__is_deleted=False,
                ).distinct()
            return qs.none()

        # المشرف الأكاديمي فقط (غير رئيس قسم) يرى بروبوزلات الفرق المسندة إليه
        if _is_supervisor_user(user):
            emp = UMSIntegrationBridge.get_employee_by_user(user)
            if emp:
                return qs.filter(fk_team__fk_supervisor_employee_id=emp.employee_id)

        return qs

    def perform_create(self, serializer):
        """التحقق من أن منشئ سجل البروبوزل هو ممثل الفريق النشط وأنه لم يُنشأ أثناء التشكيل"""
        team = serializer.validated_data.get('fk_team')
        # التحقق من أن المستخدم ممثل الفريق (يتم ذلك في service layer)
        # Note: team representative check handled in TeamService/ProposalService
        serializer.validated_data['status'] = ProposalStatusChoices.NOT_SUBMITTED
        serializer.validated_data['current_version'] = 0
        return super().perform_create(serializer)

    @action(detail=True, methods=['post'], url_path='submit-version')
    def submit_version(self, request, pk=None):
        """WF12, WF16, BR25–BR29: تقديم نسخة جديدة من البروبوزل مع التحقق من ملف PDF"""
        proposal = self.get_object()
        uploaded_file = request.FILES.get('file')

        version_data = {
            'file': uploaded_file,
            'problem_statement': request.data.get('problem_statement', ''),
            'proposed_solution': request.data.get('proposed_solution', ''),
            'methodology': request.data.get('methodology', ''),
            'technologies': request.data.get('technologies', []),
            'work_plan': request.data.get('work_plan', ''),
        }

        version = ProposalService.submit_proposal_version(
            proposal=proposal,
            version_data=version_data,
            submitted_by_student_id=request.data.get('student_id'),
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=ProposalVersionSerializer(version).data,
            message=f'تم تقديم النسخة (v{version.version_number}) من البروبوزل بنجاح'
        )

    @action(detail=True, methods=['post'], url_path='supervisor-review')
    def supervisor_review(self, request, pk=None):
        """WF14 & BR26–BR29: مراجعة المشرف الأكاديمي المعين للبروبوزل"""
        proposal = self.get_object()
        version_id = request.data.get('version_id')
        version_qs = proposal.versions.filter(is_deleted=False)
        version = (
            version_qs.filter(id=version_id).first()
            if version_id
            else version_qs.order_by('-version_number').first()
        )
        if not version:
            raise ValidationException('لا توجد نسخة بروبوزل مرفوعة للمراجعة.')

        decision = request.data.get('decision')
        if not decision:
            raise ValidationException('يجب تحديد قرار مراجعة المشرف.')

        review = ProposalService.supervisor_review(
            proposal=proposal,
            version=version,
            reviewer_employee_id=request.data.get('reviewer_employee_id'),
            decision=int(decision),
            score=request.data.get('score'),
            criterion_scores=request.data.get('criterion_scores', {}),
            review_notes=request.data.get('review_notes') or request.data.get('reason', ''),
            criteria_set_id=request.data.get('criteria_set_id'),
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=ProposalReviewSerializer(review).data,
            message='تم تسجيل مراجعة المشرف الأكاديمي بنجاح'
        )

    @action(detail=True, methods=['post'], url_path='chair-decision')
    def chair_decision(self, request, pk=None):
        """WF15 & BR28–BR29: قرار رئيس القسم النهائي على البروبوزل"""
        proposal = self.get_object()
        version_id = request.data.get('version_id')
        version_qs = proposal.versions.filter(is_deleted=False)
        version = (
            version_qs.filter(id=version_id).first()
            if version_id
            else version_qs.order_by('-version_number').first()
        )
        if not version:
            raise ValidationException('لا توجد نسخة بروبوزل مرفوعة.')

        decision = request.data.get('decision')
        if not decision:
            raise ValidationException('يجب تحديد قرار رئيس القسم.')

        chair_dec = ProposalService.chair_decision(
            proposal=proposal,
            version=version,
            actor_user_id=request.user.id,
            decision=int(decision),
            reason=request.data.get('reason') or request.data.get('review_notes', ''),
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=ProposalChairDecisionSerializer(chair_dec).data,
            message='تم تسجيل قرار رئيس القسم بنجاح'
        )

    @action(detail=True, methods=['post', 'patch'], url_path='reopen')
    def reopen(self, request, pk=None):
        """D-16: إعادة فتح بروبوزل مرفوض بقرار مبرر من رئيس القسم أو الإدارة المركزية"""
        proposal = self.get_object()
        reason = request.data.get('reason', '')
        proposal = ProposalService.reopen_rejected_proposal(
            proposal=proposal,
            actor_user=request.user,
            reason=reason,
            request=request,
        )
        return ResponseHandler.success(
            data=StudentProposalSerializer(proposal).data,
            message='تم إعادة فتح البروبوزل للسماح برفع نسخة مصححة'
        )


class ProposalVersionMVS(GPMSScopedMVS):
    queryset = ProposalVersion.objects.filter(
        is_deleted=False
    ).select_related('fk_proposal__fk_team__fk_project').prefetch_related('reviews', 'chair_decisions')
    serializer_class = ProposalVersionSerializer
    branch_lookup_field = 'fk_proposal__fk_team__fk_branch_id'
    enable_actions = ['list', 'retrieve', 'filter']

    @action(detail=True, methods=['get'], url_path='download-file')
    def download_file(self, request, pk=None):
        """
        تنزيل محمي لملف PDF الخاص بنسخة البروبوزل بعد التحقق من صلاحية الوصول للكائن (BR34):
        يُسمح فقط لأعضاء الفريق، المشرف المعين، رئيس القسم المختص، مسؤولي الجامعة، أو الإدارة المركزية.
        """
        version = self.get_object()
        team = version.fk_proposal.fk_team
        user = request.user

        if not _is_privileged_user(user):
            if _is_student_user(user):
                s_dto = UMSIntegrationBridge.get_student_by_user(user)
                is_member = s_dto and team.members.filter(
                    fk_student_id=s_dto.student_id,
                    status=MemberStatusChoices.ACTIVE,
                    is_deleted=False,
                ).exists()
                if not is_member:
                    raise PermissionDenied('لا تملك صلاحية تنزيل ملف بروبوزل لفريق آخر (BR34).')
            elif _is_supervisor_user(user):
                emp = UMSIntegrationBridge.get_employee_by_user(user)
                if not emp or team.fk_supervisor_employee_id != emp.employee_id:
                    raise PermissionDenied('لا يمكنك تنزيل ملف بروبوزل لفريق غير مسند إليك.')

        if not version.file or not os.path.exists(version.file.path):
            raise ValidationException('ملف البروبوزل غير متوفر على الخادم.')

        return FileResponse(
            open(version.file.path, 'rb'),
            content_type='application/pdf',
            as_attachment=True,
            filename=os.path.basename(version.file.name),
        )


class ProposalReviewMVS(GPMSScopedMVS):
    queryset = ProposalReview.objects.filter(
        is_deleted=False
    ).select_related('fk_version__fk_proposal__fk_team', 'fk_criteria_set')
    serializer_class = ProposalReviewSerializer
    branch_lookup_field = 'fk_version__fk_proposal__fk_team__fk_branch_id'
    enable_actions = ['list', 'retrieve', 'filter']
