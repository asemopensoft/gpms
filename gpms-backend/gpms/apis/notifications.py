"""
gpms/apis/notifications.py
APIs لصندوق الإشعارات الداخلية الفعلية للمستخدم المتصل فقط (P2)
"""
from rest_framework.decorators import action
from OpenSoftCoreV41.utils.helpers.exceptions import handle_exceptions
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler

from .base import GPMSScopedMVS
from gpms.choices import GPMSRoleChoices
from gpms.permissions import GPMSAccessControl
from gpms.models import GPMSNotification
from gpms.serializers import GPMSNotificationSerializer
from gpms.services import NotificationService


class GPMSNotificationMVS(GPMSScopedMVS):
    queryset = GPMSNotification.objects.filter(is_deleted=False).order_by('-created_at', '-id')
    serializer_class = GPMSNotificationSerializer

    def get_queryset(self):
        # عزل شخصي صارم: كل مستخدم يرى إشعاراته الخاصة فقط
        qs = GPMSNotification.objects.filter(is_deleted=False).order_by('-created_at', '-id')
        user = getattr(self.request, 'user', None)
        if not user or not getattr(user, 'is_authenticated', False):
            return qs.none()
        qs = qs.filter(fk_recipient=user)

        is_read_param = self.request.query_params.get('is_read')
        if is_read_param is not None and str(is_read_param).strip() != '':
            val = str(is_read_param).strip().lower()
            if val in ('true', '1', 'yes'):
                qs = qs.filter(is_read=True)
            elif val in ('false', '0', 'no'):
                qs = qs.filter(is_read=False)

        category_param = self.request.query_params.get('category')
        if category_param:
            qs = qs.filter(category=category_param)
        return qs

    @handle_exceptions
    def create(self, request, *args, **kwargs):
        GPMSAccessControl.require_roles(
            request.user,
            [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY],
            'إنشاء إشعارات يدوية محصور بالإدارة المركزية فقط.',
        )
        return super().create(request, *args, **kwargs)

    @handle_exceptions
    def update(self, request, *args, **kwargs):
        GPMSAccessControl.require_roles(
            request.user,
            [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY],
            'تعديل الإشعارات محصور باستخدام إجراءات القراءة المعتمدة.',
        )
        return super().update(request, *args, **kwargs)

    @handle_exceptions
    def partial_update(self, request, *args, **kwargs):
        GPMSAccessControl.require_roles(
            request.user,
            [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY],
            'تعديل الإشعارات محصور باستخدام إجراءات القراءة المعتمدة.',
        )
        return super().partial_update(request, *args, **kwargs)

    @action(detail=False, methods=['get'], url_path='unread-count')
    @handle_exceptions
    def unread_count(self, request):
        count = NotificationService.unread_count(request.user)
        return ResponseHandler.success(data={'unread_count': count})

    @action(detail=True, methods=['post', 'patch'], url_path='mark-read')
    @handle_exceptions
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification = NotificationService.mark_read(notification, request.user)
        return ResponseHandler.success(
            data=GPMSNotificationSerializer(notification, context={'request': request}).data,
            message='تم تحديد الإشعار كمقروء',
        )

    @action(detail=False, methods=['post', 'patch'], url_path='mark-all-read')
    @handle_exceptions
    def mark_all_read(self, request):
        updated = NotificationService.mark_all_read(request.user)
        return ResponseHandler.success(
            data={'updated_count': updated, 'unread_count': 0},
            message='تم تحديد جميع الإشعارات كمقروءة',
        )
