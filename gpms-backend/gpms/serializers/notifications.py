"""gpms/serializers/notifications.py"""
from rest_framework import serializers
from .base import GPMSBaseSerializer
from gpms.models import GPMSNotification


class GPMSNotificationSerializer(GPMSBaseSerializer):
    category_label = serializers.CharField(source='get_category_display', read_only=True)
    severity_label = serializers.CharField(source='get_severity_display', read_only=True)

    class Meta:
        model = GPMSNotification
        fields = '__all__'
        read_only_fields = [
            'fk_recipient', 'title_ar', 'title_en', 'body_ar', 'body_en',
            'category', 'severity', 'action_route', 'entity_type', 'entity_id',
            'is_read', 'read_at',
        ]
