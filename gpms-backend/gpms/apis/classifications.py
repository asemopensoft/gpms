"""
gpms/apis/classifications.py
APIs ظ„ظ„طھطµظ†ظٹظپط§طھ ط§ظ„ط¯ظٹظ†ط§ظ…ظٹظƒظٹط© (ظ…ط­ظ…ظٹط© ط¨طµظ„ط§ط­ظٹط§طھ ط§ظ„ط¥ط¯ط§ط±ط© ط§ظ„ظ…ط±ظƒط²ظٹط© ظˆظ…ط¯ط®ظ„ظٹ ط§ظ„ط¨ظٹط§ظ†ط§طھ)
P3: ط¥ط¶ط§ظپط© ProjectTrackSpecializationMVS ظ„ط±ط¨ط· ظ…ط³ط§ط±ط§طھ ط§ظ„ظ…ط´ط§ط±ظٹط¹ ط¨طھط®طµطµط§طھ UMS
"""
from rest_framework.decorators import action
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.serializers import (
    OutputTypeSerializer,
    ProjectTrackSerializer,
    DifficultyLevelSerializer,
    TargetSectorSerializer,
    TagSerializer,
    ProjectTrackSpecializationSerializer,
)
from gpms.models import (
    OutputType, ProjectTrack, DifficultyLevel, TargetSector, Tag,
    ProjectTrackSpecialization,
)

class OutputTypeMVS(GPMSScopedMVS):
    queryset = OutputType.objects.filter(is_deleted=False).order_by('order', 'id')
    serializer_class = OutputTypeSerializer

class ProjectTrackMVS(GPMSScopedMVS):
    queryset = ProjectTrack.objects.filter(is_deleted=False).order_by('id')
    serializer_class = ProjectTrackSerializer

    @action(detail=True, methods=['get'], url_path='specializations')
    def specializations(self, request, pk=None):
        """P3: ظ‚ط§ط¦ظ…ط© طھط®طµطµط§طھ UMS ط§ظ„ظ…ط±طھط¨ط·ط© ط¨ظ…ط³ط§ط± ظ…ط´ط±ظˆط¹ ظ…ط¹ظٹظ†"""
        track = self.get_object()
        specs = ProjectTrackSpecialization.objects.filter(
            fk_track=track, is_deleted=False
        ).order_by('-is_primary', 'specialization_name_ar')
        return ResponseHandler.success(
            data=ProjectTrackSpecializationSerializer(specs, many=True).data
        )

    @action(detail=True, methods=['post'], url_path='specializations/add')
    def add_specialization(self, request, pk=None):
        """P3: ط±ط¨ط· طھط®طµطµ UMS ط¨ظ…ط³ط§ط± ظ…ط´ط±ظˆط¹"""
        track = self.get_object()
        data = request.data.copy()
        data['fk_track'] = track.id
        serializer = ProjectTrackSpecializationSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return ResponseHandler.success(
            data=serializer.data,
            message='طھظ… ط±ط¨ط· ط§ظ„طھط®طµطµ ط¨ط§ظ„ظ…ط³ط§ط± ط¨ظ†ط¬ط§ط­'
        )

    @action(detail=True, methods=['delete'], url_path=r'specializations/(?P<spec_id>\d+)/remove')
    def remove_specialization(self, request, pk=None, spec_id=None):
        """P3: ط¥ظ„ط؛ط§ط، ط±ط¨ط· طھط®طµطµ UMS ظ…ظ† ظ…ط³ط§ط± ظ…ط´ط±ظˆط¹"""
        track = self.get_object()
        try:
            spec = ProjectTrackSpecialization.objects.get(
                pk=spec_id, fk_track=track
            )
        except ProjectTrackSpecialization.DoesNotExist:
            raise ValidationException('ظ„ظ… ظٹظڈط¹ط«ط± ط¹ظ„ظ‰ ظ‡ط°ط§ ط§ظ„ط±ط¨ط· ط£ظˆ ط£ظ†ظ‡ ط؛ظٹط± ظ…ظˆط¬ظˆط¯ ظ„ظ‡ط°ط§ ط§ظ„ظ…ط³ط§ط±.')
        spec.delete()
        return ResponseHandler.success(message='طھظ… ط¥ط²ط§ظ„ط© ط±ط¨ط· ط§ظ„طھط®طµطµ ظ…ظ† ط§ظ„ظ…ط³ط§ط± ط¨ظ†ط¬ط§ط­')

class ProjectTrackSpecializationMVS(GPMSScopedMVS):
    """P3: CRUD ظ…ط³طھظ‚ظ„ ظ„طھط®طµطµط§طھ ط§ظ„ظ…ط³ط§ط±ط§طھ (ط¨ط§ظ„ط¥ط¶ط§ظپط© ظ„ظ€ nested endpoints ظپظٹ ProjectTrackMVS)"""
    queryset = ProjectTrackSpecialization.objects.all(
    ).select_related('fk_track').order_by('fk_track', '-is_primary', 'id')
    serializer_class = ProjectTrackSpecializationSerializer

    def get_queryset(self):
        qs = ProjectTrackSpecialization.objects.all().select_related('fk_track')
        track_id = self.request.query_params.get('track_id') or self.request.query_params.get('track')
        spec_id = self.request.query_params.get('specialization_id')
        is_primary = self.request.query_params.get('is_primary')
        if track_id:
            qs = qs.filter(fk_track_id=track_id)
        if spec_id:
            qs = qs.filter(fk_ums_specialization_id=spec_id)
        if is_primary is not None:
            qs = qs.filter(is_primary=(is_primary.lower() == 'true'))
        return qs.order_by('fk_track', '-is_primary', 'id')
        return qs

class DifficultyLevelMVS(GPMSScopedMVS):
    queryset = DifficultyLevel.objects.filter(is_deleted=False).order_by('order', 'id')
    serializer_class = DifficultyLevelSerializer

class TargetSectorMVS(GPMSScopedMVS):
    queryset = TargetSector.objects.filter(is_deleted=False).order_by('id')
    serializer_class = TargetSectorSerializer

class TagMVS(GPMSScopedMVS):
    queryset = Tag.objects.filter(is_deleted=False).order_by('id')
    serializer_class = TagSerializer

