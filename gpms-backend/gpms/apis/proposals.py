"""
gpms/apis/proposals.py
APIs لاقتراحات الأفكار الطلابية وخطط المشاريع ونسخها ومراجعاتها
تطبق القواعد: BR25–BR29, BR39 والمسارات: WF12–WF16, WF20.
"""
import io
import os
from django.db.models import Q
from django.http import FileResponse
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from student_affairs.models.Student import Student
from system_management.models.Specialization import Specialization

from .base import GPMSScopedMVS
from gpms.permissions import GPMSAccessControl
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
)
from gpms.choices import (
    GPMSRoleChoices,
    ProposalStatusChoices,
    MemberStatusChoices,
    SuggestionStatusChoices,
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


def _get_branch_student_ids(allowed_branches):
    """إرجاع معرفات الطلاب المنتمين للفروع المسموح بها عبر Django ORM مباشرة على UMS."""
    if not allowed_branches:
        return []
    return list(
        Student.objects.filter(is_deleted=False)
        .filter(
            Q(
                student_batch__is_current=True,
                student_batch__is_deleted=False,
                student_batch__fk_branch_id__in=allowed_branches,
            )
            | Q(fk_user__fk_organization_id__in=allowed_branches)
        )
        .values_list('id', flat=True)
        .distinct()
    )


class StudentSuggestionMVS(GPMSScopedMVS):
    queryset = StudentSuggestion.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_student',
        'fk_student_batch',
        'fk_specialization__fk_section',
        'fk_output_type',
        'fk_track',
        'fk_approved_project',
        'fk_reviewer',
    ).order_by('-created_at')
    serializer_class = StudentSuggestionSerializer

    def get_queryset(self):
        qs = super(GPMSScopedMVS, self).get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if _is_privileged_user(user):
            return qs

        if _is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            if student:
                return qs.filter(fk_student_id=student.id)
            return qs.none()

        roles = GPMSAccessControl.get_user_roles(user)
        allowed_branches = GPMSAccessControl.get_user_branch_ids(user)
        if not allowed_branches:
            return qs.none()

        branch_student_ids = _get_branch_student_ids(allowed_branches)
        qs = qs.filter(fk_student_id__in=branch_student_ids)

        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed_sections = GPMSAccessControl.get_chair_section_ids(user)
            if not headed_sections:
                return qs.none()
            allowed_spec_ids = list(
                Specialization.objects.filter(
                    fk_section_id__in=headed_sections,
                    is_deleted=False,
                ).values_list('id', flat=True)
            )
            qs = qs.filter(
                Q(fk_specialization_id__in=allowed_spec_ids)
                | Q(fk_specialization_id__isnull=True)
            )
            return qs

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles or GPMSRoleChoices.R06_SUPERVISOR in roles or GPMSRoleChoices.R03_DATA_ENTRY in roles:
            return qs

        return qs.none()

    def perform_create(self, serializer):
        instance = SuggestionService.submit_suggestion(
            actor_user=self.request.user,
            validated_data=dict(serializer.validated_data),
            request=self.request,
        )
        serializer.instance = instance
        return instance

    def perform_update(self, serializer):
        instance = self.get_object()
        if instance.status == SuggestionStatusChoices.CONVERTED or instance.fk_approved_project_id:
            raise ValidationException('لا يمكن تعديل فكرة طالب تم تحويلها إلى مسودة مشروع (BR39).')
        user = self.request.user
        if not _is_privileged_user(user) and _is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            if not student or student.id != instance.fk_student_id:
                raise PermissionDenied('لا يمكنك تعديل فكرة طالب آخر.')
            if instance.status not in (SuggestionStatusChoices.PENDING, SuggestionStatusChoices.CHANGES_REQUESTED):
                raise ValidationException('لا يمكن تعديل الفكرة في حالتها الحالية.')
        return super().perform_update(serializer)

    def validate_destroy(self, instance):
        if instance.status == SuggestionStatusChoices.CONVERTED or instance.fk_approved_project_id:
            raise ValidationException('لا يمكن حذف فكرة طالب تم تحويلها إلى مسودة مشروع (BR39).')
        user = self.request.user
        if not _is_privileged_user(user):
            if _is_student_user(user):
                student = GPMSAccessControl.get_student_for_user(user)
                if not student or student.id != instance.fk_student_id:
                    raise PermissionDenied('لا يمكنك حذف فكرة طالب آخر.')
                if instance.status not in (SuggestionStatusChoices.PENDING, SuggestionStatusChoices.CHANGES_REQUESTED):
                    raise ValidationException('لا يمكن حذف الفكرة في حالتها الحالية.')
            else:
                GPMSAccessControl.require_roles(
                    user,
                    [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY, GPMSRoleChoices.R04_UNIVERSITY_ADMIN],
                )

    @action(detail=True, methods=['post', 'patch'], url_path='resubmit')
    def resubmit(self, request, pk=None):
        """إعادة تعديل وإرسال فكرة طالب بعد طلب التعديلات (CHANGES_REQUESTED -> PENDING)"""
        suggestion = self.get_object()
        serializer = self.get_serializer(suggestion, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        suggestion = SuggestionService.resubmit_suggestion(
            suggestion=suggestion,
            actor_user=request.user,
            validated_data=dict(serializer.validated_data),
            request=request,
        )
        return ResponseHandler.success(
            data=StudentSuggestionSerializer(suggestion).data,
            message='تم تحديث وإعادة إرسال فكرة المشروع للمراجعة بنجاح'
        )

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
    ).select_related(
        'fk_team__fk_project',
        'fk_team__fk_branch',
        'fk_team__fk_section',
        'fk_team__fk_academic_year',
        'fk_team__fk_supervisor_employee',
    ).prefetch_related(
        'versions__fk_submitted_by',
        'versions__reviews__fk_reviewer_employee',
        'versions__chair_decisions__fk_actor',
        'chair_decisions__fk_actor',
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

        # الطالب يرى فقط خطة مشروع فريقه
        if _is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            if student:
                return qs.filter(
                    fk_team__members__fk_student_id=student.id,
                    fk_team__members__is_deleted=False,
                ).distinct()
            return qs.none()

        # المشرف الأكاديمي فقط (غير رئيس قسم) يرى خطط المشاريع للفرق المسندة إليه
        if _is_supervisor_user(user):
            emp = GPMSAccessControl.get_employee_for_user(user)
            if emp:
                return qs.filter(fk_team__fk_supervisor_employee_id=emp.id)
            return qs.none()

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed_sections = GPMSAccessControl.get_chair_section_ids(user)
            if not headed_sections:
                return qs.none()
            return qs.filter(fk_team__fk_section_id__in=headed_sections)

        return qs

    def perform_update(self, serializer):
        instance = self.get_object()
        if instance.status == ProposalStatusChoices.FINAL_APPROVED:
            raise ValidationException('لا يمكن تعديل خطة مشروع معتمدة نهائياً (FINAL_APPROVED).')
        return super().perform_update(serializer)

    def validate_destroy(self, instance):
        if instance.status == ProposalStatusChoices.FINAL_APPROVED:
            raise ValidationException('لا يمكن حذف خطة مشروع معتمدة نهائياً (FINAL_APPROVED).')

    def perform_create(self, serializer):
        """QA-005: إنشاء خطة المشروع عبر طبقة الخدمة مع التحقق من ملكية الفريق وممثل الفريق وحالته"""
        team = serializer.validated_data.get('fk_team')
        title = serializer.validated_data.get('title', '')
        instance = ProposalService.create_proposal(
            team=team,
            title=title,
            actor_user=self.request.user,
            request=self.request,
        )
        serializer.instance = instance
        return instance

    @action(detail=False, methods=['post'], url_path='create-with-version')
    def create_with_version(self, request):
        """
        WF12–WF13 / QA-016:
        إنشاء خطة مشروع جديدة مع رفع نسختها الأولى (v1 PDF) ذرياً في طلب واحد لمنع الخطط اليتيمة.
        """
        from gpms.models import ProjectTeam
        team_id = request.data.get('fk_team') or request.data.get('team_id')
        if not team_id:
            raise ValidationException('يجب تحديد الفريق المرتبط بخطة المشروع.')
        team = ProjectTeam.objects.filter(pk=team_id, is_deleted=False).first()
        if not team:
            raise ValidationException('الفريق المحدد غير موجود.')

        version_data = {
            'file': request.FILES.get('file'),
            'problem_statement': request.data.get('problem_statement', ''),
            'proposed_solution': request.data.get('proposed_solution', ''),
            'methodology': request.data.get('methodology', ''),
            'technologies': request.data.get('technologies', []),
            'work_plan': request.data.get('work_plan', ''),
        }

        proposal, version = ProposalService.create_proposal_with_initial_version(
            team=team,
            title=request.data.get('title', ''),
            version_data=version_data,
            submitted_by_student_id=request.data.get('student_id'),
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data={
                'proposal': StudentProposalSerializer(proposal, context={'request': request}).data,
                'version': ProposalVersionSerializer(version, context={'request': request}).data,
            },
            message=f'تم إنشاء خطة المشروع وتقديم النسخة (v{version.version_number}) بنجاح'
        )

    @action(detail=True, methods=['post'], url_path='submit-version')
    def submit_version(self, request, pk=None):
        """WF12, WF16, BR25–BR29: تقديم نسخة جديدة من خطة المشروع مع التحقق من ملف PDF"""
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
            message=f'تم تقديم النسخة (v{version.version_number}) من خطة المشروع بنجاح'
        )

    @action(detail=True, methods=['post'], url_path='supervisor-review')
    def supervisor_review(self, request, pk=None):
        """WF14 & BR26–BR29: مراجعة المشرف الأكاديمي المعين لخطة المشروع"""
        proposal = self.get_object()
        version_id = request.data.get('version_id')
        version_qs = proposal.versions.filter(is_deleted=False)
        version = (
            version_qs.filter(id=version_id).first()
            if version_id
            else version_qs.order_by('-version_number').first()
        )
        if not version:
            raise ValidationException('لا توجد نسخة مرفوعة من خطة المشروع للمراجعة.')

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
        """WF15 & BR28–BR29: قرار رئيس القسم النهائي على خطة المشروع"""
        proposal = self.get_object()
        version_id = request.data.get('version_id')
        version_qs = proposal.versions.filter(is_deleted=False)
        version = (
            version_qs.filter(id=version_id).first()
            if version_id
            else version_qs.order_by('-version_number').first()
        )
        if not version:
            raise ValidationException('لا توجد نسخة مرفوعة من خطة المشروع.')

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
        """D-16: إعادة فتح خطة مشروع مرفوضة بقرار مبرر من رئيس القسم أو الإدارة المركزية"""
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
            message='تم إعادة فتح خطة المشروع للسماح برفع نسخة مصححة'
        )


class ProposalVersionMVS(GPMSScopedMVS):
    queryset = ProposalVersion.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_proposal__fk_team__fk_project',
        'fk_submitted_by',
    ).prefetch_related(
        'reviews__fk_reviewer_employee',
        'chair_decisions__fk_actor',
    )
    serializer_class = ProposalVersionSerializer
    branch_lookup_field = 'fk_proposal__fk_team__fk_branch_id'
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
            return qs.filter(
                fk_proposal__fk_team__members__fk_student_id=student.id,
                fk_proposal__fk_team__members__is_deleted=False,
            ).distinct()

        if _is_supervisor_user(user):
            emp = GPMSAccessControl.get_employee_for_user(user)
            if not emp:
                return qs.none()
            return qs.filter(fk_proposal__fk_team__fk_supervisor_employee_id=emp.id)

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed_sections = GPMSAccessControl.get_chair_section_ids(user)
            if not headed_sections:
                return qs.none()
            return qs.filter(fk_proposal__fk_team__fk_section_id__in=headed_sections)

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            return qs

        return qs.none()

    @action(detail=True, methods=['get'], url_path='download-file')
    def download_file(self, request, pk=None):
        """
        تنزيل محمي لملف PDF الخاص بنسخة خطة المشروع بعد التحقق الصارم من صلاحية الوصول للكائن (BR34):
        يُسمح فقط لأعضاء الفريق، المشرف المعين، رئيس القسم المختص، مسؤولي الجامعة (لنطاقهم)، أو الإدارة المركزية.
        يُمنع مدخل البيانات (R03) والزائر (R08) والطلاب/المشرفون خارج الفريق.
        """
        user = request.user
        roles = GPMSAccessControl.get_user_roles(user)
        if not _is_privileged_user(user):
            allowed_download_roles = {
                GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
                GPMSRoleChoices.R05_DEPT_HEAD,
                GPMSRoleChoices.R06_SUPERVISOR,
                GPMSRoleChoices.R07_STUDENT,
            }
            if not roles.intersection(allowed_download_roles):
                raise PermissionDenied('لا تملك صلاحية تنزيل ملفات خطط المشاريع (BR34).')

        version = self.get_object()
        team = version.fk_proposal.fk_team

        if not _is_privileged_user(user):
            if _is_student_user(user):
                student = GPMSAccessControl.get_student_for_user(user)
                is_member = student and team.members.filter(
                    fk_student_id=student.id,
                    status=MemberStatusChoices.ACTIVE,
                    is_deleted=False,
                ).exists()
                if not is_member:
                    raise PermissionDenied('لا تملك صلاحية تنزيل ملف خطة مشروع لفريق آخر (BR34).')
            elif _is_supervisor_user(user):
                emp = GPMSAccessControl.get_employee_for_user(user)
                if not emp or team.fk_supervisor_employee_id != emp.id:
                    raise PermissionDenied('لا يمكنك تنزيل ملف خطة مشروع لفريق غير مسند إليك.')
            elif GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
                GPMSAccessControl.require_department_head_for_section(
                    user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
                )
            elif GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
                allowed_branches = GPMSAccessControl.get_user_branch_ids(user)
                if not allowed_branches or (team.fk_branch_id and team.fk_branch_id not in allowed_branches):
                    raise PermissionDenied('لا يمكنك تنزيل ملف خطة مشروع خارج نطاق جامعتك.')

        if not version.file or not os.path.exists(version.file.path):
            raise ValidationException('ملف خطة المشروع غير متوفر على الخادم.')

        # QA-018: قراءة الملف داخل سياق مغلق لتفادي بقاء مقبض الملف مفتوحاً على Windows
        with open(version.file.path, 'rb') as fh:
            pdf_bytes = fh.read()

        return FileResponse(
            io.BytesIO(pdf_bytes),
            content_type='application/pdf',
            as_attachment=True,
            filename=os.path.basename(version.file.name),
        )


class ProposalReviewMVS(GPMSScopedMVS):
    queryset = ProposalReview.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_version__fk_proposal__fk_team',
        'fk_criteria_set',
        'fk_reviewer_employee',
    )
    serializer_class = ProposalReviewSerializer
    branch_lookup_field = 'fk_version__fk_proposal__fk_team__fk_branch_id'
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
            return qs.filter(
                fk_version__fk_proposal__fk_team__members__fk_student_id=student.id,
                fk_version__fk_proposal__fk_team__members__is_deleted=False,
            ).distinct()

        if _is_supervisor_user(user):
            emp = GPMSAccessControl.get_employee_for_user(user)
            if not emp:
                return qs.none()
            return qs.filter(fk_version__fk_proposal__fk_team__fk_supervisor_employee_id=emp.id)

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed_sections = GPMSAccessControl.get_chair_section_ids(user)
            if not headed_sections:
                return qs.none()
            return qs.filter(fk_version__fk_proposal__fk_team__fk_section_id__in=headed_sections)

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            return qs

        return qs.none()
