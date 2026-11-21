"""
gpms/models/roles.py
P4: نظام الأدوار المحسّن — جدول بديل لـ username string matching

بدلاً من: 'admin' in username → role detection
نستخدم: UserRoleAssignment(user_id, role, branch) → lookup table
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.db.models import Q, UniqueConstraint
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel
from ..choices.choices import GPMSRoleChoices


class UserRoleAssignment(SoftDeleteModel, ExIdModel):
    """
    P4: تعيين دور GPMS لمستخدم محدد في فرع/كلية محددة (أو عام).

    هذا الجدول يحل محل الكشف الهش عبر username string matching في permissions.py:
      قبل: 'admin' in username → R01
      بعد: UserRoleAssignment.objects.filter(fk_user_id=user_id, fk_branch=branch)

    إذا كان fk_branch=None → الدور ينطبق على جميع الفروع (global role)
    إذا كان fk_branch محدداً → الدور خاص بذلك الفرع فقط
    """
    # معرف المستخدم من UMS (soft ref — لا FK فعلي لـ UMS)
    ums_user_id = models.IntegerField(
        verbose_name=_("معرف المستخدم (من UMS)")
    )
    fk_user = models.ForeignKey(
        'usermanager.User',
        on_delete=models.CASCADE,
        null=True, blank=True,
        db_column='django_user_id',
        related_name='gpms_role_assignments',
        verbose_name=_("المستخدم (Django local)")
    )
    role = models.CharField(
        max_length=10,
        choices=GPMSRoleChoices.choices,
        verbose_name=_("الدور في GPMS")
    )
    fk_branch = models.ForeignKey(
        'common.Organization', on_delete=models.CASCADE,
        null=True, blank=True,
        related_name='role_assignments',
        verbose_name=_("الكلية / الفرع (None = دور عام لجميع الكليات)")
    )
    assigned_by_user_id = models.IntegerField(
        null=True, blank=True,
        verbose_name=_("معرف من قام بالتعيين")
    )
    notes = models.TextField(
        blank=True, default='',
        verbose_name=_("ملاحظات")
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_("مفعّل")
    )
    valid_from = models.DateField(
        null=True, blank=True,
        verbose_name=_("صالح من تاريخ")
    )
    valid_until = models.DateField(
        null=True, blank=True,
        verbose_name=_("صالح حتى تاريخ")
    )

    def __str__(self):
        branch_str = str(self.fk_branch) if self.fk_branch_id else "عام"
        return f"User {self.ums_user_id} → {self.get_role_display()} [{branch_str}]"

    class Meta:
        verbose_name = _("تعيين دور GPMS")
        verbose_name_plural = _("تعيينات أدوار GPMS")
        ordering = ['fk_user_id', 'role']
        constraints = [
            UniqueConstraint(
                fields=['ums_user_id', 'role', 'fk_branch'],
                condition=Q(is_deleted=False, is_active=True),
                name='unique_user_role_branch_active',
            ),
        ]
