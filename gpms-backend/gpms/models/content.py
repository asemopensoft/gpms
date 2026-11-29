"""
gpms/models/content.py
المحتوى والإعدادات والتدقيق
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.db.models import Q, UniqueConstraint
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel


class FAQCategory(SoftDeleteModel, ExIdModel):
    """تصنيف الأسئلة الشائعة"""
    name_ar = models.CharField(max_length=150, verbose_name=_("اسم التصنيف بالعربية"))
    name_en = models.CharField(max_length=150, blank=True, default='', verbose_name=_("اسم التصنيف بالإنجليزية"))
    order = models.PositiveSmallIntegerField(default=0, verbose_name=_("الترتيب"))

    def __str__(self):
        return self.name_ar

    class Meta:
        verbose_name = _("تصنيف الأسئلة الشائعة")
        verbose_name_plural = _("تصنيفات الأسئلة الشائعة")
        ordering = ['order']


class FAQ(SoftDeleteModel, ExIdModel):
    """سؤال وجواب شائع"""
    fk_category = models.ForeignKey(
        FAQCategory, on_delete=models.CASCADE,
        related_name='faqs', verbose_name=_("التصنيف")
    )
    question_ar = models.TextField(verbose_name=_("السؤال بالعربية"))
    question_en = models.TextField(blank=True, default='', verbose_name=_("السؤال بالإنجليزية"))
    answer_ar = models.TextField(verbose_name=_("الإجابة بالعربية"))
    answer_en = models.TextField(blank=True, default='', verbose_name=_("الإجابة بالإنجليزية"))
    is_published = models.BooleanField(default=True, verbose_name=_("منشور"))
    order = models.PositiveSmallIntegerField(default=0, verbose_name=_("الترتيب"))

    def __str__(self):
        return self.question_ar[:80]

    class Meta:
        verbose_name = _("سؤال شائع")
        verbose_name_plural = _("الأسئلة الشائعة")
        ordering = ['fk_category', 'order']


class ContentPage(SoftDeleteModel, ExIdModel):
    """صفحة محتوى (عن النظام، شروط، سياسات...)"""
    slug = models.SlugField(max_length=100, verbose_name=_("المعرف"))
    title_ar = models.CharField(max_length=255, verbose_name=_("العنوان بالعربية"))
    title_en = models.CharField(max_length=255, blank=True, default='', verbose_name=_("العنوان بالإنجليزية"))
    content_ar = models.TextField(verbose_name=_("المحتوى بالعربية"))
    content_en = models.TextField(blank=True, default='', verbose_name=_("المحتوى بالإنجليزية"))
    is_published = models.BooleanField(default=False, verbose_name=_("منشورة"))
    published_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت النشر"))

    @property
    def body_ar(self):
        return self.content_ar

    @body_ar.setter
    def body_ar(self, val):
        self.content_ar = val

    @property
    def body_en(self):
        return self.content_en

    @body_en.setter
    def body_en(self, val):
        self.content_en = val

    def __str__(self):
        return self.title_ar

    class Meta:
        verbose_name = _("صفحة محتوى")
        verbose_name_plural = _("صفحات المحتوى")
        constraints = [
            UniqueConstraint(
                fields=['slug'],
                condition=Q(is_deleted=False),
                name='unique_content_page_slug_not_deleted',
            ),
        ]


class Announcement(SoftDeleteModel, ExIdModel):
    """إعلان/تنبيه للمستخدمين"""
    title_ar = models.CharField(max_length=255, verbose_name=_("العنوان بالعربية"))
    title_en = models.CharField(max_length=255, blank=True, default='', verbose_name=_("العنوان بالإنجليزية"))
    body_ar = models.TextField(verbose_name=_("نص الإعلان بالعربية"))
    body_en = models.TextField(blank=True, default='', verbose_name=_("نص الإعلان بالإنجليزية"))
    is_published = models.BooleanField(default=False, verbose_name=_("منشور"))
    published_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت النشر"))
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت انتهاء الصلاحية"))
    target_branch_id = models.IntegerField(null=True, blank=True, verbose_name=_("معرف الجامعة المستهدفة"))

    def __str__(self):
        return self.title_ar

    class Meta:
        verbose_name = _("إعلان")
        verbose_name_plural = _("الإعلانات")
        ordering = ['-published_at']


class EcosystemNode(SoftDeleteModel, ExIdModel):
    """عنصر في خريطة النظام البيئي"""
    name = models.CharField(max_length=200, verbose_name=_("اسم العنصر"))
    node_type = models.CharField(max_length=50, verbose_name=_("نوع العنصر"))
    description = models.TextField(blank=True, default='', verbose_name=_("الوصف"))
    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE,
        null=True, blank=True,
        related_name='children', verbose_name=_("العنصر الأب")
    )
    icon = models.CharField(max_length=100, blank=True, default='', verbose_name=_("الأيقونة"))
    color = models.CharField(max_length=30, blank=True, default='', verbose_name=_("اللون"))
    order = models.PositiveSmallIntegerField(default=0, verbose_name=_("الترتيب"))

    @property
    def label_ar(self):
        return self.name

    @label_ar.setter
    def label_ar(self, val):
        self.name = val

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _("عنصر النظام البيئي")
        verbose_name_plural = _("عناصر النظام البيئي")
        ordering = ['order']


class SystemSetting(SoftDeleteModel, ExIdModel):
    """إعدادات النظام - key/value store"""
    key = models.CharField(max_length=100, verbose_name=_("مفتاح الإعداد"))
    value = models.JSONField(verbose_name=_("قيمة الإعداد"))
    description = models.TextField(blank=True, default='', verbose_name=_("وصف الإعداد"))
    # P2: إعداد خاص بكلية — None = إعداد عام (Global fallback) ───────────────
    fk_branch = models.ForeignKey(
        'common.Organization', on_delete=models.CASCADE,
        null=True, blank=True,
        related_name='branch_settings',
        verbose_name=_("الكلية / الفرع (None = إعداد عام)")
    )
    # ─────────────────────────────────────────────────────────────────────────
    updated_by_user_id = models.IntegerField(null=True, blank=True, verbose_name=_("معرف آخر مستخدم عدّل الإعداد"))
    fk_updated_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='updated_gpms_settings',
        verbose_name=_("آخر مستخدم عدّل الإعداد")
    )

    def __str__(self):
        branch = f" [{self.fk_branch}]" if self.fk_branch_id else " [عام]"
        return f"{self.key}{branch}"

    class Meta:
        verbose_name = _("إعداد النظام")
        verbose_name_plural = _("إعدادات النظام")
        constraints = [
            UniqueConstraint(
                fields=['key', 'fk_branch'],
                condition=Q(is_deleted=False),
                name='unique_system_setting_key_branch_not_deleted',
            ),
        ]


class ContactInquiry(SoftDeleteModel, ExIdModel):
    """استفسار/تواصل من مستخدم أو زائر"""
    fk_student = models.ForeignKey(
        'student_affairs.Student',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='gpms_inquiries',
        verbose_name=_("الطالب")
    )
    name = models.CharField(max_length=150, verbose_name=_("اسم صاحب الاستفسار"))
    email = models.EmailField(verbose_name=_("البريد الإلكتروني"))
    university = models.CharField(max_length=200, blank=True, default='', verbose_name=_("اسم الجامعة"))
    track = models.CharField(max_length=100, blank=True, default='', verbose_name=_("المسار"))
    inquiry_type = models.CharField(max_length=50, verbose_name=_("نوع الاستفسار"))
    message = models.TextField(verbose_name=_("نص الاستفسار"))
    status = models.CharField(max_length=20, default='pending', verbose_name=_("حالة الاستفسار"))
    reply = models.TextField(blank=True, default='', verbose_name=_("الرد"))
    replied_by_user_id = models.IntegerField(null=True, blank=True, verbose_name=_("معرف المستخدم الذي رد"))
    fk_replied_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='replied_gpms_inquiries',
        verbose_name=_("المستخدم الذي رد")
    )
    replied_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت الرد"))

    def __str__(self):
        return f"{self.name} - {self.inquiry_type}"

    class Meta:
        verbose_name = _("استفسار تواصل")
        verbose_name_plural = _("استفسارات التواصل")
        ordering = ['-created_at']


class AuditLog(SoftDeleteModel, ExIdModel):
    """سجل تدقيق العمليات (BR35)"""
    fk_actor_user_id = models.IntegerField(verbose_name=_("معرف المستخدم المنفذ"))
    fk_actor = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='gpms_audit_logs',
        verbose_name=_("المستخدم المنفذ")
    )
    fk_branch_id = models.IntegerField(null=True, blank=True, verbose_name=_("معرف الجامعة/الفرع"))
    action = models.CharField(max_length=50, verbose_name=_("نوع الإجراء"))
    entity_type = models.CharField(max_length=100, verbose_name=_("نوع الكيان"))
    entity_id = models.CharField(max_length=50, verbose_name=_("معرف الكيان"))
    old_values = models.JSONField(default=dict, blank=True, verbose_name=_("القيم السابقة"))
    new_values = models.JSONField(default=dict, blank=True, verbose_name=_("القيم الجديدة"))
    reason = models.TextField(blank=True, default='', verbose_name=_("سبب الإجراء"))
    request_id = models.CharField(max_length=100, blank=True, default='', verbose_name=_("معرف الطلب"))
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name=_("عنوان IP"))

    class Meta:
        verbose_name = _("سجل تدقيق")
        verbose_name_plural = _("سجلات التدقيق")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['entity_type', 'entity_id']),
            models.Index(fields=['action', '-created_at']),
            models.Index(fields=['fk_actor_user_id']),
        ]
