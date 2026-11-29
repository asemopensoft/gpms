"""
gpms/models/classifications.py
التصنيفات الديناميكية: OutputType, ProjectTrack, DifficultyLevel, TargetSector, Tag
"""
from django.db.models import Q
from django.utils.translation import gettext_lazy as _
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel, models
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel


class OutputType(SoftDeleteModel, ExIdModel):
    """نوع المخرج (تطبيق، موقع، بحث، ...)"""
    name_ar = models.CharField(max_length=150, verbose_name=_("الاسم بالعربية"))
    name_en = models.CharField(max_length=150, null=True, blank=True, verbose_name=_("الاسم بالإنجليزية"))
    code_prefix = models.CharField(max_length=10, verbose_name=_("بادئة الرقم"))
    icon = models.CharField(max_length=100, blank=True, default='', verbose_name=_("الأيقونة"))
    color = models.CharField(max_length=30, blank=True, default='', verbose_name=_("اللون"))
    description = models.TextField(blank=True, default='', verbose_name=_("الوصف"))
    order = models.PositiveSmallIntegerField(default=0, verbose_name=_("الترتيب"))

    def __str__(self):
        return self.name_ar

    class Meta:
        verbose_name = _("نوع المخرج")
        verbose_name_plural = _("أنواع المخرجات")
        ordering = ['order']
        constraints = [
            models.UniqueConstraint(
                fields=['name_ar'],
                name='unique_output_type_name_ar_not_deleted',
                condition=Q(is_deleted=False),
            ),
        ]


class ProjectTrack(SoftDeleteModel, ExIdModel):
    """المسار الإرشادي للمشروع"""
    name_ar = models.CharField(max_length=150, verbose_name=_("الاسم بالعربية"))
    name_en = models.CharField(max_length=150, null=True, blank=True, verbose_name=_("الاسم بالإنجليزية"))
    icon = models.CharField(max_length=100, blank=True, default='', verbose_name=_("الأيقونة"))
    color = models.CharField(max_length=30, blank=True, default='', verbose_name=_("اللون"))
    description = models.TextField(blank=True, default='', verbose_name=_("الوصف"))
    skills = models.JSONField(default=list, blank=True, verbose_name=_("المهارات"))
    career_paths = models.JSONField(default=list, blank=True, verbose_name=_("المسارات المهنية"))
    why_important = models.TextField(blank=True, default='', verbose_name=_("أهمية المجال"))
    fk_ums_specialization = models.ForeignKey(
        'system_management.Specialization',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='gpms_tracks',
        verbose_name=_("التخصص الأكاديمي (UMS)")
    )

    def __str__(self):
        return self.name_ar

    class Meta:
        verbose_name = _("المسار الإرشادي")
        verbose_name_plural = _("المسارات الإرشادية")
        constraints = [
            models.UniqueConstraint(
                fields=['name_ar'],
                name='unique_project_track_name_ar_not_deleted',
                condition=Q(is_deleted=False),
            ),
        ]


class DifficultyLevel(SoftDeleteModel, ExIdModel):
    """مستوى صعوبة المشروع"""
    name_ar = models.CharField(max_length=100, verbose_name=_("الاسم بالعربية"))
    name_en = models.CharField(max_length=100, null=True, blank=True, verbose_name=_("الاسم بالإنجليزية"))
    color = models.CharField(max_length=30, blank=True, default='', verbose_name=_("اللون"))
    description = models.TextField(blank=True, default='', verbose_name=_("الوصف"))
    order = models.PositiveSmallIntegerField(default=0, verbose_name=_("الترتيب"))

    def __str__(self):
        return self.name_ar

    class Meta:
        verbose_name = _("مستوى الصعوبة")
        verbose_name_plural = _("مستويات الصعوبة")
        ordering = ['order']
        constraints = [
            models.UniqueConstraint(
                fields=['name_ar'],
                name='unique_difficulty_level_name_ar_not_deleted',
                condition=Q(is_deleted=False),
            ),
        ]


class TargetSector(SoftDeleteModel, ExIdModel):
    """القطاع المستهدف"""
    name_ar = models.CharField(max_length=150, verbose_name=_("الاسم بالعربية"))
    name_en = models.CharField(max_length=150, null=True, blank=True, verbose_name=_("الاسم بالإنجليزية"))
    icon = models.CharField(max_length=100, blank=True, default='', verbose_name=_("الأيقونة"))
    color = models.CharField(max_length=30, blank=True, default='', verbose_name=_("اللون"))
    description = models.TextField(blank=True, default='', verbose_name=_("الوصف"))

    def __str__(self):
        return self.name_ar

    class Meta:
        verbose_name = _("القطاع المستهدف")
        verbose_name_plural = _("القطاعات المستهدفة")
        constraints = [
            models.UniqueConstraint(
                fields=['name_ar'],
                name='unique_target_sector_name_ar_not_deleted',
                condition=Q(is_deleted=False),
            ),
        ]


class Tag(SoftDeleteModel, ExIdModel):
    """وسم/تاغ للمشاريع"""
    name = models.CharField(max_length=100, verbose_name=_("اسم الوسم"))
    color = models.CharField(max_length=30, blank=True, default='', verbose_name=_("اللون"))
    description = models.TextField(blank=True, default='', verbose_name=_("الوصف"))
    is_active = models.BooleanField(default=True, verbose_name=_("مفعّل"))

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _("وسم")
        verbose_name_plural = _("الوسوم")
        constraints = [
            models.UniqueConstraint(
                fields=['name'],
                name='unique_tag_name_not_deleted',
                condition=Q(is_deleted=False),
            ),
        ]


class ProjectTrackSpecialization(ExIdModel):
    """
    P3: ربط M2M بين المسار والتخصصات الجامعية (system_management.Specialization)
    """
    fk_track = models.ForeignKey(
        ProjectTrack, on_delete=models.CASCADE,
        related_name='track_specializations',
        verbose_name=_("المسار")
    )
    fk_ums_specialization = models.ForeignKey(
        'system_management.Specialization',
        on_delete=models.PROTECT,
        related_name='gpms_track_links',
        verbose_name=_("التخصص الأكاديمي")
    )
    specialization_name_ar = models.CharField(
        max_length=200, blank=True, default='',
        verbose_name=_("اسم التخصص")
    )
    is_primary = models.BooleanField(
        default=False,
        verbose_name=_("هل هذا التخصص الأساسي للمسار؟")
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("ربط مسار بتخصص")
        verbose_name_plural = _("ربط المسارات بالتخصصات")
        constraints = [
            models.UniqueConstraint(
                fields=['fk_track', 'fk_ums_specialization'],
                name='unique_track_specialization',
            ),
        ]

    def __str__(self):
        name = self.specialization_name_ar or (self.fk_ums_specialization.name_ar if self.fk_ums_specialization_id else '')
        return f"{self.fk_track.name_ar} ↔ {name}"
