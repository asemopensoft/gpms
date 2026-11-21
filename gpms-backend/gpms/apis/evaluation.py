"""
gpms/apis/evaluation.py
APIs ظ„ظ„ط¥ط±ط´ط§ط¯ ط§ظ„ط£ظƒط§ط¯ظٹظ…ظٹ ظˆظ…ط¹ط§ظٹظٹط± ط§ظ„طھظ‚ظٹظٹظ…
طھط·ط¨ظ‚ ط§ظ„ظ‚ط§ط¹ط¯ط©: BR30 ظˆط§ظ„ظ…ط³ط§ط±: WF22.
P1: ط¯ط¹ظ… ظپظ„طھط±ط© CriteriaSet ط¨ط§ظ„ظƒظ„ظٹط© ظˆط§ظ„ظ…ط³ط§ط± + endpoint ظ„ظ„ط­ظ„ ط§ظ„طھظ„ظ‚ط§ط¦ظٹ
"""
from decimal import Decimal
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.models import JourneyStep, CriteriaSet, SelectionCriterion
from gpms.serializers import (
    JourneyStepSerializer,
    CriteriaSetSerializer,
    SelectionCriterionSerializer,
)
from gpms.services import AuditService, EvaluationService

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

    def get_queryset(self):
        """P1: ظپظ„طھط±ط© ظ‚ط§ط¦ظ…ط© CriteriaSet ط¨ظ€ branch_id ظˆ track_id ظˆ output_type_id"""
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
        P1: ط­ظ„ ط£ظپط¶ظ„ CriteriaSet ظ…ظ†ط´ظˆط± طھظ„ظ‚ط§ط¦ظٹط§ظ‹ ط­ط³ط¨ ط§ظ„ط£ظˆظ„ظˆظٹط©.

        Query params:
          ?output_type_id=X   (ط§ط®طھظٹط§ط±ظٹ)
          ?branch_id=Y        (ط§ط®طھظٹط§ط±ظٹ)
          ?track_id=Z         (ط§ط®طھظٹط§ط±ظٹ)

        ط§ظ„ط£ظˆظ„ظˆظٹط©:
          Branch+OutputType+Track â†’ Branch+OutputType â†’ OutputType+Track
          â†’ OutputType â†’ Branch â†’ Global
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
        ظ†ط´ط± ظ…ط¬ظ…ظˆط¹ط© ط§ظ„ظ…ط¹ط§ظٹظٹط± ط¨ط¹ط¯ ط§ظ„طھط­ظ‚ظ‚ ط§ظ„طµط§ط±ظ… ظ…ظ† ط£ظ† ظ…ط¬ظ…ظˆط¹ ط£ظˆط²ط§ظ† ظ…ط¹ط§ظٹظٹط±ظ‡ط§ = 100.00% طھظ…ط§ظ…ط§ظ‹.
        """
        criteria_set = self.get_object()
        total = criteria_set.total_weight
        if total != Decimal('100.00'):
            raise ValidationException(
                f'ظ„ط§ ظٹظ…ظƒظ† ظ†ط´ط± ظ…ط¬ظ…ظˆط¹ط© ط§ظ„ظ…ط¹ط§ظٹظٹط± ظ„ط£ظ† ظ…ط¬ظ…ظˆط¹ ط§ظ„ط£ظˆط²ط§ظ† ط§ظ„ط­ط§ظ„ظٹ ({total}%) ظ„ط§ ظٹط³ط§ظˆظٹ 100% (BR30).'
            )

        criteria_set.is_published = True
        criteria_set.save(update_fields=['is_published'])

        AuditService.log(
            actor_user=request.user,
            action='PUBLISH_CRITERIA_SET',
            entity_type='CriteriaSet',
            entity_id=criteria_set.id,
            new_values={'is_published': True, 'total_weight': str(total)},
            reason='ظ†ط´ط± ظ…ط¬ظ…ظˆط¹ط© ظ…ط¹ط§ظٹظٹط± ط§ظ„طھظ‚ظٹظٹظ… ط¨ط¹ط¯ ط§ظ„طھط­ظ‚ظ‚ ظ…ظ† طھظˆط§ط²ظ† ط§ظ„ط£ظˆط²ط§ظ† 100%',
            request=request,
        )
        return ResponseHandler.success(
            data=CriteriaSetSerializer(criteria_set).data,
            message='طھظ… ظ†ط´ط± ظ…ط¬ظ…ظˆط¹ط© ط§ظ„ظ…ط¹ط§ظٹظٹط± ط¨ظ†ط¬ط§ط­ (ظ…ط¬ظ…ظˆط¹ ط§ظ„ط£ظˆط²ط§ظ† 100%)'
        )

    @action(detail=True, methods=['get'], url_path='criteria')
    def criteria(self, request, pk=None):
        """ظ‚ط§ط¦ظ…ط© ظ…ط¹ط§ظٹظٹط± ظ…ط¬ظ…ظˆط¹ط© ظ…ط¹ظٹظ†ط©"""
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

    def perform_destroy(self, instance):
        cset = instance.fk_set
        if cset and cset.is_published:
            raise ValidationException(
                'ظ„ط§ ظٹظ…ظƒظ† ط­ط°ظپ ظ…ط¹ظٹط§ط± ظ…ظ† ظ…ط¬ظ…ظˆط¹ط© ظ…ط¹ط§ظٹظٹط± ظ…ظ†ط´ظˆط±ط© ظ„ط£ظ† ط°ظ„ظƒ ظٹط®ظ„ ط¨ط´ط±ط· ط§ظƒطھظ…ط§ظ„ ط§ظ„ط£ظˆط²ط§ظ† 100% (BR30).'
            )
        return super().perform_destroy(instance)

