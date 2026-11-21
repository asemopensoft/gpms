"""
gpms/apis/roadmap.py
APIs ظ„ظ„ط®ط§ط±ط·ط© ط§ظ„ط²ظ…ظ†ظٹط© ط§ظ„ط³ظ†ظˆظٹط©طŒ طھطھط¨ط¹ طھظ‚ط¯ظ… ط§ظ„ظپط±ظ‚طŒ ظˆط§ظ„ط®ط¯ظ…ط§طھ ط§ظ„ظ…ط´طھط±ظƒط©
طھط·ط¨ظ‚ ط§ظ„ظ‚ظˆط§ط¹ط¯: BR31â€“BR32 ظˆط§ظ„ظ…ط³ط§ط±ط§طھ: WF23â€“WF25.
"""
from rest_framework.decorators import action
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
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
        """WF23 & BR32: ط§ط³طھظ†ط³ط§ط® ظ‚ط§ظ„ط¨ ط§ظ„ط®ط§ط±ط·ط© ط¥ظ„ظ‰ ط®ط·ط© ط³ظ†ظˆظٹط© ظ„ط¬ط§ظ…ط¹ط© ظˆط³ظ†ط© ط£ظƒط§ط¯ظٹظ…ظٹط©"""
        template = self.get_object()
        academic_year_id = request.data.get('fk_academic_year_id') or request.data.get('academic_year_id') or 2026
        branch_id = request.data.get('fk_branch') or request.data.get('branch_id') or getattr(request.user, 'fk_organization_id', None)

        roadmap = ExecutionService.clone_template_to_yearly_roadmap(
            template=template,
            academic_year_id=int(academic_year_id),
            branch_id=int(branch_id) if branch_id else None,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=YearlyRoadmapSerializer(roadmap).data,
            message='طھظ… ط§ط³طھظ†ط³ط§ط® ط§ظ„ط®ط§ط±ط·ط© ط§ظ„ط³ظ†ظˆظٹط© ظˆظ…ط±ط§ط­ظ„ظ‡ط§ ط¨ظ†ط¬ط§ط­'
        )

class MasterRoadmapPhaseMVS(GPMSScopedMVS):
    queryset = MasterRoadmapPhase.objects.filter(is_deleted=False).order_by('fk_template', 'order', 'id')
    serializer_class = MasterRoadmapPhaseSerializer

class YearlyRoadmapMVS(GPMSScopedMVS):
    queryset = YearlyRoadmap.objects.filter(
        is_deleted=False
    ).select_related('fk_template', 'fk_branch').prefetch_related('phases').order_by('-fk_academic_year_id', '-id')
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
    ).select_related('fk_team__fk_project', 'fk_yearly_roadmap_phase').order_by('-created_at')
    serializer_class = TeamProgressUpdateSerializer
    branch_lookup_field = 'fk_team__fk_branch_id'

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
            attachment=self.request.FILES.get('attachment') or serializer.validated_data.get('attachment'),
            request=self.request,
        )
        serializer.instance = instance
        return instance

    @action(detail=True, methods=['post', 'patch'], url_path='review')
    def review(self, request, pk=None):
        """WF25: ظ…ط±ط§ط¬ط¹ط© ط§ظ„ظ…ط´ط±ظپ ط§ظ„ط£ظƒط§ط¯ظٹظ…ظٹ ظ„طھط­ط¯ظٹط« طھظ‚ط¯ظ… ط§ظ„ظپط±ظٹظ‚"""
        progress_update = self.get_object()
        status = request.data.get('status')
        if not status:
            raise ValidationException('ظٹط¬ط¨ طھط­ط¯ظٹط¯ ظ‚ط±ط§ط± ظ…ط±ط§ط¬ط¹ط© ط§ظ„طھظ‚ط¯ظ….')

        progress_update = ExecutionService.review_progress_update(
            progress_update=progress_update,
            actor_user=request.user,
            status=int(status),
            supervisor_feedback=request.data.get('supervisor_feedback') or request.data.get('reason', ''),
            request=request,
        )
        return ResponseHandler.success(
            data=TeamProgressUpdateSerializer(progress_update).data,
            message='طھظ… طھط³ط¬ظٹظ„ ظ…ط±ط§ط¬ط¹ط© ط§ظ„ظ…ط´ط±ظپ ظ„طھظ‚ط¯ظ… ط§ظ„ظپط±ظٹظ‚ ط¨ظ†ط¬ط§ط­'
        )

class SharedServiceMVS(GPMSScopedMVS):
    queryset = SharedService.objects.filter(is_deleted=False).order_by('order', 'id')
    serializer_class = SharedServiceSerializer

