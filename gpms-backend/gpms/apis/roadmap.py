"""
gpms/apis/roadmap.py
APIs للخارطة الزمنية السنوية، تتبع تقدم الفرق، والخدمات المشتركة
تطبق القواعد: BR31–BR32 والمسارات: WF23–WF25.
"""
from rest_framework.decorators import action
from OpenSoftCoreV41.utils.helpers.exceptions import handle_exceptions
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.choices import GPMSRoleChoices, ProgressUpdateStatusChoices
from gpms.permissions import GPMSAccessControl
from gpms.models import (
    RoadmapTemplate,
    MasterRoadmapPhase,
    YearlyRoadmap,
    YearlyRoadmapPhase,
    TeamProgressUpdate,
    SharedService,
    ProjectTeam,
)
from gpms.serializers import (
    RoadmapTemplateSerializer,
    MasterRoadmapPhaseSerializer,
    YearlyRoadmapSerializer,
    YearlyRoadmapPhaseSerializer,
    TeamProgressUpdateSerializer,
    SharedServiceSerializer,
)
from gpms.services import ExecutionService

class RoadmapTemplateMVS(GPMSScopedMVS):
    queryset = RoadmapTemplate.objects.filter(
        is_deleted=False
    ).select_related('fk_output_type', 'fk_track').prefetch_related('phases').order_by('-is_default', 'id')
    serializer_class = RoadmapTemplateSerializer

    @action(detail=True, methods=['get'], url_path='phases')
    def phases(self, request, pk=None):
        template = self.get_object()
        phases = template.phases.filter(is_deleted=False).order_by('order', 'id')
        return ResponseHandler.success(
            data=MasterRoadmapPhaseSerializer(phases, many=True).data
        )

    @action(detail=True, methods=['post'], url_path='clone-to-yearly')
    def clone_to_yearly(self, request, pk=None):
        """WF23 & BR32: استنساخ قالب الخارطة إلى خطة سنوية لجامعة وسنة أكاديمية"""
        from gpms.services import SettingsService
        template = self.get_object()
        branch_id = request.data.get('fk_branch') or request.data.get('branch_id') or getattr(request.user, 'fk_organization_id', None)
        academic_year_id = (
            request.data.get('fk_academic_year_id')
            or request.data.get('academic_year_id')
            or SettingsService.get_current_academic_year_id(branch_id=int(branch_id) if branch_id else None)
        )

        roadmap = ExecutionService.clone_template_to_yearly_roadmap(
            template=template,
            academic_year_id=int(academic_year_id),
            branch_id=int(branch_id) if branch_id else None,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=YearlyRoadmapSerializer(roadmap).data,
            message='تم استنساخ الخارطة السنوية ومراحلها بنجاح'
        )

class MasterRoadmapPhaseMVS(GPMSScopedMVS):
    queryset = MasterRoadmapPhase.objects.filter(is_deleted=False).order_by('fk_template', 'order', 'id')
    serializer_class = MasterRoadmapPhaseSerializer

class YearlyRoadmapMVS(GPMSScopedMVS):
    queryset = YearlyRoadmap.objects.filter(
        is_deleted=False
    ).select_related('fk_template', 'fk_branch', 'fk_academic_year').prefetch_related('phases').order_by('-fk_academic_year_id', '-id')
    serializer_class = YearlyRoadmapSerializer
    branch_lookup_field = 'fk_branch_id'

    @action(detail=True, methods=['get'], url_path='phases')
    def phases(self, request, pk=None):
        roadmap = self.get_object()
        phases = roadmap.phases.filter(is_deleted=False).order_by('order', 'id')
        return ResponseHandler.success(
            data=YearlyRoadmapPhaseSerializer(phases, many=True).data
        )

class YearlyRoadmapPhaseMVS(GPMSScopedMVS):
    queryset = YearlyRoadmapPhase.objects.filter(
        is_deleted=False
    ).select_related('fk_yearly_roadmap', 'fk_master_phase').order_by('fk_yearly_roadmap', 'order', 'id')
    serializer_class = YearlyRoadmapPhaseSerializer
    branch_lookup_field = 'fk_yearly_roadmap__fk_branch_id'

class TeamProgressUpdateMVS(GPMSScopedMVS):
    queryset = TeamProgressUpdate.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_team__fk_project',
        'fk_yearly_roadmap_phase',
        'fk_submitted_by_student',
        'fk_reviewed_by_employee',
    ).order_by('-created_at')
    serializer_class = TeamProgressUpdateSerializer
    branch_lookup_field = 'fk_team__fk_branch_id'

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if GPMSAccessControl.is_privileged_user(user):
            return qs

        if GPMSAccessControl.is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            if not student:
                return qs.none()
            return qs.filter(
                fk_team__members__fk_student_id=student.id,
                fk_team__members__is_deleted=False,
            ).distinct()

        if GPMSAccessControl.is_supervisor_user(user):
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

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles or GPMSRoleChoices.R03_DATA_ENTRY in roles:
            return qs

        return qs.none()

    def _require_direct_mutation_allowed(self, request, instance=None):
        GPMSAccessControl.require_roles(
            request.user,
            [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY],
            'لا يُسمح بتعديل أو حذف تحديثات التقدم مباشرة؛ فقط تقديم تحديث جديد أو مراجعته من المشرف.',
        )
        if instance is not None and (
            instance.status in (ProgressUpdateStatusChoices.APPROVED, ProgressUpdateStatusChoices.REJECTED)
            or instance.reviewed_at is not None
        ):
            raise ValidationException('لا يمكن تعديل أو حذف تحديث تقدم تمت مراجعته مسبقاً.')

    @handle_exceptions
    def create(self, request, *args, **kwargs):
        GPMSAccessControl.require_roles(
            request.user,
            [
                GPMSRoleChoices.R01_ADMIN,
                GPMSRoleChoices.R02_MINISTRY,
                GPMSRoleChoices.R07_STUDENT,
            ],
            'رفع تحديثات التقدم محصور بممثل الفريق أو الإدارة المركزية فقط.',
        )
        return super().create(request, *args, **kwargs)

    @handle_exceptions
    def update(self, request, *args, **kwargs):
        self._require_direct_mutation_allowed(request, instance=self.get_object() if not isinstance(request.data, list) else None)
        return super().update(request, *args, **kwargs)

    @handle_exceptions
    def partial_update(self, request, *args, **kwargs):
        self._require_direct_mutation_allowed(request, instance=self.get_object() if not isinstance(request.data, list) else None)
        return super().partial_update(request, *args, **kwargs)

    def validate_destroy(self, instance):
        self._require_direct_mutation_allowed(self.request, instance=instance)

    def perform_create(self, serializer):
        team = serializer.validated_data.get('fk_team')
        phase = serializer.validated_data.get('fk_yearly_roadmap_phase')
        instance = ExecutionService.submit_progress_update(
            team=team,
            phase=phase,
            actor_user=self.request.user,
            progress_percent=serializer.validated_data.get('progress_percent', 0),
            description=serializer.validated_data.get('description', ''),
            deliverables=serializer.validated_data.get('deliverables', []),
            deliverable_type=serializer.validated_data.get('deliverable_type', 1),
            repository_url=serializer.validated_data.get('repository_url'),
            attachment=self.request.FILES.get('attachment') or serializer.validated_data.get('attachment'),
            request=self.request,
        )
        serializer.instance = instance
        return instance

    @action(detail=True, methods=['post', 'patch'], url_path='review')
    @handle_exceptions
    def review(self, request, pk=None):
        """WF25: مراجعة المشرف الأكاديمي لتحديث تقدم الفريق"""
        GPMSAccessControl.require_roles(
            request.user,
            [
                GPMSRoleChoices.R01_ADMIN,
                GPMSRoleChoices.R02_MINISTRY,
                GPMSRoleChoices.R05_DEPT_HEAD,
                GPMSRoleChoices.R06_SUPERVISOR,
            ],
            'مراجعة تحديثات تقدم الفريق محصورة بالمشرف الأكاديمي المعين أو الإدارة المركزية.',
        )
        progress_update = self.get_object()
        status = request.data.get('status')
        if not status:
            raise ValidationException('يجب تحديد قرار مراجعة التقدم.')

        progress_update = ExecutionService.review_progress_update(
            progress_update=progress_update,
            actor_user=request.user,
            status=int(status),
            supervisor_feedback=request.data.get('supervisor_feedback') or request.data.get('reason', ''),
            request=request,
        )
        return ResponseHandler.success(
            data=TeamProgressUpdateSerializer(progress_update).data,
            message='تم تسجيل مراجعة المشرف لتقدم الفريق بنجاح'
        )

class SharedServiceMVS(GPMSScopedMVS):
    queryset = SharedService.objects.filter(is_deleted=False).order_by('order', 'id')
    serializer_class = SharedServiceSerializer

