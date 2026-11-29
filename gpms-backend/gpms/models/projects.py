"""
gpms/models/projects.py
موديلات المشاريع المقترحة، إصدارات التعديلات، والمشاريع المنفذة
"""
from django.db.models import Q
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel, models
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel
from .classifications import OutputType, ProjectTrack, DifficultyLevel, TargetSector, Tag
from gpms.choices.choices import (
    PublicationStatusChoices,
    RevisionReviewStatusChoices,
    ExecutedProjectStatusChoices,
)


class SuggestedProject(SoftDeleteModel, ExIdModel):
    """المشروع المقترح - النواة الأساسية لبنك المشاريع"""
    number = models.CharField(max_length=20, verbose_name=_("رقم المشروع"))
    title = models.CharField(max_length=255, verbose_name=_("عنوان المشروع"))
    fk_output_type = models.ForeignKey(
        OutputType, on_delete=models.PROTECT,
        related_name='projects', verbose_name=_("نوع المخرج")
    )
    fk_track = models.ForeignKey(
        ProjectTrack, on_delete=models.PROTECT,
        related_name='projects', verbose_name=_("المسار الإرشادي")
    )
    fk_difficulty = models.ForeignKey(
        DifficultyLevel, on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='projects', verbose_name=_("مستوى الصعوبة")
    )
    fk_sector = models.ForeignKey(
        TargetSector, on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='projects', verbose_name=_("القطاع المستهدف")
    )
    tags = models.ManyToManyField(
        Tag, through='ProjectTag', blank=True,
        related_name='projects', verbose_name=_("الوسوم")
    )

    # محتوى المشروع
    description = models.TextField(verbose_name=_("وصف المشروع"))
    problem = models.TextField(verbose_name=_("المشكلة التي يعالجها"))
    example = models.TextField(blank=True, default='', verbose_name=_("مثال توضيحي"))
    student_benefits = models.JSONField(default=list, blank=True, verbose_name=_("الفوائد للطالب"))
    community_impact = models.TextField(blank=True, default='', verbose_name=_("الأثر المجتمعي"))
    suggested_tech = models.JSONField(default=list, blank=True, verbose_name=_("التقنيات المقترحة"))
    post_graduation = models.TextField(blank=True, default='', verbose_name=_("ما بعد التخرج"))
    prerequisites = models.JSONField(default=list, blank=True, verbose_name=_("المتطلبات السابقة"))

    # قيود الفريق
    min_team_size = models.PositiveSmallIntegerField(
        default=2,
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name=_("الحد الأدنى لأعضاء الفريق")
    )
    max_team_size = models.PositiveSmallIntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name=_("الحد الأقصى لأعضاء الفريق")
    )
    estimated_duration = models.CharField(
        max_length=100, blank=True, default='',
        verbose_name=_("المدة المتوقعة")
    )

    # نطاق الإتاحة
    is_all_specializations = models.BooleanField(default=True, verbose_name=_("متاح لجميع التخصصات"))
    is_all_levels = models.BooleanField(default=True, verbose_name=_("متاح لجميع المستويات"))
    is_all_universities = models.BooleanField(default=True, verbose_name=_("متاح لجميع الجامعات"))

    # حالة النشر — publication_status هي المصدر الوحيد للحقيقة، و is_published مشتقة منها دائماً
    is_published = models.BooleanField(default=False, verbose_name=_("منشور"))
    publication_status = models.PositiveSmallIntegerField(
        choices=PublicationStatusChoices.choices,
        default=PublicationStatusChoices.DRAFT,
        verbose_name=_("حالة اعتماد النشر")
    )
    current_revision = models.PositiveIntegerField(
        default=1,
        verbose_name=_("رقم الإصدار المعتمد")
    )

    # مراجع للمستخدمين والمؤسسات من OpenSoftCoreV41
    fk_created_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='created_projects',
        verbose_name=_("المنشئ")
    )
    fk_created_by_org = models.ForeignKey(
        'common.Organization',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='created_projects',
        verbose_name=_("الجامعة المنشئة")
    )
    fk_approved_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='approved_projects',
        verbose_name=_("المعتمِد")
    )
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت الاعتماد"))

    def __str__(self):
        return f"[{self.number}] {self.title}"

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.min_team_size and self.max_team_size:
            if self.min_team_size > self.max_team_size:
                raise ValidationError(_("الحد الأدنى لا يمكن أن يتجاوز الحد الأقصى للفريق"))

    def save(self, *args, **kwargs):
        # ضمان اتساق is_published مع publication_status دائماً (Single Source of Truth)
        self.is_published = (self.publication_status == PublicationStatusChoices.PUBLISHED)
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = _("مشروع مقترح")
        verbose_name_plural = _("المشاريع المقترحة")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['is_published', 'publication_status']),
            models.Index(fields=['fk_output_type']),
            models.Index(fields=['fk_track']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['number'],
                name='unique_suggested_project_number_not_deleted',
                condition=Q(is_deleted=False),
            ),
        ]


class SuggestedProjectRevision(SoftDeleteModel, ExIdModel):
    """سجل إصدارات وتعديلات المشروع المقترح (BR04 / WF04)"""
    fk_project = models.ForeignKey(
        SuggestedProject, on_delete=models.CASCADE,
        related_name='revisions', verbose_name=_("المشروع")
    )
    revision_no = models.PositiveIntegerField(verbose_name=_("رقم الإصدار"))
    snapshot_json = models.JSONField(default=dict, verbose_name=_("بيانات النسخة"))
    fk_changed_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='project_revisions_created',
        verbose_name=_("المُعدِّل")
    )
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name=_("وقت الإرسال"))
    review_status = models.PositiveSmallIntegerField(
        choices=RevisionReviewStatusChoices.choices,
        default=RevisionReviewStatusChoices.PENDING,
        verbose_name=_("حالة مراجعة التعديل")
    )
    fk_decided_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='project_revisions_decided',
        verbose_name=_("المراجع المركزي")
    )
    decided_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت القرار"))
    reason = models.TextField(blank=True, default='', verbose_name=_("سبب التعديل / القرار"))

    class Meta:
        verbose_name = _("إصدار تعديل مشروع")
        verbose_name_plural = _("إصدارات تعديلات المشاريع")
        ordering = ['fk_project', '-revision_no']
        constraints = [
            models.UniqueConstraint(
                fields=['fk_project', 'revision_no'],
                name='unique_project_revision_no_not_deleted',
                condition=Q(is_deleted=False),
            ),
        ]


class SuggestedProjectSpecialization(SoftDeleteModel, ExIdModel):
    """التخصصات المسموح بها لمشروع معين"""
    fk_project = models.ForeignKey(
        SuggestedProject, on_delete=models.CASCADE,
        related_name='specializations', verbose_name=_("المشروع")
    )
    fk_specialization = models.ForeignKey(
        'system_management.Specialization',
        on_delete=models.PROTECT,
        related_name='gpms_suggested_projects',
        verbose_name=_("التخصص")
    )

    class Meta:
        verbose_name = _("تخصص المشروع")
        verbose_name_plural = _("تخصصات المشاريع")
        constraints = [
            models.UniqueConstraint(
                fields=['fk_project', 'fk_specialization'],
                name='unique_project_specialization_not_deleted',
                condition=Q(is_deleted=False),
            ),
        ]


class SuggestedProjectLevel(SoftDeleteModel, ExIdModel):
    """المستويات الدراسية المسموح بها"""
    fk_project = models.ForeignKey(
        SuggestedProject, on_delete=models.CASCADE,
        related_name='levels', verbose_name=_("المشروع")
    )
    level_number = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        verbose_name=_("رقم المستوى الدراسي")
    )

    class Meta:
        verbose_name = _("مستوى المشروع")
        verbose_name_plural = _("مستويات المشروع")
        constraints = [
            models.UniqueConstraint(
                fields=['fk_project', 'level_number'],
                name='unique_project_level_not_deleted',
                condition=Q(is_deleted=False),
            ),
        ]


class SuggestedProjectUniversity(SoftDeleteModel, ExIdModel):
    """الجامعات المسموح لها بهذا المشروع"""
    fk_project = models.ForeignKey(
        SuggestedProject, on_delete=models.CASCADE,
        related_name='universities', verbose_name=_("المشروع")
    )
    fk_branch = models.ForeignKey(
        'common.Organization',
        on_delete=models.PROTECT,
        related_name='gpms_project_universities',
        verbose_name=_("الجامعة/الفرع")
    )

    class Meta:
        verbose_name = _("جامعة المشروع")
        verbose_name_plural = _("جامعات المشروع")
        constraints = [
            models.UniqueConstraint(
                fields=['fk_project', 'fk_branch'],
                name='unique_project_university_not_deleted',
                condition=Q(is_deleted=False),
            ),
        ]


class ProjectPublicationDecision(SoftDeleteModel, ExIdModel):
    """سجل قرارات النشر"""
    fk_project = models.ForeignKey(
        SuggestedProject, on_delete=models.CASCADE,
        related_name='publication_decisions', verbose_name=_("المشروع")
    )
    fk_actor = models.ForeignKey(
        'usermanager.User',
        on_delete=models.PROTECT,
        related_name='publication_decisions',
        verbose_name=_("المستخدم صاحب القرار")
    )
    decision = models.PositiveSmallIntegerField(
        choices=PublicationStatusChoices.choices,
        verbose_name=_("القرار")
    )
    reason = models.TextField(blank=True, default='', verbose_name=_("سبب القرار"))

    class Meta:
        verbose_name = _("قرار نشر مشروع")
        verbose_name_plural = _("قرارات نشر المشاريع")
        ordering = ['-created_at']


class ProjectTag(SoftDeleteModel, ExIdModel):
    """جدول وسيط بين المشروع والوسم"""
    fk_project = models.ForeignKey(
        SuggestedProject, on_delete=models.CASCADE, verbose_name=_("المشروع")
    )
    fk_tag = models.ForeignKey(
        Tag, on_delete=models.CASCADE, verbose_name=_("الوسم")
    )

    class Meta:
        verbose_name = _("وسم المشروع")
        verbose_name_plural = _("وسوم المشاريع")
        constraints = [
            models.UniqueConstraint(
                fields=['fk_project', 'fk_tag'],
                name='unique_project_tag_not_deleted',
                condition=Q(is_deleted=False),
            ),
        ]


class ExecutedProject(SoftDeleteModel, ExIdModel):
    """المشروع المنفذ فعلياً من قبل فريق (الأرشيف الأكاديمي)"""
    fk_team = models.OneToOneField(
        'gpms.ProjectTeam', on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='executed_project',
        verbose_name=_("الفريق المنفذ")
    )
    fk_proposal = models.ForeignKey(
        'gpms.StudentProposal', on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='executed_project',
        verbose_name=_("البروبوزل المرتبط")
    )
    fk_suggested_project = models.ForeignKey(
        SuggestedProject, on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='executed_projects',
        verbose_name=_("المشروع الأصلي")
    )

    # روابط المؤسسة والبيانات الأكاديمية المباشرة من UMS
    fk_branch = models.ForeignKey(
        'common.Organization',
        on_delete=models.PROTECT,
        related_name='gpms_executed_projects',
        verbose_name=_("الجامعة/الفرع")
    )
    fk_academic_year = models.ForeignKey(
        'system_management.AcademicYear',
        on_delete=models.PROTECT,
        related_name='gpms_executed_projects',
        verbose_name=_("السنة الأكاديمية")
    )
    fk_section = models.ForeignKey(
        'system_management.Section',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='gpms_executed_projects',
        verbose_name=_("القسم المسؤول")
    )
    fk_supervisor_employee = models.ForeignKey(
        'employee_affairs.Employee',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='gpms_supervised_executed_projects',
        verbose_name=_("المشرف الأكاديمي")
    )
    fk_thesis_id = models.IntegerField(
        null=True, blank=True,
        verbose_name=_("معرف رسالة الدراسات العليا")
    )

    # بيانات المشروع المنفذ
    title = models.CharField(max_length=255, verbose_name=_("عنوان المشروع المنفذ"))
    team_members_snapshot = models.JSONField(
        default=list, blank=True,
        verbose_name=_("نسخة محفوظة من بيانات أعضاء الفريق")
    )
    methodologies = models.JSONField(default=list, blank=True, verbose_name=_("المنهجيات المستخدمة"))
    status = models.PositiveSmallIntegerField(
        choices=ExecutedProjectStatusChoices.choices,
        default=ExecutedProjectStatusChoices.ACTIVE,
        verbose_name=_("حالة المشروع")
    )
    outcome_summary = models.TextField(blank=True, default='', verbose_name=_("ملخص النتائج"))
    recommendations = models.TextField(blank=True, default='', verbose_name=_("التوصيات"))
    final_score = models.DecimalField(
        max_digits=5, decimal_places=2,
        null=True, blank=True,
        verbose_name=_("الدرجة النهائية")
    )
    summary_file = models.FileField(
        upload_to='gpms/executed_projects/summaries/',
        null=True, blank=True,
        verbose_name=_("ملف ملخص المشروع PDF")
    )
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاريخ الاكتمال"))

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = _("مشروع منفذ")
        verbose_name_plural = _("المشاريع المنفذة")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['fk_branch', 'status']),
            models.Index(fields=['fk_academic_year']),
        ]
