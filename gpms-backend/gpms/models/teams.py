"""
gpms/models/teams.py
موديلات الفرق وطلبات العضوية — مرتبطة مباشرة بجداول نظام الجامعات (UMS) عبر ForeignKey
"""
from django.db.models import Q, UniqueConstraint
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel, models
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel
from .projects import SuggestedProject
from gpms.choices.choices import (
    TeamStatusChoices, MemberStatusChoices,
    JoinRequestStatusChoices, WithdrawalRequestStatusChoices, DecisionChoices,
    InvitationStatusChoices,
)


class ProjectTeam(SoftDeleteModel, ExIdModel):
    """فريق المشروع - وحدة العمل الأساسية"""
    fk_project = models.ForeignKey(
        SuggestedProject, on_delete=models.PROTECT,
        related_name='teams', verbose_name=_("المشروع")
    )

    # روابط مباشرة بجداول نظام الجامعات (UMS) و OpenSoftCore
    fk_branch = models.ForeignKey(
        'common.Organization',
        on_delete=models.PROTECT,
        related_name='gpms_teams',
        verbose_name=_("الجامعة/الفرع")
    )
    fk_section = models.ForeignKey(
        'system_management.Section',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='gpms_teams',
        verbose_name=_("القسم المسؤول")
    )
    fk_academic_year = models.ForeignKey(
        'system_management.AcademicYear',
        on_delete=models.PROTECT,
        related_name='gpms_teams',
        verbose_name=_("السنة الأكاديمية")
    )

    # قيود الفريق المحفوظة وقت الإنشاء
    min_size_at_creation = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name=_("الحد الأدنى وقت إنشاء الفريق")
    )
    capacity_snapshot = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name=_("الحد الأقصى المحفوظ وقت إنشاء الفريق")
    )

    # الحالة والاعتماد
    status = models.PositiveSmallIntegerField(
        choices=TeamStatusChoices.choices,
        default=TeamStatusChoices.FORMING,
        verbose_name=_("حالة الفريق")
    )
    fk_supervisor_employee = models.ForeignKey(
        'employee_affairs.Employee',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='gpms_supervised_teams',
        verbose_name=_("المشرف الأكاديمي")
    )
    requires_policy_review = models.BooleanField(
        default=False,
        verbose_name=_("يتطلب مراجعة سياسة")
    )
    fk_approved_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='approved_teams',
        verbose_name=_("المعتمِد")
    )
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت الاعتماد"))
    decision_reason = models.TextField(blank=True, default='', verbose_name=_("سبب القرار"))
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاريخ انتهاء الفريق"))
    version = models.PositiveIntegerField(default=1, verbose_name=_("إصدار سجل الفريق"))

    def __str__(self):
        return f"Team #{self.id} - {self.fk_project.title}"

    @property
    def active_members_count(self):
        return self.members.filter(
            status=MemberStatusChoices.ACTIVE,
            is_deleted=False
        ).count()

    @property
    def is_full(self):
        return self.active_members_count >= self.capacity_snapshot

    class Meta:
        verbose_name = _("فريق المشروع")
        verbose_name_plural = _("فرق المشاريع")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['fk_branch', 'status']),
            models.Index(fields=['fk_project']),
            models.Index(fields=['fk_academic_year']),
            models.Index(fields=['fk_section', 'status']),
            models.Index(fields=['fk_supervisor_employee']),
        ]


class TeamMember(SoftDeleteModel, ExIdModel):
    """عضو في فريق المشروع"""
    fk_team = models.ForeignKey(
        ProjectTeam, on_delete=models.CASCADE,
        related_name='members', verbose_name=_("الفريق")
    )
    fk_student = models.ForeignKey(
        'student_affairs.Student',
        on_delete=models.PROTECT,
        related_name='gpms_team_memberships',
        verbose_name=_("الطالب")
    )
    fk_student_batch = models.ForeignKey(
        'student_affairs.StudentBatch',
        on_delete=models.PROTECT,
        related_name='gpms_team_memberships',
        verbose_name=_("السجل الأكاديمي للطالب")
    )

    status = models.PositiveSmallIntegerField(
        choices=MemberStatusChoices.choices,
        default=MemberStatusChoices.ACTIVE,
        verbose_name=_("حالة العضوية")
    )
    is_representative = models.BooleanField(
        default=False, verbose_name=_("ممثل الفريق")
    )
    joined_at = models.DateTimeField(default=timezone.now, null=True, blank=True, verbose_name=_("وقت الانضمام"))
    left_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت الانسحاب"))

    def __str__(self):
        return f"Member (student:{self.fk_student_id}) in Team#{self.fk_team_id}"

    class Meta:
        verbose_name = _("عضو الفريق")
        verbose_name_plural = _("أعضاء الفريق")
        indexes = [
            models.Index(fields=['fk_student', 'status']),
        ]
        constraints = [
            # BR12: للطالب عضوية نشطة واحدة فقط في النظام كله
            UniqueConstraint(
                fields=['fk_student'],
                condition=Q(status=MemberStatusChoices.ACTIVE, is_deleted=False),
                name='unique_active_student_membership_global',
            ),
            # حد أقصى ممثل نشط واحد لكل فريق
            UniqueConstraint(
                fields=['fk_team'],
                condition=Q(is_representative=True, status=MemberStatusChoices.ACTIVE, is_deleted=False),
                name='unique_active_representative_per_team',
            ),
        ]


class TeamDecisionLog(SoftDeleteModel, ExIdModel):
    """سجل قرارات الفريق"""
    fk_team = models.ForeignKey(
        ProjectTeam, on_delete=models.CASCADE,
        related_name='decision_logs', verbose_name=_("الفريق")
    )
    decision = models.PositiveSmallIntegerField(
        choices=DecisionChoices.choices,
        verbose_name=_("القرار")
    )
    reason = models.TextField(verbose_name=_("سبب الإجراء"))
    fk_actor = models.ForeignKey(
        'usermanager.User',
        on_delete=models.PROTECT,
        related_name='team_decisions',
        verbose_name=_("المستخدم المنفذ")
    )
    fk_supervisor_employee = models.ForeignKey(
        'employee_affairs.Employee',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='gpms_team_decision_logs',
        verbose_name=_("المشرف المعين")
    )
    is_override = models.BooleanField(default=False, verbose_name=_("هل القرار استثناء؟"))

    class Meta:
        verbose_name = _("سجل قرار الفريق")
        verbose_name_plural = _("سجلات قرارات الفريق")
        ordering = ['-created_at']


class TeamJoinRequest(SoftDeleteModel, ExIdModel):
    """طلب انضمام لفريق بعد الاعتماد (BR18 / BR19)"""
    fk_team = models.ForeignKey(
        ProjectTeam, on_delete=models.CASCADE,
        related_name='join_requests', verbose_name=_("الفريق المطلوب")
    )
    fk_student = models.ForeignKey(
        'student_affairs.Student',
        on_delete=models.PROTECT,
        related_name='gpms_join_requests',
        verbose_name=_("الطالب مقدم الطلب")
    )
    fk_student_batch = models.ForeignKey(
        'student_affairs.StudentBatch',
        on_delete=models.PROTECT,
        related_name='gpms_join_requests',
        verbose_name=_("السجل الأكاديمي")
    )
    reason = models.TextField(
        blank=True, default='',
        verbose_name=_("مبررات طلب الانضمام")
    )
    status = models.PositiveSmallIntegerField(
        choices=JoinRequestStatusChoices.choices,
        default=JoinRequestStatusChoices.PENDING,
        verbose_name=_("حالة طلب الانضمام")
    )
    submitted_at = models.DateTimeField(
        default=timezone.now,
        null=True, blank=True,
        verbose_name=_("وقت تقديم الطلب")
    )
    fk_reviewed_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='reviewed_join_requests',
        verbose_name=_("المراجع")
    )
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت المراجعة"))
    decision_reason = models.TextField(blank=True, default='', verbose_name=_("سبب القرار"))

    class Meta:
        verbose_name = _("طلب انضمام لفريق")
        verbose_name_plural = _("طلبات الانضمام للفرق")
        ordering = ['submitted_at', 'id']
        constraints = [
            UniqueConstraint(
                fields=['fk_team', 'fk_student'],
                condition=Q(status=JoinRequestStatusChoices.PENDING, is_deleted=False),
                name='unique_pending_join_request_per_student_team',
            ),
        ]


class TeamWithdrawalRequest(SoftDeleteModel, ExIdModel):
    """طلب انسحاب من فريق بعد الاعتماد (BR21–BR24)"""
    fk_team = models.ForeignKey(
        ProjectTeam, on_delete=models.CASCADE,
        related_name='withdrawal_requests', verbose_name=_("الفريق")
    )
    fk_member = models.ForeignKey(
        TeamMember, on_delete=models.CASCADE,
        related_name='withdrawal_requests', verbose_name=_("العضوية")
    )
    reason = models.TextField(verbose_name=_("سبب طلب الانسحاب"))
    status = models.PositiveSmallIntegerField(
        choices=WithdrawalRequestStatusChoices.choices,
        default=WithdrawalRequestStatusChoices.PENDING,
        verbose_name=_("حالة طلب الانسحاب")
    )
    fk_reviewed_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='reviewed_withdrawal_requests',
        verbose_name=_("المراجع")
    )
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت المراجعة"))
    decision_reason = models.TextField(blank=True, default='', verbose_name=_("سبب القرار"))

    class Meta:
        verbose_name = _("طلب انسحاب من فريق")
        verbose_name_plural = _("طلبات الانسحاب من الفرق")
        ordering = ['-created_at']
        constraints = [
            UniqueConstraint(
                fields=['fk_member'],
                condition=Q(status=WithdrawalRequestStatusChoices.PENDING, is_deleted=False),
                name='unique_pending_withdrawal_per_member',
            ),
        ]


class TeamInvitation(SoftDeleteModel, ExIdModel):
    """دعوة انضمام رسمية من ممثل الفريق إلى طالب مؤهل (P2)"""
    fk_team = models.ForeignKey(
        ProjectTeam,
        on_delete=models.CASCADE,
        related_name='invitations',
        verbose_name=_("الفريق"),
    )
    fk_invited_student = models.ForeignKey(
        'student_affairs.Student',
        on_delete=models.PROTECT,
        related_name='gpms_team_invitations',
        verbose_name=_("الطالب المدعو"),
    )
    fk_invited_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='sent_team_invitations',
        verbose_name=_("الداعي"),
    )
    status = models.PositiveSmallIntegerField(
        choices=InvitationStatusChoices.choices,
        default=InvitationStatusChoices.PENDING,
        verbose_name=_("حالة الدعوة"),
    )
    message = models.TextField(blank=True, default='', verbose_name=_("رسالة الدعوة"))
    responded_at = models.DateTimeField(null=True, blank=True, verbose_name=_("وقت الرد"))

    def __str__(self):
        return f"Invitation Team #{self.fk_team_id} -> Student #{self.fk_invited_student_id} ({self.get_status_display()})"

    class Meta:
        verbose_name = _("دعوة انضمام لفريق")
        verbose_name_plural = _("دعوات الانضمام للفرق")
        ordering = ['-created_at', '-id']
        indexes = [
            models.Index(fields=['fk_invited_student', 'status']),
            models.Index(fields=['fk_team', 'status']),
        ]
        constraints = [
            UniqueConstraint(
                fields=['fk_team', 'fk_invited_student'],
                condition=Q(status=InvitationStatusChoices.PENDING, is_deleted=False),
                name='unique_pending_invitation_per_team_student',
            ),
        ]
