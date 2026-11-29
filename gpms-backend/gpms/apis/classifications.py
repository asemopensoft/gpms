"""
gpms/apis/classifications.py
APIs للتصنيفات الديناميكية (محمية بصلاحيات الإدارة المركزية ومدخلي البيانات)
P3: إضافة ProjectTrackSpecializationMVS لربط مسارات المشاريع بتخصصات UMS
"""
from rest_framework.decorators import action
from OpenSoftCoreV41.utils.helpers.exceptions import handle_exceptions
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.choices import GPMSRoleChoices
from gpms.permissions import GPMSAccessControl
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


CLASSIFICATION_EDITOR_ROLES = [
    GPMSRoleChoices.R01_ADMIN,
    GPMSRoleChoices.R02_MINISTRY,
    GPMSRoleChoices.R03_DATA_ENTRY,
    GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
]


class _ClassificationBaseMVS(GPMSScopedMVS):
    """حماية عمليات الكتابة والحذف للتصنيفات المرجعية (BR33/BR34)."""

    def _require_classification_editor(self, request):
        GPMSAccessControl.require_roles(
            request.user,
            CLASSIFICATION_EDITOR_ROLES,
            'إدارة التصنيفات والمرجعيات محصورة بالإدارة المركزية ومدخلي البيانات وإدارة الجامعة فقط.',
        )

    @handle_exceptions
    def create(self, request, *args, **kwargs):
        self._require_classification_editor(request)
        return super().create(request, *args, **kwargs)

    @handle_exceptions
    def update(self, request, *args, **kwargs):
        self._require_classification_editor(request)
        return super().update(request, *args, **kwargs)

    @handle_exceptions
    def partial_update(self, request, *args, **kwargs):
        self._require_classification_editor(request)
        return super().partial_update(request, *args, **kwargs)

    def validate_destroy(self, instance):
        self._require_classification_editor(self.request)


class OutputTypeMVS(_ClassificationBaseMVS):
    queryset = OutputType.objects.filter(is_deleted=False).order_by('order', 'id')
    serializer_class = OutputTypeSerializer

class ProjectTrackMVS(_ClassificationBaseMVS):
    queryset = ProjectTrack.objects.filter(is_deleted=False).select_related('fk_ums_specialization').order_by('id')
    serializer_class = ProjectTrackSerializer

    @action(detail=True, methods=['get'], url_path='specializations')
    def specializations(self, request, pk=None):
        """P3: قائمة تخصصات UMS المرتبطة بمسار مشروع معين"""
        track = self.get_object()
        specs = ProjectTrackSpecialization.objects.filter(
            fk_track=track
        ).order_by('-is_primary', 'specialization_name_ar')
        return ResponseHandler.success(
            data=ProjectTrackSpecializationSerializer(specs, many=True).data
        )

    @action(detail=True, methods=['post'], url_path='specializations/add')
    @handle_exceptions
    def add_specialization(self, request, pk=None):
        """P3: ربط تخصص UMS بمسار مشروع"""
        self._require_classification_editor(request)
        track = self.get_object()
        data = request.data.copy()
        data['fk_track'] = track.id
        serializer = ProjectTrackSpecializationSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return ResponseHandler.success(
            data=serializer.data,
            message='تم ربط التخصص بالمسار بنجاح'
        )

    @action(detail=True, methods=['delete'], url_path=r'specializations/(?P<spec_id>\d+)/remove')
    @handle_exceptions
    def remove_specialization(self, request, pk=None, spec_id=None):
        """P3: إلغاء ربط تخصص UMS من مسار مشروع"""
        self._require_classification_editor(request)
        track = self.get_object()
        try:
            spec = ProjectTrackSpecialization.objects.get(
                pk=spec_id, fk_track=track
            )
        except ProjectTrackSpecialization.DoesNotExist:
            raise ValidationException('لم يُعثر على هذا الربط أو أنه غير موجود لهذا المسار.')
        spec.delete()
        return ResponseHandler.success(message='تم إزالة ربط التخصص من المسار بنجاح')

class ProjectTrackSpecializationMVS(_ClassificationBaseMVS):
    """P3: CRUD مستقل لتخصصات المسارات (بالإضافة لـ nested endpoints في ProjectTrackMVS)"""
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

class DifficultyLevelMVS(_ClassificationBaseMVS):
    queryset = DifficultyLevel.objects.filter(is_deleted=False).order_by('order', 'id')
    serializer_class = DifficultyLevelSerializer

class TargetSectorMVS(_ClassificationBaseMVS):
    queryset = TargetSector.objects.filter(is_deleted=False).order_by('id')
    serializer_class = TargetSectorSerializer

class TagMVS(_ClassificationBaseMVS):
    queryset = Tag.objects.filter(is_deleted=False).order_by('id')
    serializer_class = TagSerializer

