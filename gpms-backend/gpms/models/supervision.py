"""
gpms/models/supervision.py
موديلات اجتماعات الإشراف الدوري وحضور أعضاء الفريق وتنبيهات التعثر (P2)
"""
from django.db.models import Q, UniqueConstraint
from django.utils.translation import gettext_lazy as _
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel, models
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel
from gpms.choices.choices import AttendanceStatusChoices


class SupervisionMeeting(SoftDeleteModel, ExIdModel):
    """محضر اجتماع إشراف أكاديمي لفريق مشروع"""
    fk_team = models.ForeignKey(
        'gpms.ProjectTeam',
        on_delete=models.CASCADE,
        related_name='supervision_meetings',
        verbose_name=_("الفريق"),
    )
    fk_branch = models.ForeignKey(
        'common.Organization',
        on_delete=models.PROTECT,
        related_name='gpms_supervision_meetings',
        verbose_name=_("الجامعة/الفرع"),
    )
    fk_supervisor_employee = models.ForeignKey(
        'employee_affairs.Employee',
        on_delete=models.PROTECT,
        related_name='gpms_supervision_meetings',
        verbose_name=_("المشرف الأكاديمي"),
    )
    meeting_number = models.PositiveIntegerField(default=1, verbose_name=_("رقم الاجتماع"))
    meeting_date = models.DateField(verbose_name=_("تاريخ الاجتماع"))
    topic = models.CharField(max_length=255, verbose_name=_("موضوع الاجتماع"))
    minutes = models.TextField(verbose_name=_("محضر الاجتماع"))
    action_items = models.TextField(blank=True, default='', verbose_name=_("المهام والإجراءات المطلوبة"))
    is_at_risk = models.BooleanField(default=False, verbose_name=_("تنبيه تعثر الفريق"))
    at_risk_reason = models.TextField(blank=True, default='', verbose_name=_("سبب التنبيه"))
    fk_created_by = models.ForeignKey(
        'usermanager.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='created_supervision_meetings',
        verbose_name=_("مسجل الاجتماع"),
    )

    def __str__(self):
        return f"Meeting #{self.meeting_number} - Team #{self.fk_team_id} ({self.meeting_date})"

    class Meta:
        verbose_name = _("اجتماع إشراف")
        verbose_name_plural = _("اجتماعات الإشراف")
        ordering = ['-meeting_date', '-meeting_number', '-id']
        indexes = [
            models.Index(fields=['fk_branch', 'meeting_date']),
            models.Index(fields=['fk_team', 'is_at_risk']),
            models.Index(fields=['fk_supervisor_employee']),
        ]


class MeetingAttendance(SoftDeleteModel, ExIdModel):
    """سجل حضور طالب في اجتماع إشراف دوري"""
    fk_meeting = models.ForeignKey(
        SupervisionMeeting,
        on_delete=models.CASCADE,
        related_name='attendances',
        verbose_name=_("الاجتماع"),
    )
    fk_team_member = models.ForeignKey(
        'gpms.TeamMember',
        on_delete=models.CASCADE,
        related_name='meeting_attendances',
        verbose_name=_("عضو الفريق"),
    )
    fk_student = models.ForeignKey(
        'student_affairs.Student',
        on_delete=models.PROTECT,
        related_name='gpms_meeting_attendances',
        verbose_name=_("الطالب"),
    )
    status = models.PositiveSmallIntegerField(
        choices=AttendanceStatusChoices.choices,
        default=AttendanceStatusChoices.PRESENT,
        verbose_name=_("حالة الحضور"),
    )
    note = models.CharField(max_length=500, blank=True, default='', verbose_name=_("ملاحظة"))

    def __str__(self):
        return f"Student #{self.fk_student_id} - {self.get_status_display()}"

    class Meta:
        verbose_name = _("حضور اجتماع إشراف")
        verbose_name_plural = _("سجلات حضور اجتماعات الإشراف")
        ordering = ['fk_meeting', 'id']
        constraints = [
            UniqueConstraint(
                fields=['fk_meeting', 'fk_team_member'],
                condition=Q(is_deleted=False),
                name='unique_active_attendance_per_meeting_member',
            ),
        ]
