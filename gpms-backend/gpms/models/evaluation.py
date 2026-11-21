"""
gpms/models/evaluation.py
موديلات الإرشاد والتقييم والمعايير
"""
from decimal import Decimal
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Q, UniqueConstraint, Sum
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel
from .classifications import OutputType


class JourneyStep(SoftDeleteModel, ExIdModel):
    """خطوة في الدليل الأكاديمي/رحلة المشروع"""
    fk_output_type = models.ForeignKey(
        OutputType, on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='journey_steps', verbose_name=_("نوع المخرج")
    )
    title_ar = models.CharField(max_length=255, verbose_name=_("العنوان بالعربية"))
    title_en = models.CharField(max_length=255, blank=True, default='', verbose_name=_("العنوان بالإنجليزية"))
    icon = models.CharField(max_length=100, blank=True, default='', verbose_name=_("الأيقونة"))
    short_description = models.TextField(blank=True, default='', verbose_name=_("الوصف المختصر"))
    detailed_explanation = models.TextField(blank=True, default='', verbose_name=_("الشرح التفصيلي"))
    tips = models.JSONField(default=list, blank=True, verbose_name=_("النصائح"))
    examples = models.JSONField(default=list, blank=True, verbose_name=_("الأمثلة"))
    resource_links = models.JSONField(default=list, blank=True, verbose_name=_("روابط المصادر"))
    duration = models.CharField(max_length=100, blank=True, default='', verbose_name=_("المدة"))
    attachment = models.FileField(
        upload_to='gpms/journey_steps/', null=True, blank=True,
        verbose_name=_("مرفق")
    )
    order = models.PositiveSmallIntegerField(default=0, verbose_name=_("الترتيب"))
    is_published = models.BooleanField(default=False, verbose_name=_("منشور"))

    def __str__(self):
        return self.title_ar

    class Meta:
        verbose_name = _("خطوة في الرحلة")
        verbose_name_plural = _("خطوات الرحلة")
        ordering = ['order']


class CriteriaSet(SoftDeleteModel, ExIdModel):
    """مجموعة معايير التقييم (BR30 / WF22)"""
    name_ar = models.CharField(max_length=200, verbose_name=_("اسم مجموعة المعايير"))
    fk_output_type = models.ForeignKey(
        OutputType, on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='criteria_sets', verbose_name=_("نوع المخرج")
    )
    # P1: دعم معايير التقييم متعددة الكليات ─────────────────────────────────
    fk_branch = models.ForeignKey(
        'common.Organization', on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='branch_criteria_sets',
        verbose_name=_("الكلية / الفرع (None = عام لجميع الكليات)")
    )
    fk_track = models.ForeignKey(
        'gpms.ProjectTrack', on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='track_criteria_sets',
        verbose_name=_("المسار التخصصي (None = عام لجميع المسارات)")
    )
    # ─────────────────────────────────────────────────────────────────────────
    version = models.PositiveIntegerField(default=1, verbose_name=_("إصدار مجموعة المعايير"))
    is_published = models.BooleanField(default=False, verbose_name=_("منشورة"))

    def __str__(self):
        return f"{self.name_ar} (v{self.version})"

    @property
    def total_weight(self) -> Decimal:
        agg = self.criteria.filter(is_deleted=False).aggregate(total=Sum('weight'))
        return Decimal(str(agg['total'] or 0)).quantize(Decimal('0.01'))

    def clean(self):
        """التحقق من أن مجموع الأوزان = 100 عند النشر"""
        from django.core.exceptions import ValidationError
        if self.is_published:
            if not self.pk:
                raise ValidationError(
                    _("لا يمكن نشر مجموعة معايير جديدة قبل إضافة معاييرها واستيفاء وزن 100%.")
                )
            total = self.total_weight
            if total != Decimal('100.00'):
                raise ValidationError(
                    _(f"مجموع أوزان المعايير يجب أن يساوي 100% قبل النشر (الحالي: {total}%)")
                )

    class Meta:
        verbose_name = _("مجموعة معايير")
        verbose_name_plural = _("مجموعات المعايير")


class SelectionCriterion(SoftDeleteModel, ExIdModel):
    """معيار تقييم ضمن مجموعة"""
    fk_set = models.ForeignKey(
        CriteriaSet, on_delete=models.CASCADE,
        related_name='criteria', verbose_name=_("مجموعة المعايير")
    )
    name_ar = models.CharField(max_length=200, verbose_name=_("اسم المعيار بالعربية"))
    name_en = models.CharField(max_length=200, blank=True, default='', verbose_name=_("اسم المعيار بالإنجليزية"))
    description = models.TextField(blank=True, default='', verbose_name=_("وصف المعيار"))
    weight = models.DecimalField(
        max_digits=5, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01')), MaxValueValidator(Decimal('100.00'))],
        verbose_name=_("الوزن (%)")
    )
    questions = models.JSONField(default=list, blank=True, verbose_name=_("أسئلة المعيار"))
    order = models.PositiveSmallIntegerField(default=0, verbose_name=_("الترتيب"))

    def __str__(self):
        return f"{self.name_ar} ({self.weight}%)"

    class Meta:
        verbose_name = _("معيار تقييم")
        verbose_name_plural = _("معايير التقييم")
        ordering = ['fk_set', 'order']
