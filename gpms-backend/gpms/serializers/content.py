"""gpms/serializers/content.py"""
from rest_framework import serializers
from .base import GPMSBaseSerializer
from gpms.models import (
    FAQCategory,
    FAQ,
    ContentPage,
    Announcement,
    SystemSetting,
    ContactInquiry,
    AuditLog,
    EcosystemNode,
)
from gpms.services import SettingsService


class FAQCategorySerializer(GPMSBaseSerializer):
    class Meta:
        model = FAQCategory
        fields = '__all__'


class FAQSerializer(GPMSBaseSerializer):
    category_name = serializers.CharField(source='fk_category.name_ar', read_only=True, default='')

    class Meta:
        model = FAQ
        fields = '__all__'


class ContentPageSerializer(GPMSBaseSerializer):
    body_ar = serializers.CharField(required=False, allow_blank=True)
    body_en = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = ContentPage
        fields = '__all__'
        extra_kwargs = {
            'content_ar': {'required': False},
        }

    def validate(self, data):
        if 'body_ar' in data and not data.get('content_ar'):
            data['content_ar'] = data.pop('body_ar')
        if 'body_en' in data and not data.get('content_en'):
            data['content_en'] = data.pop('body_en')
        if not data.get('content_ar') and not getattr(self.instance, 'content_ar', None):
            raise serializers.ValidationError({'content_ar': 'محتوى الصفحة باللغة العربية مطلوب.'})
        return data


class AnnouncementSerializer(GPMSBaseSerializer):
    class Meta:
        model = Announcement
        fields = '__all__'


class SystemSettingSerializer(GPMSBaseSerializer):
    updated_by_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = SystemSetting
        fields = '__all__'
        read_only_fields = ['updated_by_user_id', 'fk_updated_by']

    def get_updated_by_name(self, obj):
        if obj.fk_updated_by:
            from gpms.services import UMSIntegrationBridge
            return UMSIntegrationBridge.format_user_name(obj.fk_updated_by)
        return ''

    def validate(self, data):
        key = data.get('key', getattr(self.instance, 'key', ''))
        val = data.get('value', getattr(self.instance, 'value', None))
        SettingsService.validate_setting_value(key, val)
        return data


class ContactInquirySerializer(GPMSBaseSerializer):
    replied_by_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ContactInquiry
        fields = '__all__'
        read_only_fields = ['status', 'reply', 'replied_by_user_id', 'fk_replied_by', 'replied_at']
        extra_kwargs = {
            'name': {'required': False},
            'email': {'required': False},
        }

    def validate(self, data):
        request = self.context.get('request')
        user = getattr(request, 'user', None) if request else None
        is_auth = bool(user and getattr(user, 'is_authenticated', False))
        if not is_auth:
            if not (data.get('name') or '').strip():
                raise serializers.ValidationError({'name': 'الاسم مطلوب لإرسال الاستفسار.'})
            if not (data.get('email') or '').strip():
                raise serializers.ValidationError({'email': 'البريد الإلكتروني مطلوب لإرسال الاستفسار.'})
        return data

    def get_replied_by_name(self, obj):
        if obj.fk_replied_by:
            from gpms.services import UMSIntegrationBridge
            return UMSIntegrationBridge.format_user_name(obj.fk_replied_by)
        return ''


class AuditLogSerializer(GPMSBaseSerializer):
    actor_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = AuditLog
        fields = '__all__'
        read_only_fields = [
            'id', 'ex_id', 'fk_actor_user_id', 'fk_actor', 'fk_branch_id',
            'action', 'entity_type', 'entity_id', 'old_values', 'new_values',
            'reason', 'request_id', 'ip_address', 'created_at',
        ]

    def get_actor_name(self, obj):
        if obj.fk_actor:
            from gpms.services import UMSIntegrationBridge
            return UMSIntegrationBridge.format_user_name(obj.fk_actor)
        if obj.fk_actor_user_id:
            return f"مستخدم #{obj.fk_actor_user_id}"
        return "النظام"


class EcosystemNodeSerializer(GPMSBaseSerializer):
    label_ar = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = EcosystemNode
        fields = '__all__'
        extra_kwargs = {
            'name': {'required': False},
        }

    def validate(self, data):
        if 'label_ar' in data and not data.get('name'):
            data['name'] = data.pop('label_ar')
        if not data.get('name') and not getattr(self.instance, 'name', None):
            raise serializers.ValidationError({'name': 'اسم عنصر النظام البيئي مطلوب.'})
        return data
