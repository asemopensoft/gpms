"""
gpms/models/roadmap.py
الخارطة السنوية، تتبع تقدم الفرق، والخدمات المشتركة — مرتبطة مباشرة بجداول نظام الجامعات (UMS)
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Q, UniqueConstraint
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel
from .classifications import OutputType, ProjectTrack
from gpms.choices.choices import ProgressUpdateStatusChoices, DeliverableTypeChoices


class RoadmapTemplate(SoftDeleteModel, ExIdModel):
    """قالب الخارطة الزمنية"""
    title_ar = models.CharField(max_length=255, verbose_name=_("عنوان القالب بالعربية"))
    fk_output_type = models.ForeignKey(
        OutputType, on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='roadmap_templates', verbose_name=_("نوع المخرج")
    )
    fk_track = models.ForeignKey(
        ProjectTrack, on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='roadmap_templates', verbose_name=_("المسار الإرشادي")
    )
    is_default = models.BooleanField(default=False, verbose_name=_("هل القالب افتراضي؟"))

    def __str__(self):
        return self.title_ar

    class Meta:
        verbose_name = _("قالب الخارطة")
        verbose_name_plural = _("قوالب الخرائط")


class MasterRoadmapPhase(SoftDeleteModel, ExIdModel):
    """مرحلة ضمن قالب الخارطة الرئيسية"""
    fk_template = models.ForeignKey(
        RoadmapTemplate, on_delete=models.CASCADE,
        related_name='phases', verbose_name=_("القالب")
    )
    phase_label = models.CharField(max_length=50, verbose_name=_("رمز/فترة المرحلة"))
    title_ar = models.CharField(max_length=255, verbose_name=_("عنوان المرحلة بالعربية"))
    subtitle_ar = models.CharField(max_length=255, blank=True, default='', verbose_name=_("العنوان الفرعي"))
    description = models.TextField(blank=True, default='', verbose_name=_("الوصف"))
    goal = models.TextField(blank=True, default='', verbose_name=_("الهدف"))
    technologies = models.JSONField(default=list, blank=True, verbose_name=_("التقنيات"))
    deliverables = models.JSONField(default=list, blank=True, verbose_name=_("المخرجات"))
    icon = models.CharField(max_length=100, blank=True, default='', verbose_name=_("الأيقونة"))
    order = models.PositiveSmallIntegerField(default=0, verbose_name=_("الترتيب"))

    def __str__(self):
        return f"{self.fk_template.title_ar} - {self.phase_label}"

    class Meta:
        verbose_name = _("مرحلة الخارطة الرئيسية")
        verbose_name_plural = _("مراحل الخارطة الرئيسية")
        ordering = ['fk_template', 'order']


class YearlyRoadmap(SoftDeleteModel, ExIdModel):
    """الخطة السنوية المُخصصة لجامعة وسنة أكاديمية"""
    fk_template = models.ForeignKey(
        RoadmapTemplate, on_delete=models.PROTECT,
        related_name='yearly_roadmaps', verbose_name=_("القالب")
    )
    fk_academic_year = models.ForeignKey(
        'system_management.AcademicYear',
        on_delete=models.PROTECT,
        related_name='gpms_yearly_roadmaps',
        verbose_name=_("السنة الأكاديمية")
    )
    fk_branch = models.ForeignKey(
        'common.Organization',
        on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='gpms_yearly_roadmaps',
        verbose_name=_("الجامعة/الفرع")
    )

    is_customized = models.BooleanField(default=False, verbose_name=_("مخصصة"))

    def __str__(self):
        return f"YearlyRoadmap {self.fk_academic_year_id}"

    class Meta:
        verbose_name = _("الخطة السنوية")
        verbose_name_plural = _("الخطط السنوية")
        constraints = [
            UniqueConstraint(
                fields=['fk_template', 'fk_academic_year', 'fk_branch'],
                condition=Q(is_deleted=False),
                name='unique_yearly_roadmap_active'
            )
        ]


class YearlyRoadmapPhase(SoftDeleteModel, ExIdModel):
    """مرحلة ضمن الخطة السنوية"""
    fk_yearly_roadmap = models.ForeignKey(
        YearlyRoadmap, on_delete=models.CASCADE,
        related_name='phases', verbose_name=_("الخطة السنوية")
    )
    fk_master_phase = models.ForeignKey(
        MasterRoadmapPhase, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='yearly_phases', verbose_name=_("مرحلة القالب")
    )
    phase_label = models.CharField(max_length=50, verbose_name=_("رمز/فترة المرحلة"))
    title_ar = models.CharField(max_length=255, verbose_name=_("عنوان المرحلة"))
    subtitle_ar = models.CharField(max_length=255, blank=True, default='', verbose_name=_("العنوان الفرعي"))
    description = models.TextField(blank=True, default='', verbose_name=_("الوصف"))
    goal = models.TextField(blank=True, default='', verbose_name=_("الهدف"))
    technologies = models.JSONField(default=list, blank=True, verbose_name=_("التقنيات"))
    deliverables = models.JSONField(default=list, blank=True, verbose_name=_("المخرجات"))
    icon = models.CharField(max_length=100, blank=True, default='', verbose_name=_("الأيقونة"))
    order = models.PositiveSmallIntegerField(default=0, verbose_name=_("الترتيب"))
    start_date = models.DateField(null=True, blank=True, verbose_name=_("تاريخ البدء"))
    end_date = models.DateField(null=True, blank=True, verbose_name=_("تاريخ الانتهاء"))

    class Meta:
        verbose_name = _("مرحلة الخطة السنوية")
        verbose_name_plural = _("مراحل الخطة السنوية")
        ordering = ['fk_yearly_roadmap', 'order']


class TeamProgressUpdate(SoftDeleteModel, ExIdModel):
    """تحديث تقدم الفريق على مراحل الخارطة السنوية"""
    fk_team = models.ForeignKey(
        'gpms.ProjectTeam', on_delete=models.CASCADE,
        related_name='progress_updates', verbose_name=_("الفريق")
    )
    fk_yearly_roadmap_phase = models.ForeignKey(
        YearlyRoadmapPhase, on_delete=models.PROTECT,
        related_name='team_updates', verbose_name=_("مرحلة الخطة السنوية")
    )
    fk_submitted_by_student = models.ForeignKey(
        'student_affairs.Student',
        on_delete=models.PROTECT,
        related_name='gpms_progress_updates',
        verbose_name=_("الطالب المرسل")
    )
    progress_percent = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name=_("نسبة الإنجاز (%)")
    )
    description = models.TextField(verbose_name=_("وصف ما تم إنجازه"))
    deliverable_type = models.PositiveSmallIntegerField(
        choices=DeliverableTypeChoices.choices,
        default=DeliverableTypeChoices.GENERAL,
        verbose_name=_("نوع المخرج"),
    )
    repository_url = models.URLField(
        max_length=500,
        null=True, blank=True,
        verbose_name=_("رابط المستودع / الكود"),
    )
    deliverables = models.JSONField(default=list, blank=True, verbose_name=_("المخرجات المنجزة"))
    attachment = models.FileField(
        upload_to='gpms/progress_updates/',
        null=True, blank=True,
        verbose_name=_("ملف الإثبات / المرفق")
    )
    status = models.PositiveSmallIntegerField(
        choices=ProgressUpdateStatusChoices.choices,
        default=ProgressUpdateStatusChoices.PENDING_REVIEW,
        verbose_name=_("حالة مراجعة التقدم")
    )
    supervisor_feedback = models.TextField(blank=True, default='', verbose_name=_("ملاحظات المشرف"))
    fk_reviewed_by_employee = models.ForeignKey(
        'employee_affairs.Employee',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='gpms_reviewed_progress_updates',
        verbose_name=_("المشرف المراجع")
    )
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت المراجعة"))

    def __str__(self):
        return f"Team #{self.fk_team_id} - Phase #{self.fk_yearly_roadmap_phase_id} ({self.progress_percent}%)"

    class Meta:
        verbose_name = _("تحديث تقدم الفريق")
        verbose_name_plural = _("تحديثات تقدم الفرق")
        ordering = ['-created_at']


class SharedService(SoftDeleteModel, ExIdModel):
    """خدمة مشتركة (حالية أو مستقبلية)"""
    name_ar = models.CharField(max_length=200, verbose_name=_("اسم الخدمة بالعربية"))
    name_en = models.CharField(max_length=200, blank=True, default='', verbose_name=_("اسم الخدمة بالإنجليزية"))
    description = models.TextField(blank=True, default='', verbose_name=_("الوصف"))
    icon = models.CharField(max_length=100, blank=True, default='', verbose_name=_("الأيقونة"))
    is_future = models.BooleanField(default=False, verbose_name=_("هل الخدمة مستقبلية؟"))
    order = models.PositiveSmallIntegerField(default=0, verbose_name=_("الترتيب"))

    def __str__(self):
        return self.name_ar

    class Meta:
        verbose_name = _("خدمة مشتركة")
        verbose_name_plural = _("الخدمات المشتركة")
        ordering = ['order']
