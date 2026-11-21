"""
gpms/apis/base.py
الكلاس الأساسي الموحد لجميع ViewSets في نظام GPMS (GPMSScopedMVS)
يوفر:
1. التحقق من الصلاحيات عبر CorePermission (نفس آلية جميع أنظمة الشركة).
2. عزل النطاق المؤسسي والأكاديمي (University / Branch Scope Isolation - BR33, BR34).
3. التوثيق التلقائي للعمليات في AuditLog عبر AuditService (BR35).
"""
from config.imports.viewmodel_core import AllMVS
from OpenSoftCoreV41.usermanager.permissions import CorePermission
from gpms.services import AuditService


class GPMSScopedMVS(AllMVS):
    """ViewSet أساسي موحد لنظام GPMS — يستخدم CorePermission تماماً مثل بقية الأنظمة"""

    # حقل الفرع/الجامعة في الموديل لعزل البيانات تلقائياً لغير المركزيين
    branch_lookup_field = None  # مثال: 'fk_branch_id' أو 'fk_team__fk_branch_id'

    def get_permissions(self):
        """
        يستخدم CorePermission كما هو في UMS والبوابة.
        الصلاحيات تُدار بالكامل من إعدادات الشاشات والمجموعات في الكور.
        """
        base_perms = super().get_permissions()
        if not any(isinstance(p, CorePermission) for p in base_perms):
            base_perms.append(CorePermission())
        return base_perms

    def get_queryset(self):
        qs = super().get_queryset()
        request = getattr(self, 'request', None)
        user = getattr(request, 'user', None)
        if not user or not getattr(user, 'is_authenticated', False):
            return qs

        # Superuser يرى كل شيء
        if getattr(user, 'is_superuser', False):
            return qs

        # عزل البيانات حسب الفرع/الجامعة إن وُجد حقل البحث
        if self.branch_lookup_field:
            org = getattr(user, 'fk_organization', None)
            if org:
                qs = qs.filter(**{f"{self.branch_lookup_field}": org.id})
        return qs

    def perform_create(self, serializer):
        instance = serializer.save()
        AuditService.log(
            actor_user=self.request.user,
            action='CREATE',
            entity_type=instance.__class__.__name__,
            entity_id=instance.pk,
            new_values={'id': instance.pk, 'str': str(instance)[:120]},
            request=self.request,
        )
        return instance

    def perform_update(self, serializer):
        instance = serializer.save()
        AuditService.log(
            actor_user=self.request.user,
            action='UPDATE',
            entity_type=instance.__class__.__name__,
            entity_id=instance.pk,
            new_values={'id': instance.pk, 'str': str(instance)[:120]},
            request=self.request,
        )
        return instance

    def perform_destroy(self, instance):
        pk = instance.pk
        ename = instance.__class__.__name__
        super().perform_destroy(instance)
        AuditService.log(
            actor_user=self.request.user,
            action='DELETE',
            entity_type=ename,
            entity_id=pk,
            reason='حذف ناعم للسجل',
            request=self.request,
        )
