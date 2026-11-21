"""gpms/serializers/roles.py — P4: Serializers لتعيينات الأدوار"""
from rest_framework import serializers
from .base import GPMSBaseSerializer
from gpms.models import UserRoleAssignment
from gpms.choices import GPMSRoleChoices


class UserRoleAssignmentSerializer(GPMSBaseSerializer):
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    branch_name = serializers.SerializerMethodField(read_only=True)
    user_username = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = UserRoleAssignment
        fields = '__all__'

    def get_branch_name(self, obj):
        if obj.fk_branch_id:
            return str(obj.fk_branch) if obj.fk_branch else f'Branch #{obj.fk_branch_id}'
        return 'عام (جميع الكليات)'

    def get_user_username(self, obj):
        if obj.fk_user_id:
            return getattr(obj.fk_user, 'username', '') if obj.fk_user else ''
        return ''

    def validate(self, data):
        role = data.get('role', getattr(self.instance, 'role', None))
        valid_roles = [r.value for r in GPMSRoleChoices]
        if role and role not in valid_roles:
            raise serializers.ValidationError(
                {'role': f'الدور غير صالح. الأدوار المسموح بها: {", ".join(valid_roles)}'}
            )
        return data

