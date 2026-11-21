"""
gpms/apis/content.py
APIs ظ„ظ„ظ…ط­طھظˆظ‰طŒ ط§ظ„ط¥ط¹ط¯ط§ط¯ط§طھطŒ ط§ط³طھظپط³ط§ط±ط§طھ ط§ظ„طھظˆط§طµظ„طŒ ظˆط³ط¬ظ„ ط§ظ„طھط¯ظ‚ظٹظ‚
طھط·ط¨ظ‚ ط§ظ„ظ‚ظˆط§ط¹ط¯: BR35â€“BR37 ظˆط§ظ„ظ…ط³ط§ط±: WF27.
"""
from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.exceptions import NotFound
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.models import (
    FAQCategory,
    FAQ,
    ContentPage,
    Announcement,
    EcosystemNode,
    SystemSetting,
    ContactInquiry,
    AuditLog,
)
from gpms.serializers import (
    FAQCategorySerializer,
    FAQSerializer,
    ContentPageSerializer,
    AnnouncementSerializer,
    SystemSettingSerializer,
    ContactInquirySerializer,
    AuditLogSerializer,
    EcosystemNodeSerializer,
)
from gpms.services import SettingsService, AuditService

class FAQCategoryMVS(GPMSScopedMVS):
    queryset = FAQCategory.objects.filter(is_deleted=False).order_by('order', 'id')
    serializer_class = FAQCategorySerializer

class FAQMVS(GPMSScopedMVS):
    queryset = FAQ.objects.filter(is_deleted=False).select_related('fk_category').order_by('order', 'id')
    serializer_class = FAQSerializer

    @action(detail=False, methods=['get'], url_path='public', permission_classes=[AllowAny])
    def public(self, request):
        """ط§ظ„ط£ط³ط¦ظ„ط© ط§ظ„ط´ط§ط¦ط¹ط© ط§ظ„ظ…ظ†ط´ظˆط±ط© - ظ…طھط§ط­ط© ظ„ظ„ط²ظˆط§ط± ظˆط§ظ„ط·ظ„ط§ط¨ ط¨ط¯ظˆظ† ظ…طµط§ط¯ظ‚ط© (P07)"""
        faqs = FAQ.objects.filter(
            is_deleted=False, is_published=True
        ).select_related('fk_category').order_by('fk_category__order', 'order')
        return ResponseHandler.success(
            data=FAQSerializer(faqs, many=True).data
        )

class ContentPageMVS(GPMSScopedMVS):
    queryset = ContentPage.objects.filter(is_deleted=False).order_by('id')
    serializer_class = ContentPageSerializer

    @action(detail=False, methods=['get'], url_path='by-slug/(?P<slug>[^/.]+)', permission_classes=[AllowAny])
    def by_slug(self, request, slug=None):
        """ط¬ظ„ط¨ طµظپط­ط© ظ…ط­طھظˆظ‰ ظ…ظ†ط´ظˆط±ط© ط¨ط§ظ„ظ€ slug ظ…ط¹ ط¥ط±ط¬ط§ط¹ 404 ظ…ظ†ط¸ظ… ط¨ط¯ظ„ط§ظ‹ ظ…ظ† 500"""
        page = ContentPage.objects.filter(slug=slug, is_deleted=False, is_published=True).first()
        if not page:
            raise NotFound(detail=f'طµظپط­ط© ط§ظ„ظ…ط­طھظˆظ‰ ط§ظ„ظ…ط·ظ„ظˆط¨ط© ({slug}) ط؛ظٹط± ظ…ظˆط¬ظˆط¯ط© ط£ظˆ ط؛ظٹط± ظ…ظ†ط´ظˆط±ط©.')
        return ResponseHandler.success(data=ContentPageSerializer(page).data)

class AnnouncementMVS(GPMSScopedMVS):
    queryset = Announcement.objects.filter(is_deleted=False).order_by('-published_at', '-id')
    serializer_class = AnnouncementSerializer

class SystemSettingMVS(GPMSScopedMVS):
    queryset = SystemSetting.objects.filter(is_deleted=False).select_related('fk_updated_by', 'fk_branch').order_by('key')
    serializer_class = SystemSettingSerializer
    enable_actions = ['list', 'retrieve', 'update', 'partial_update', 'filter']

    def get_queryset(self):
        """P2: ظپظ„طھط±ط© ط§ظ„ط¥ط¹ط¯ط§ط¯ط§طھ ط¨ط§ظ„ظƒظ„ظٹط©/ط§ظ„ظپط±ط¹"""
        qs = super().get_queryset()
        params = self.request.query_params
        branch_id = params.get('branch_id') or params.get('branch')
        is_global = params.get('is_global')

        if branch_id:
            # ط¥ط¹ط¯ط§ط¯ط§طھ ط§ظ„ظپط±ط¹ + ط§ظ„ط¥ط¹ط¯ط§ط¯ط§طھ ط§ظ„ط¹ط§ظ…ط© (fallback)
            from django.db.models import Q
            qs = qs.filter(Q(fk_branch_id=branch_id) | Q(fk_branch__isnull=True))
        elif is_global == 'true':
            qs = qs.filter(fk_branch__isnull=True)

        return qs

    def perform_update(self, serializer):
        setting = self.get_object()
        new_value = serializer.validated_data.get('value', setting.value)
        description = serializer.validated_data.get('description', setting.description)
        updated = SettingsService.update_setting(
            setting=setting,
            new_value=new_value,
            actor_user=self.request.user,
            description=description,
            request=self.request,
        )
        serializer.instance = updated
        return updated

    @action(detail=False, methods=['post'], url_path='branch-override')
    def branch_override(self, request):
        """
        P2: إنشاء أو تحديث إعداد خاص بفرع/كلية (يتجاوز الإعداد العام لذلك الفرع فقط).
        Body: { key, value, branch_id, description }
        """
        key = request.data.get('key')
        value = request.data.get('value')
        branch_id = request.data.get('branch_id')
        description = request.data.get('description', '')

        if not key or branch_id is None:
            raise ValidationException('يجب تحديد المفتاح والفرع لإنشاء إعداد خاص بالكلية.')

        SettingsService.validate_setting_value(key, value)
        setting = SettingsService.get_or_create_branch_setting(
            key=key,
            branch_id=int(branch_id),
            initial_value=value,
            description=description,
        )
        setting = SettingsService.update_setting(
            setting=setting,
            new_value=value,
            actor_user=request.user,
            description=description or setting.description,
            request=request,
        )
        return ResponseHandler.success(
            data=SystemSettingSerializer(setting).data,
            message='تم حفظ الإعداد الخاص بالكلية بنجاح'
        )

class ContactInquiryMVS(GPMSScopedMVS):
    queryset = ContactInquiry.objects.filter(is_deleted=False).select_related('fk_replied_by').order_by('-created_at')
    serializer_class = ContactInquirySerializer

    @action(detail=True, methods=['patch', 'post'], url_path='reply')
    def reply(self, request, pk=None):
        inquiry = self.get_object()
        reply_text = request.data.get('reply', '')
        if not reply_text or not str(reply_text).strip():
            raise ValidationException('ظٹط¬ط¨ ظƒطھط§ط¨ط© ظ†طµ ط§ظ„ط±ط¯ ط¹ظ„ظ‰ ط§ظ„ط§ط³طھظپط³ط§ط±.')

        inquiry.reply = reply_text
        inquiry.replied_by_user_id = request.user.id
        inquiry.fk_replied_by = request.user
        inquiry.replied_at = timezone.now()
        inquiry.status = 'replied'
        inquiry.save()

        AuditService.log(
            actor_user=request.user,
            action='REPLY_CONTACT_INQUIRY',
            entity_type='ContactInquiry',
            entity_id=inquiry.id,
            new_values={'status': 'replied', 'reply': reply_text[:100]},
            reason='ط§ظ„ط±ط¯ ط¹ظ„ظ‰ ط§ط³طھظپط³ط§ط± طھظˆط§طµظ„',
            request=request,
        )
        return ResponseHandler.success(
            data=ContactInquirySerializer(inquiry).data,
            message='طھظ… ط¥ط±ط³ط§ظ„ ط§ظ„ط±ط¯ ط¨ظ†ط¬ط§ط­'
        )

class AuditLogMVS(GPMSScopedMVS):
    queryset = AuditLog.objects.filter(is_deleted=False).select_related('fk_actor').order_by('-created_at')
    serializer_class = AuditLogSerializer
    enable_actions = ['list', 'retrieve', 'filter', 'filter_paginate']

class EcosystemNodeMVS(GPMSScopedMVS):
    queryset = EcosystemNode.objects.filter(is_deleted=False).order_by('order', 'id')
    serializer_class = EcosystemNodeSerializer

