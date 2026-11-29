"""
gpms/services/supervision_service.py
منطق الأعمال لاجتماعات الإشراف الدوري وحضور الطلاب وتنبيهات تعثر الفرق (P2)
"""
from datetime import date
from typing import Any, Dict, List, Optional
from django.db import transaction
from django.db.models import Max
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from gpms.models import (
    ProjectTeam,
    TeamMember,
    SupervisionMeeting,
    MeetingAttendance,
)
from gpms.choices import (
    GPMSRoleChoices,
    AttendanceStatusChoices,
    NotificationCategoryChoices,
    NotificationSeverityChoices,
)
from gpms.permissions import GPMSAccessControl
from .audit_service import AuditService
from .notification_service import NotificationService
from .ums_queries import UMSDataService


class SupervisionService:
    """الخدمة المركزية لتوثيق اجتماعات الإشراف الأكاديمي وحضور أعضاء الفريق"""

    @classmethod
    def _require_meeting_manage_access(cls, actor_user, team: ProjectTeam) -> int:
        emp = UMSDataService.get_employee_by_user(actor_user)
        fallback_emp_id = team.fk_supervisor_employee_id or (emp.employee_id if emp else None)

        if GPMSAccessControl.is_central_actor(actor_user):
            if not fallback_emp_id:
                raise ValidationException('يجب تعيين مشرف أكاديمي للفريق أو ارتباط المستخدم بسجل موظف قبل توثيق اجتماع الإشراف.')
            return int(fallback_emp_id)

        roles = GPMSAccessControl.get_user_roles(actor_user)
        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            allowed_branches = GPMSAccessControl.get_user_branch_ids(actor_user)
            if not allowed_branches or (team.fk_branch_id and team.fk_branch_id not in allowed_branches):
                raise PermissionDenied('لا يمكنك إدارة اجتماعات فريق خارج نطاق جامعتك.')
            if not fallback_emp_id:
                raise ValidationException('يجب تعيين مشرف أكاديمي للفريق قبل توثيق اجتماع الإشراف.')
            return int(fallback_emp_id)

        if GPMSRoleChoices.R05_DEPT_HEAD in roles:
            GPMSAccessControl.require_department_head_for_section(
                actor_user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
            )
            if not fallback_emp_id:
                raise ValidationException('يجب تعيين مشرف أكاديمي للفريق قبل توثيق اجتماع الإشراف.')
            return int(fallback_emp_id)

        if GPMSRoleChoices.R06_SUPERVISOR in roles:
            return GPMSAccessControl.require_assigned_supervisor(actor_user, team)

        raise PermissionDenied('تسجيل وتعديل اجتماعات الإشراف محصور بالمشرف المعين أو رئيس القسم أو إدارة الجامعة.')

    @classmethod
    def _sync_attendances(cls, meeting: SupervisionMeeting, attendances_payload: Optional[List[Dict[str, Any]]]):
        if not attendances_payload:
            return
        team_members = {
            m.id: m
            for m in TeamMember.objects.filter(fk_team=meeting.fk_team, is_deleted=False)
        }
        team_members_by_student = {m.fk_student_id: m for m in team_members.values()}
        valid_statuses = {
            AttendanceStatusChoices.PRESENT,
            AttendanceStatusChoices.ABSENT,
            AttendanceStatusChoices.EXCUSED,
        }

        for row in attendances_payload:
            if not isinstance(row, dict):
                continue
            member_id = row.get('fk_team_member') or row.get('team_member_id')
            student_id = row.get('fk_student_id') or row.get('student_id')
            member = None
            if member_id:
                member = team_members.get(int(member_id))
            elif student_id:
                member = team_members_by_student.get(int(student_id))
            if not member:
                raise ValidationException('أحد سجلات الحضور يشير إلى عضو غير تابع لهذا الفريق.')

            status_val = int(row.get('status', AttendanceStatusChoices.PRESENT))
            if status_val not in valid_statuses:
                raise ValidationException('حالة الحضور المحددة غير صالحة.')

            att = MeetingAttendance.objects.filter(
                fk_meeting=meeting,
                fk_team_member=member,
                is_deleted=False,
            ).first()
            if att:
                att.status = status_val
                att.note = str(row.get('note', '') or '')[:500]
                att.save(update_fields=['status', 'note'])
            else:
                MeetingAttendance.objects.create(
                    fk_meeting=meeting,
                    fk_team_member=member,
                    fk_student_id=member.fk_student_id,
                    status=status_val,
                    note=str(row.get('note', '') or '')[:500],
                )

    @classmethod
    @transaction.atomic
    def create_meeting(
        cls,
        *,
        team: ProjectTeam,
        meeting_date: date,
        topic: str,
        minutes: str,
        action_items: str = '',
        is_at_risk: bool = False,
        at_risk_reason: str = '',
        meeting_number: Optional[int] = None,
        attendances: Optional[List[Dict[str, Any]]] = None,
        actor_user=None,
        request=None,
    ) -> SupervisionMeeting:
        team = ProjectTeam.objects.select_for_update().get(pk=team.pk)
        sup_emp_id = cls._require_meeting_manage_access(actor_user, team)

        if not topic or not str(topic).strip():
            raise ValidationException('يجب إدخال موضوع اجتماع الإشراف.')
        if not minutes or not str(minutes).strip():
            raise ValidationException('يجب إدخال محضر اجتماع الإشراف.')
        if is_at_risk and not (at_risk_reason and str(at_risk_reason).strip()):
            raise ValidationException('يجب توضيح سبب تنبيه التعثر عند تفعيل علامة تعثر الفريق.')

        if not meeting_number:
            max_num = SupervisionMeeting.objects.filter(
                fk_team=team, is_deleted=False
            ).aggregate(m=Max('meeting_number'))['m'] or 0
            meeting_number = max_num + 1

        meeting = SupervisionMeeting.objects.create(
            fk_team=team,
            fk_branch_id=team.fk_branch_id,
            fk_supervisor_employee_id=int(sup_emp_id),
            meeting_number=int(meeting_number),
            meeting_date=meeting_date,
            topic=str(topic).strip(),
            minutes=str(minutes).strip(),
            action_items=str(action_items or '').strip(),
            is_at_risk=bool(is_at_risk),
            at_risk_reason=str(at_risk_reason or '').strip(),
            fk_created_by=actor_user if getattr(actor_user, 'is_authenticated', False) else None,
        )

        cls._sync_attendances(meeting, attendances)

        AuditService.log(
            actor_user=actor_user,
            action='CREATE_SUPERVISION_MEETING',
            entity_type='SupervisionMeeting',
            entity_id=meeting.id,
            new_values={
                'team_id': team.id,
                'meeting_number': meeting.meeting_number,
                'meeting_date': str(meeting.meeting_date),
                'is_at_risk': meeting.is_at_risk,
            },
            reason=f'توثيق اجتماع إشراف #{meeting.meeting_number}',
            branch_id=team.fk_branch_id,
            request=request,
        )

        # إشعار أعضاء الفريق بالاجتماع
        member_uids = NotificationService.get_team_member_user_ids(team)
        NotificationService.notify(
            recipients=member_uids,
            title_ar=f'توثيق اجتماع الإشراف رقم #{meeting.meeting_number}',
            title_en=f'Supervision Meeting #{meeting.meeting_number} Logged',
            body_ar=f'تم توثيق محضر اجتماع الإشراف ({meeting.topic}) بتاريخ {meeting.meeting_date}.',
            body_en=f'Supervision meeting "{meeting.topic}" on {meeting.meeting_date} was logged.',
            category=NotificationCategoryChoices.MEETING,
            severity=NotificationSeverityChoices.WARNING if meeting.is_at_risk else NotificationSeverityChoices.INFO,
            action_route='gpms-supervision-meetings',
            entity_type='SupervisionMeeting',
            entity_id=meeting.id,
        )

        # في حال تعثر الفريق، إرسال تنبيه عاجل لرئيس القسم ومدير الجامعة
        if meeting.is_at_risk:
            admin_uids = NotificationService.get_branch_chairs_and_admins_user_ids(
                branch_id=team.fk_branch_id,
                section_id=team.fk_section_id,
            )
            NotificationService.notify(
                recipients=admin_uids,
                title_ar=f'تنبيه تعثر فريق #{team.id}',
                title_en=f'Team #{team.id} At-Risk Alert',
                body_ar=f'أشار المشرف إلى تعثر فريق #{team.id} في الاجتماع #{meeting.meeting_number}: {meeting.at_risk_reason}',
                body_en=f'Supervisor flagged Team #{team.id} as at-risk in meeting #{meeting.meeting_number}: {meeting.at_risk_reason}',
                category=NotificationCategoryChoices.MEETING,
                severity=NotificationSeverityChoices.ERROR,
                action_route='gpms-supervision-meetings',
                entity_type='SupervisionMeeting',
                entity_id=meeting.id,
            )

        return meeting

    @classmethod
    @transaction.atomic
    def update_meeting(
        cls,
        *,
        meeting: SupervisionMeeting,
        validated_data: Dict[str, Any],
        attendances: Optional[List[Dict[str, Any]]] = None,
        actor_user=None,
        request=None,
    ) -> SupervisionMeeting:
        meeting = SupervisionMeeting.objects.select_for_update().select_related('fk_team').get(pk=meeting.pk)
        cls._require_meeting_manage_access(actor_user, meeting.fk_team)

        was_at_risk = meeting.is_at_risk
        for field in (
            'meeting_number', 'meeting_date', 'topic', 'minutes',
            'action_items', 'is_at_risk', 'at_risk_reason',
        ):
            if field in validated_data:
                setattr(meeting, field, validated_data[field])

        if meeting.is_at_risk and not (meeting.at_risk_reason and str(meeting.at_risk_reason).strip()):
            raise ValidationException('يجب توضيح سبب تنبيه التعثر عند تفعيل علامة تعثر الفريق.')

        meeting.save()
        if attendances is not None:
            cls._sync_attendances(meeting, attendances)

        AuditService.log(
            actor_user=actor_user,
            action='UPDATE_SUPERVISION_MEETING',
            entity_type='SupervisionMeeting',
            entity_id=meeting.id,
            new_values={'meeting_number': meeting.meeting_number, 'is_at_risk': meeting.is_at_risk},
            reason='تحديث محضر اجتماع الإشراف',
            branch_id=meeting.fk_branch_id,
            request=request,
        )

        if meeting.is_at_risk and not was_at_risk:
            admin_uids = NotificationService.get_branch_chairs_and_admins_user_ids(
                branch_id=meeting.fk_branch_id,
                section_id=meeting.fk_team.fk_section_id,
            )
            NotificationService.notify(
                recipients=admin_uids,
                title_ar=f'تنبيه تعثر فريق #{meeting.fk_team_id}',
                title_en=f'Team #{meeting.fk_team_id} At-Risk Alert',
                body_ar=f'تم تصنيف فريق #{meeting.fk_team_id} كفريق متعثر: {meeting.at_risk_reason}',
                body_en=f'Team #{meeting.fk_team_id} flagged as at-risk: {meeting.at_risk_reason}',
                category=NotificationCategoryChoices.MEETING,
                severity=NotificationSeverityChoices.ERROR,
                action_route='gpms-supervision-meetings',
                entity_type='SupervisionMeeting',
                entity_id=meeting.id,
            )

        return meeting
