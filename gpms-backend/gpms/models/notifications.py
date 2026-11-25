"""
gpms/models/notifications.py
موديل الإشعارات الداخلية الفعلية لنظام GPMS (P2)
"""
from django.utils.translation import gettext_lazy as _
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel, models
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel
from gpms.choices.choices import NotificationCategoryChoices, NotificationSeverityChoices


class GPMSNotification(SoftDeleteModel, ExIdModel):
    """إشعار داخلي فعلي مرتبط بمستخدم محدد وأحداث سير عمل GPMS"""
    fk_recipient = models.ForeignKey(
        'usermanager.User',
        on_delete=models.CASCADE,
        related_name='gpms_notifications',
        verbose_name=_("المستلم"),
    )
    title_ar = models.CharField(max_length=255, verbose_name=_("العنوان بالعربية"))
    title_en = models.CharField(max_length=255, blank=True, default='', verbose_name=_("العنوان بالإنجليزية"))
    body_ar = models.TextField(verbose_name=_("المحتوى بالعربية"))
    body_en = models.TextField(blank=True, default='', verbose_name=_("المحتوى بالإنجليزية"))
    category = models.CharField(
        max_length=30,
        choices=NotificationCategoryChoices.choices,
        default=NotificationCategoryChoices.SYSTEM,
        verbose_name=_("التصنيف"),
    )
    severity = models.CharField(
        max_length=20,
        choices=NotificationSeverityChoices.choices,
        default=NotificationSeverityChoices.INFO,
        verbose_name=_("الأهمية"),
    )
    action_route = models.CharField(max_length=120, blank=True, default='', verbose_name=_("مسار الإجراء"))
    entity_type = models.CharField(max_length=80, blank=True, default='', verbose_name=_("نوع الكيان"))
    entity_id = models.IntegerField(null=True, blank=True, verbose_name=_("معرف الكيان"))
    is_read = models.BooleanField(default=False, verbose_name=_("مقروء"))
    read_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت القراءة"))

    def __str__(self):
        return f"[{self.category}] {self.title_ar} -> User #{self.fk_recipient_id}"

    class Meta:
        verbose_name = _("إشعار GPMS")
        verbose_name_plural = _("إشعارات GPMS")
        ordering = ['-created_at', '-id']
        indexes = [
            models.Index(fields=['fk_recipient', 'is_read', '-created_at']),
            models.Index(fields=['category', '-created_at']),
        ]
