"""
gpms/apis/roles.py
P4: APIs لإدارة تعيينات أدوار GPMS للمستخدمين
"""
from django.utils import timezone
from django.db import models
from rest_framework.decorators import action
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.serializers import UserRoleAssignmentSerializer
from gpms.models import UserRoleAssignment
from gpms.services import AuditService

ROLE_ADMIN_ROLES = [
]

class UserRoleAssignmentMVS(GPMSScopedMVS):
    """
    P4: CRUD لتعيينات أدوار GPMS

    Endpoints:
      GET    /gpms/user-role/              — قائمة كل التعيينات (قابل للفلترة)
      POST   /gpms/user-role/              — إنشاء تعيين جديد
      GET    /gpms/user-role/{id}/         — تفاصيل تعيين
      PATCH  /gpms/user-role/{id}/         — تعديل تعيين
      DELETE /gpms/user-role/{id}/         — حذف (soft) تعيين
      POST   /gpms/user-role/{id}/revoke/  — إلغاء تفعيل تعيين
    """
    queryset = UserRoleAssignment.objects.filter(
        is_deleted=False
    ).select_related('fk_user', 'fk_branch').order_by('-id')
    serializer_class = UserRoleAssignmentSerializer

    def get_queryset(self):
        """فلترة قائمة التعيينات"""
        qs = super().get_queryset()
        params = self.request.query_params

        user_id = params.get('user_id') or params.get('ums_user_id')
        branch_id = params.get('branch_id') or params.get('branch')
        role = params.get('role')
        is_active = params.get('is_active')
        is_global = params.get('is_global')

        if user_id:
            qs = qs.filter(ums_user_id=user_id)
        if branch_id:
            qs = qs.filter(fk_branch_id=branch_id)
        if role:
            qs = qs.filter(role=role)
        if is_active is not None:
            qs = qs.filter(is_active=(is_active.lower() == 'true'))
        if is_global == 'true':
            qs = qs.filter(fk_branch__isnull=True)

        # فلترة الصلاحيات المنتهية
        today = timezone.now().date()
        exclude_expired = params.get('exclude_expired', 'false')
        if exclude_expired.lower() == 'true':
            from django.db.models import Q
            qs = qs.filter(
                Q(valid_until__isnull=True) | Q(valid_until__gte=today)
            ).filter(
                Q(valid_from__isnull=True) | Q(valid_from__lte=today)
            )

        return qs

    def perform_create(self, serializer):
        """تسجيل من قام بالتعيين"""
        instance = serializer.save(
            assigned_by_user_id=self.request.user.id if self.request.user.is_authenticated else None
        )
        AuditService.log(
            actor_user=self.request.user,
            action='CREATE_ROLE_ASSIGNMENT',
            entity_type='UserRoleAssignment',
            entity_id=instance.id,
            new_values={
                'ums_user_id': instance.ums_user_id,
                'role': instance.role,
                'fk_branch_id': instance.fk_branch_id,
            },
            reason=f'تعيين دور GPMS: {instance.get_role_display()}',
            request=self.request,
        )

    @action(detail=True, methods=['post', 'patch'], url_path='revoke')
    def revoke(self, request, pk=None):
        """
        إلغاء تفعيل تعيين دور (is_active=False) بدون حذف السجل
        يحافظ على السجل التاريخي
        """
        assignment = self.get_object()
        if not assignment.is_active:
            raise ValidationException('هذا التعيين غير مفعّل بالفعل.')

        assignment.is_active = False
        assignment.valid_until = timezone.now().date()
        assignment.save(update_fields=['is_active', 'valid_until'])

        AuditService.log(
            actor_user=request.user,
            action='REVOKE_ROLE_ASSIGNMENT',
            entity_type='UserRoleAssignment',
            entity_id=assignment.id,
            new_values={'is_active': False, 'revoked_at': str(timezone.now().date())},
            reason=f'إلغاء تفعيل دور GPMS: {assignment.get_role_display()}',
            request=request,
        )
        return ResponseHandler.success(
            data=UserRoleAssignmentSerializer(assignment).data,
            message='تم إلغاء تفعيل تعيين الدور بنجاح'
        )
