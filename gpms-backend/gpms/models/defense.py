"""
gpms/models/defense.py
موديلات لجان المناقشة وأعضائها وجلسات المناقشة المجدولة (P2)
"""
from django.db.models import Q, UniqueConstraint
from django.utils.translation import gettext_lazy as _
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel, models
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel
from gpms.choices.choices import DefenseRoleChoices, DefenseSessionStatusChoices


class DefenseCommittee(SoftDeleteModel, ExIdModel):
    """لجنة مناقشة مشروع التخرج لفريق معتمد"""
    fk_team = models.ForeignKey(
        'gpms.ProjectTeam',
        on_delete=models.PROTECT,
        related_name='defense_committees',
        verbose_name=_("الفريق"),
    )
    fk_branch = models.ForeignKey(
        'common.Organization',
        on_delete=models.PROTECT,
        related_name='gpms_defense_committees',
        verbose_name=_("الجامعة/الفرع"),
    )
    name = models.CharField(max_length=255, verbose_name=_("اسم اللجنة"))
    notes = models.TextField(blank=True, default='', verbose_name=_("ملاحظات"))
    is_confirmed = models.BooleanField(default=False, verbose_name=_("هل اللجنة معتمدة؟"))
    fk_created_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='created_defense_committees',
        verbose_name=_("منشئ اللجنة"),
    )

    def __str__(self):
        return f"{self.name} (Team #{self.fk_team_id})"

    class Meta:
        verbose_name = _("لجنة مناقشة")
        verbose_name_plural = _("لجان المناقشة")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['fk_branch', 'is_confirmed']),
            models.Index(fields=['fk_team']),
        ]
        constraints = [
            UniqueConstraint(
                fields=['fk_team'],
                condition=Q(is_deleted=False),
                name='unique_active_defense_committee_per_team',
            ),
        ]


class DefenseCommitteeMember(SoftDeleteModel, ExIdModel):
    """عضو في لجنة المناقشة (رئيس لجنة، ممتحن داخلي، أو ممتحن خارجي)"""
    fk_committee = models.ForeignKey(
        DefenseCommittee,
        on_delete=models.CASCADE,
        related_name='members',
        verbose_name=_("لجنة المناقشة"),
    )
    fk_employee = models.ForeignKey(
        'employee_affairs.Employee',
        on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='gpms_defense_memberships',
        verbose_name=_("عضو هيئة التدريس"),
    )
    external_name = models.CharField(
        max_length=255, blank=True, default='',
        verbose_name=_("اسم الممتحن الخارجي"),
    )
    external_affiliation = models.CharField(
        max_length=255, blank=True, default='',
        verbose_name=_("جهة الممتحن الخارجي"),
    )
    role = models.PositiveSmallIntegerField(
        choices=DefenseRoleChoices.choices,
        default=DefenseRoleChoices.INTERNAL_EXAMINER,
        verbose_name=_("الدور في اللجنة"),
    )
    notes = models.TextField(blank=True, default='', verbose_name=_("ملاحظات"))

    def __str__(self):
        who = self.external_name or f"Employee #{self.fk_employee_id}"
        return f"{who} ({self.get_role_display()})"

    class Meta:
        verbose_name = _("عضو لجنة مناقشة")
        verbose_name_plural = _("أعضاء لجان المناقشة")
        ordering = ['role', 'id']
        indexes = [
            models.Index(fields=['fk_committee', 'role']),
            models.Index(fields=['fk_employee']),
        ]
        constraints = [
            UniqueConstraint(
                fields=['fk_committee', 'fk_employee'],
                condition=Q(fk_employee__isnull=False, is_deleted=False),
                name='unique_employee_per_defense_committee',
            ),
        ]


class DefenseSession(SoftDeleteModel, ExIdModel):
    """جلسة مناقشة مجدولة مع فحص تعارض القاعات والممتحنين ومحضر الجلسة"""
    fk_committee = models.ForeignKey(
        DefenseCommittee,
        on_delete=models.PROTECT,
        related_name='sessions',
        verbose_name=_("لجنة المناقشة"),
    )
    fk_team = models.ForeignKey(
        'gpms.ProjectTeam',
        on_delete=models.PROTECT,
        related_name='defense_sessions',
        verbose_name=_("الفريق"),
    )
    fk_branch = models.ForeignKey(
        'common.Organization',
        on_delete=models.PROTECT,
        related_name='gpms_defense_sessions',
        verbose_name=_("الجامعة/الفرع"),
    )
    scheduled_date = models.DateField(verbose_name=_("تاريخ المناقشة"))
    start_time = models.TimeField(verbose_name=_("وقت البداية"))
    end_time = models.TimeField(verbose_name=_("وقت النهاية"))
    location = models.CharField(
        max_length=255, blank=True, default='',
        verbose_name=_("القاعة / المكان"),
    )
    online_link = models.URLField(
        max_length=500, blank=True, default='',
        verbose_name=_("رابط الجلسة الإلكترونية"),
    )
    status = models.PositiveSmallIntegerField(
        choices=DefenseSessionStatusChoices.choices,
        default=DefenseSessionStatusChoices.SCHEDULED,
        verbose_name=_("حالة الجلسة"),
    )
    minutes = models.TextField(blank=True, default='', verbose_name=_("محضر المناقشة"))
    required_revisions = models.TextField(blank=True, default='', verbose_name=_("التعديلات المطلوبة"))
    revisions_deadline = models.DateField(null=True, blank=True, verbose_name=_("آخر موعد للتعديلات"))
    revisions_verified = models.BooleanField(default=False, verbose_name=_("تم التحقق من التعديلات"))

    def __str__(self):
        return f"Defense Session Team #{self.fk_team_id} on {self.scheduled_date}"

    class Meta:
        verbose_name = _("جلسة مناقشة")
        verbose_name_plural = _("جلسات المناقشة")
        ordering = ['scheduled_date', 'start_time', 'id']
        indexes = [
            models.Index(fields=['fk_branch', 'scheduled_date']),
            models.Index(fields=['fk_team', 'status']),
            models.Index(fields=['scheduled_date', 'status']),
        ]
