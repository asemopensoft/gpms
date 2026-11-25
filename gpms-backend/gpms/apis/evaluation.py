"""
gpms/apis/evaluation.py
APIs للإرشاد الأكاديمي ومعايير التقييم
تطبق القاعدة: BR30 والمسار: WF22.
P1: دعم فلترة CriteriaSet بالكلية والمسار + endpoint للحل التلقائي
"""
from decimal import Decimal
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from OpenSoftCoreV41.utils.helpers.exceptions import handle_exceptions
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.choices import GPMSRoleChoices
from gpms.permissions import GPMSAccessControl
from gpms.models import JourneyStep, CriteriaSet, SelectionCriterion
from gpms.serializers import (
    JourneyStepSerializer,
    CriteriaSetSerializer,
    SelectionCriterionSerializer,
)
from gpms.services import AuditService, EvaluationService

CRITERIA_EDITOR_ROLES = [
    GPMSRoleChoices.R01_ADMIN,
    GPMSRoleChoices.R02_MINISTRY,
    GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
]

class JourneyStepMVS(GPMSScopedMVS):
    queryset = JourneyStep.objects.filter(
        is_deleted=False
    ).select_related('fk_output_type').order_by('order', 'id')
    serializer_class = JourneyStepSerializer

class CriteriaSetMVS(GPMSScopedMVS):
    queryset = CriteriaSet.objects.filter(
        is_deleted=False
    ).select_related('fk_output_type', 'fk_branch', 'fk_track').prefetch_related('criteria').order_by('-id')
    serializer_class = CriteriaSetSerializer
    branch_lookup_field = 'fk_branch_id'
    branch_allow_null = True
    restore_allowed_roles = CRITERIA_EDITOR_ROLES

    def _require_criteria_editor(self, request):
        GPMSAccessControl.require_roles(
            request.user,
            CRITERIA_EDITOR_ROLES,
            'إدارة مجموعات معايير التقييم ونشرها محصورة بالإدارة المركزية أو إدارة الجامعة.',
        )

    @handle_exceptions
    def create(self, request, *args, **kwargs):
        self._require_criteria_editor(request)
        return super().create(request, *args, **kwargs)

    @handle_exceptions
    def update(self, request, *args, **kwargs):
        self._require_criteria_editor(request)
        return super().update(request, *args, **kwargs)

    @handle_exceptions
    def partial_update(self, request, *args, **kwargs):
        self._require_criteria_editor(request)
        return super().partial_update(request, *args, **kwargs)

    def perform_update(self, serializer):
        instance = self.get_object()
        if instance.is_published:
            raise ValidationException(
                'لا يمكن تعديل مجموعة معايير منشورة ومعتمدة في التقييم (BR30).'
            )
        return super().perform_update(serializer)

    def get_queryset(self):
        """P1: فلترة قائمة CriteriaSet بـ branch_id و track_id و output_type_id"""
        qs = super().get_queryset()
        params = self.request.query_params

        branch_id = params.get('branch_id') or params.get('branch')
        track_id = params.get('track_id') or params.get('track')
        output_type_id = params.get('output_type_id') or params.get('output_type')
        is_published = params.get('is_published')
        is_global = params.get('is_global')

        if branch_id:
            qs = qs.filter(fk_branch_id=branch_id)
        if track_id:
            qs = qs.filter(fk_track_id=track_id)
        if output_type_id:
            qs = qs.filter(fk_output_type_id=output_type_id)
        if is_published is not None:
            qs = qs.filter(is_published=(is_published.lower() == 'true'))
        if is_global == 'true':
            qs = qs.filter(fk_branch__isnull=True, fk_track__isnull=True)

        return qs

    @action(
        detail=False, methods=['get'],
        url_path='resolve',
        permission_classes=[AllowAny]
    )
    def resolve(self, request):
        """
        P1: حل أفضل CriteriaSet منشور تلقائياً حسب الأولوية:
          Branch+OutputType+Track -> Branch+OutputType -> OutputType+Track -> OutputType -> Branch -> Global
        """
        params = request.query_params
        output_type_id = params.get('output_type_id') or params.get('output_type')
        branch_id = params.get('branch_id') or params.get('branch')
        track_id = params.get('track_id') or params.get('track')

        result = EvaluationService.resolve_criteria_set_dict(
            output_type_id=int(output_type_id) if output_type_id else None,
            branch_id=int(branch_id) if branch_id else None,
            track_id=int(track_id) if track_id else None,
        )
        return ResponseHandler.success(data=result)

    @action(detail=True, methods=['patch', 'post'], url_path='publish')
    def publish(self, request, pk=None):
        """
        WF22 & BR30:
        نشر مجموعة المعايير بعد التحقق الصارم من أن مجموع أوزان معاييرها = 100.00% تماماً.
        """
        self._require_criteria_editor(request)
        criteria_set = self.get_object()
        total = criteria_set.total_weight
        if total != Decimal('100.00'):
            raise ValidationException(
                f'لا يمكن نشر مجموعة المعايير لأن مجموع الأوزان الحالي ({total}%) لا يساوي 100% (BR30).'
            )

        criteria_set.is_published = True
        criteria_set.save(update_fields=['is_published'])

        AuditService.log(
            actor_user=request.user,
            action='PUBLISH_CRITERIA_SET',
            entity_type='CriteriaSet',
            entity_id=criteria_set.id,
            new_values={'is_published': True, 'total_weight': str(total)},
            reason='نشر مجموعة معايير التقييم بعد التحقق من توازن الأوزان 100%',
            request=request,
        )
        return ResponseHandler.success(
            data=CriteriaSetSerializer(criteria_set).data,
            message='تم نشر مجموعة المعايير بنجاح (مجموع الأوزان 100%)'
        )

    def validate_destroy(self, instance):
        self._require_criteria_editor(self.request)
        if instance.is_published:
            raise ValidationException(
                'لا يمكن حذف مجموعة معايير منشورة ومعتمدة في التقييم (BR30).'
            )

    @action(detail=True, methods=['get'], url_path='criteria')
    def criteria(self, request, pk=None):
        """قائمة معايير مجموعة معينة"""
        criteria_set = self.get_object()
        criteria = criteria_set.criteria.filter(is_deleted=False).order_by('order', 'id')
        return ResponseHandler.success(
            data=SelectionCriterionSerializer(criteria, many=True).data
        )

class SelectionCriterionMVS(GPMSScopedMVS):
    queryset = SelectionCriterion.objects.filter(
        is_deleted=False
    ).select_related('fk_set').order_by('fk_set', 'order', 'id')
    serializer_class = SelectionCriterionSerializer
    branch_lookup_field = 'fk_set__fk_branch_id'
    branch_allow_null = True
    restore_allowed_roles = CRITERIA_EDITOR_ROLES

    def _require_criteria_editor(self, request):
        GPMSAccessControl.require_roles(
            request.user,
            CRITERIA_EDITOR_ROLES,
            'إدارة معايير التقييم محصورة بالإدارة المركزية أو إدارة الجامعة.',
        )

    @handle_exceptions
    def create(self, request, *args, **kwargs):
        self._require_criteria_editor(request)
        return super().create(request, *args, **kwargs)

    @handle_exceptions
    def update(self, request, *args, **kwargs):
        self._require_criteria_editor(request)
        return super().update(request, *args, **kwargs)

    @handle_exceptions
    def partial_update(self, request, *args, **kwargs):
        self._require_criteria_editor(request)
        return super().partial_update(request, *args, **kwargs)

    def validate_destroy(self, instance):
        self._require_criteria_editor(self.request)
        cset = instance.fk_set
        if cset and cset.is_published:
            raise ValidationException(
                'لا يمكن حذف معيار من مجموعة معايير منشورة لأن ذلك يخل بشرط اكتمال الأوزان 100% (BR30).'
            )

    def validate_restore(self, instance):
        self._require_criteria_editor(self.request)
        cset = instance.fk_set
        if cset and cset.is_published:
            raise ValidationException(
                'لا يمكن استعادة معيار إلى مجموعة معايير منشورة لأن ذلك يخل بشرط اكتمال الأوزان 100% (BR30).'
            )

    def perform_create(self, serializer):
        self._require_criteria_editor(self.request)
        cset = serializer.validated_data.get('fk_set')
        if cset and cset.is_published:
            raise ValidationException(
                'لا يمكن إضافة معيار جديد إلى مجموعة معايير منشورة لأن ذلك يخل بشرط اكتمال الأوزان 100% (BR30).'
            )
        return super().perform_create(serializer)

    def perform_update(self, serializer):
        self._require_criteria_editor(self.request)
        instance = self.get_object()
        cset = instance.fk_set
        new_cset = serializer.validated_data.get('fk_set', cset)
        if cset and cset.is_published:
            raise ValidationException(
                'لا يمكن تعديل أي معيار داخل مجموعة معايير منشورة حفاظاً على سلامة معايير التقييم 100% (BR30).'
            )
        if new_cset and new_cset != cset and new_cset.is_published:
            raise ValidationException(
                'لا يمكن نقل معيار إلى مجموعة معايير منشورة (BR30).'
            )
        return super().perform_update(serializer)

    def perform_destroy(self, instance):
        self.validate_destroy(instance)
        return super().perform_destroy(instance)

