"""
gpms/models/proposals.py
موديلات الاقتراحات والبروبوزل — مرتبطة مباشرة بجداول نظام الجامعات (UMS)
"""
from django.db.models import Q
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel, models
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel
from .teams import ProjectTeam
from .classifications import OutputType, ProjectTrack
from .evaluation import CriteriaSet
from gpms.choices.choices import ProposalStatusChoices, DecisionChoices, SuggestionStatusChoices


class StudentSuggestion(SoftDeleteModel, ExIdModel):
    """اقتراح فكرة مشروع من طالب (WF20 / BR39)"""
    fk_student = models.ForeignKey(
        'student_affairs.Student',
        on_delete=models.PROTECT,
        related_name='gpms_suggestions',
        verbose_name=_("الطالب مقدم الفكرة")
    )
    fk_student_batch = models.ForeignKey(
        'student_affairs.StudentBatch',
        on_delete=models.PROTECT,
        related_name='gpms_suggestions',
        verbose_name=_("السجل الأكاديمي")
    )
    fk_specialization = models.ForeignKey(
        'system_management.Specialization',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='gpms_suggestions',
        verbose_name=_("التخصص")
    )

    fk_output_type = models.ForeignKey(
        OutputType, on_delete=models.PROTECT,
        related_name='student_suggestions', verbose_name=_("نوع المخرج")
    )
    fk_track = models.ForeignKey(
        ProjectTrack, on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='student_suggestions', verbose_name=_("المسار الإرشادي")
    )

    # محتوى الفكرة
    title = models.CharField(max_length=255, verbose_name=_("عنوان الفكرة"))
    description = models.TextField(verbose_name=_("وصف الفكرة"))
    objectives = models.TextField(blank=True, default='', verbose_name=_("الأهداف"))
    problem = models.TextField(verbose_name=_("المشكلة"))
    proposed_solution = models.TextField(verbose_name=_("الحل المقترح"))
    suggested_tech = models.JSONField(default=list, blank=True, verbose_name=_("التقنيات المقترحة"))

    status = models.PositiveSmallIntegerField(
        choices=SuggestionStatusChoices.choices,
        default=SuggestionStatusChoices.PENDING,
        verbose_name=_("حالة الفكرة")
    )
    fk_approved_project = models.ForeignKey(
        'gpms.SuggestedProject', on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='source_suggestions',
        verbose_name=_("المشروع الناتج من الفكرة")
    )
    fk_reviewer = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='reviewed_suggestions',
        verbose_name=_("المراجع")
    )
    admin_feedback = models.TextField(blank=True, default='', verbose_name=_("ملاحظات الإدارة"))
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاريخ المراجعة"))

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = _("اقتراح طالب")
        verbose_name_plural = _("اقتراحات الطلاب")
        ordering = ['-created_at']


class StudentProposal(SoftDeleteModel, ExIdModel):
    """البروبوزل - الوثيقة الرسمية للمشروع من الفريق"""
    fk_team = models.OneToOneField(
        ProjectTeam, on_delete=models.PROTECT,
        related_name='proposal', verbose_name=_("الفريق")
    )
    title = models.CharField(max_length=255, verbose_name=_("عنوان البروبوزل"))
    status = models.PositiveSmallIntegerField(
        choices=ProposalStatusChoices.choices,
        default=ProposalStatusChoices.NOT_SUBMITTED,
        verbose_name=_("حالة البروبوزل")
    )
    current_version = models.PositiveSmallIntegerField(
        default=0, verbose_name=_("رقم الإصدار الحالي")
    )

    def __str__(self):
        return f"Proposal: {self.title} (v{self.current_version})"

    class Meta:
        verbose_name = _("بروبوزل الطالب")
        verbose_name_plural = _("بروبوزلات الطلاب")
        ordering = ['-created_at']


class ProposalVersion(SoftDeleteModel, ExIdModel):
    """نسخة من البروبوزل - كل تقديم ينشئ سجلاً جديداً (BR28 / BR29)"""
    fk_proposal = models.ForeignKey(
        StudentProposal, on_delete=models.CASCADE,
        related_name='versions', verbose_name=_("البروبوزل")
    )
    version_number = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name=_("رقم النسخة")
    )
    fk_submitted_by = models.ForeignKey(
        'student_affairs.Student',
        on_delete=models.PROTECT,
        related_name='gpms_proposal_versions',
        verbose_name=_("الطالب مقدم النسخة")
    )

    # محتوى النسخة
    file = models.FileField(
        upload_to='gpms/proposals/versions/',
        null=True, blank=True,
        verbose_name=_("ملف البروبوزل")
    )
    problem_statement = models.TextField(verbose_name=_("بيان المشكلة"))
    proposed_solution = models.TextField(verbose_name=_("الحل المقترح"))
    methodology = models.TextField(verbose_name=_("المنهجية"))
    technologies = models.JSONField(default=list, blank=True, verbose_name=_("التقنيات"))
    work_plan = models.TextField(blank=True, default='', verbose_name=_("خطة العمل"))
    team_snapshot = models.JSONField(default=dict, blank=True, verbose_name=_("نسخة بيانات الفريق وقت التقديم"))
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name=_("وقت الإرسال"))

    def __str__(self):
        return f"ProposalVersion v{self.version_number} of {self.fk_proposal_id}"

    class Meta:
        verbose_name = _("نسخة البروبوزل")
        verbose_name_plural = _("نسخ البروبوزل")
        ordering = ['fk_proposal', 'version_number']
        constraints = [
            models.UniqueConstraint(
                fields=['fk_proposal', 'version_number'],
                name='unique_proposal_version_not_deleted',
                condition=Q(is_deleted=False),
            ),
        ]


class ProposalReview(SoftDeleteModel, ExIdModel):
    """مراجعة المشرف للبروبوزل"""
    fk_version = models.ForeignKey(
        ProposalVersion, on_delete=models.CASCADE,
        related_name='reviews', verbose_name=_("نسخة البروبوزل")
    )
    fk_criteria_set = models.ForeignKey(
        CriteriaSet, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='reviews', verbose_name=_("مجموعة المعايير")
    )
    fk_reviewer_employee = models.ForeignKey(
        'employee_affairs.Employee',
        on_delete=models.PROTECT,
        related_name='gpms_proposal_reviews',
        verbose_name=_("المشرف المراجع")
    )

    decision = models.PositiveSmallIntegerField(
        choices=DecisionChoices.choices,
        verbose_name=_("قرار المشرف")
    )
    score = models.DecimalField(
        max_digits=5, decimal_places=2,
        null=True, blank=True,
        verbose_name=_("الدرجة")
    )
    criterion_scores = models.JSONField(
        default=dict, blank=True,
        verbose_name=_("درجات المعايير")
    )
    review_notes = models.TextField(blank=True, default='', verbose_name=_("ملاحظات المراجعة"))
    reviewed_at = models.DateTimeField(auto_now_add=True, verbose_name=_("وقت المراجعة"))

    class Meta:
        verbose_name = _("مراجعة البروبوزل")
        verbose_name_plural = _("مراجعات البروبوزل")
        ordering = ['-reviewed_at']


class ProposalChairDecision(SoftDeleteModel, ExIdModel):
    """قرار رئيس القسم على البروبوزل"""
    fk_proposal = models.ForeignKey(
        StudentProposal, on_delete=models.CASCADE,
        related_name='chair_decisions', verbose_name=_("البروبوزل")
    )
    fk_version = models.ForeignKey(
        ProposalVersion, on_delete=models.CASCADE,
        related_name='chair_decisions', verbose_name=_("نسخة البروبوزل")
    )
    fk_actor = models.ForeignKey(
        'usermanager.User',
        on_delete=models.PROTECT,
        related_name='chair_proposal_decisions',
        verbose_name=_("رئيس القسم")
    )
    decision = models.PositiveSmallIntegerField(
        choices=DecisionChoices.choices,
        verbose_name=_("القرار النهائي")
    )
    reason = models.TextField(blank=True, default='', verbose_name=_("سبب القرار"))
    decided_at = models.DateTimeField(auto_now_add=True, verbose_name=_("وقت صدور القرار"))

    class Meta:
        verbose_name = _("قرار رئيس القسم على البروبوزل")
        verbose_name_plural = _("قرارات رئيس القسم على البروبوزلات")
        ordering = ['-decided_at']
