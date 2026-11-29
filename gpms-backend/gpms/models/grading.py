"""
gpms/models/grading.py
موديلات نظام التقييم والدرجات الموزونة متعدد المراحل والدرجات الفردية للطلاب (P2)
"""
from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Q, UniqueConstraint
from django.utils.translation import gettext_lazy as _
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel, models
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel
from gpms.choices.choices import GradeRatificationStatusChoices


class GradeScheme(SoftDeleteModel, ExIdModel):
    """مخطط توزيع أوزان الدرجات (المشرف + النصفي + المناقشة = 100%)"""
    name_ar = models.CharField(max_length=255, verbose_name=_("اسم مخطط الدرجات بالعربية"))
    name_en = models.CharField(max_length=255, blank=True, default='', verbose_name=_("اسم مخطط الدرجات بالإنجليزية"))
    fk_branch = models.ForeignKey(
        'common.Organization',
        on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='gpms_grade_schemes',
        verbose_name=_("الجامعة/الفرع"),
    )
    fk_output_type = models.ForeignKey(
        'gpms.OutputType',
        on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='grade_schemes',
        verbose_name=_("نوع المخرج"),
    )
    supervisor_weight = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=Decimal('30.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name=_("وزن تقييم المشرف (%)"),
    )
    midterm_weight = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=Decimal('20.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name=_("وزن التقييم النصفي (%)"),
    )
    defense_weight = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=Decimal('50.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name=_("وزن لجنة المناقشة (%)"),
    )
    passing_score = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=Decimal('60.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name=_("درجة النجاح الدنيا"),
    )
    is_active = models.BooleanField(default=True, verbose_name=_("مفعّل"))

    def __str__(self):
        return f"{self.name_ar} ({self.supervisor_weight}/{self.midterm_weight}/{self.defense_weight})"

    class Meta:
        verbose_name = _("مخطط درجات")
        verbose_name_plural = _("مخططات الدرجات")
        ordering = ['-is_active', '-created_at']


class TeamGradeRecord(SoftDeleteModel, ExIdModel):
    """سجل درجات الفريق الموزون وقفل الاعتماد الرسمي"""
    fk_team = models.ForeignKey(
        'gpms.ProjectTeam',
        on_delete=models.PROTECT,
        related_name='grade_records',
        verbose_name=_("الفريق"),
    )
    fk_branch = models.ForeignKey(
        'common.Organization',
        on_delete=models.PROTECT,
        related_name='gpms_team_grades',
        verbose_name=_("الجامعة/الفرع"),
    )
    fk_scheme = models.ForeignKey(
        GradeScheme,
        on_delete=models.PROTECT,
        related_name='team_grades',
        verbose_name=_("مخطط الدرجات"),
    )
    supervisor_score = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name=_("درجة المشرف"),
    )
    midterm_score = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name=_("درجة التقييم النصفي"),
    )
    defense_score = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name=_("درجة لجنة المناقشة"),
    )
    weighted_total = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        verbose_name=_("المجموع الموزون"),
    )
    status = models.PositiveSmallIntegerField(
        choices=GradeRatificationStatusChoices.choices,
        default=GradeRatificationStatusChoices.DRAFT,
        verbose_name=_("حالة الاعتماد"),
    )
    fk_ratified_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='ratified_team_grades',
        verbose_name=_("المعتمِد"),
    )
    ratified_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت الاعتماد"))
    notes = models.TextField(blank=True, default='', verbose_name=_("ملاحظات"))

    def __str__(self):
        return f"Team #{self.fk_team_id} Grade ({self.weighted_total or '-'})"

    class Meta:
        verbose_name = _("سجل درجات الفريق")
        verbose_name_plural = _("سجلات درجات الفرق")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['fk_branch', 'status']),
            models.Index(fields=['fk_team']),
        ]
        constraints = [
            UniqueConstraint(
                fields=['fk_team'],
                condition=Q(is_deleted=False),
                name='unique_active_team_grade_record_per_team',
            ),
        ]


class StudentIndividualGrade(SoftDeleteModel, ExIdModel):
    """الدرجة الفردية لكل طالب داخل الفريق"""
    fk_team_grade = models.ForeignKey(
        TeamGradeRecord,
        on_delete=models.CASCADE,
        related_name='student_grades',
        verbose_name=_("سجل درجات الفريق"),
    )
    fk_team_member = models.ForeignKey(
        'gpms.TeamMember',
        on_delete=models.PROTECT,
        related_name='individual_grades',
        verbose_name=_("عضو الفريق"),
    )
    fk_student = models.ForeignKey(
        'student_affairs.Student',
        on_delete=models.PROTECT,
        related_name='gpms_individual_grades',
        verbose_name=_("الطالب"),
    )
    supervisor_score = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name=_("درجة المشرف"),
    )
    midterm_score = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name=_("درجة التقييم النصفي"),
    )
    defense_score = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name=_("درجة لجنة المناقشة"),
    )
    individual_adjustment = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('-100.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name=_("التعديل الفردي"),
    )
    final_score = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        verbose_name=_("الدرجة النهائية"),
    )
    letter_grade = models.CharField(max_length=5, blank=True, default='', verbose_name=_("التقدير الحرفي"))
    is_passed = models.BooleanField(default=False, verbose_name=_("ناجح"))
    notes = models.TextField(blank=True, default='', verbose_name=_("ملاحظات"))

    def __str__(self):
        return f"Student #{self.fk_student_id} - {self.final_score or '-'} ({self.letter_grade})"

    class Meta:
        verbose_name = _("درجة طالب فردية")
        verbose_name_plural = _("درجات الطلاب الفردية")
        ordering = ['fk_team_grade', 'id']
        indexes = [
            models.Index(fields=['fk_student']),
            models.Index(fields=['fk_team_grade']),
        ]
        constraints = [
            UniqueConstraint(
                fields=['fk_team_grade', 'fk_team_member'],
                condition=Q(is_deleted=False),
                name='unique_active_student_grade_per_team_record',
            ),
        ]
