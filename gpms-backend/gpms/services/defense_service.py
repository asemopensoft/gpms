"""
gpms/services/defense_service.py
منطق الأعمال للجان المناقشة وجدولة الجلسات وفحص تضارب المصالح وتعارض القاعات والممتحنين (P2)
"""
from datetime import date, time
from typing import Optional
from django.db import transaction
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from gpms.models import (
    ProjectTeam,
    DefenseCommittee,
    DefenseCommitteeMember,
    DefenseSession,
)
from gpms.choices import (
    GPMSRoleChoices,
    TeamStatusChoices,
    DefenseRoleChoices,
    DefenseSessionStatusChoices,
    NotificationCategoryChoices,
    NotificationSeverityChoices,
)
from employee_affairs.models.Employee import Employee
from gpms.permissions import GPMSAccessControl
from .audit_service import AuditService
from .notification_service import NotificationService


class DefenseService:
    """الخدمة المركزية لإدارة لجان وجلسات مناقشة مشاريع التخرج"""

    MANAGER_ROLES = [
        GPMSRoleChoices.R01_ADMIN,
        GPMSRoleChoices.R02_MINISTRY,
        GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
        GPMSRoleChoices.R05_DEPT_HEAD,
    ]

    @classmethod
    def _require_manager_scope(cls, actor_user, team: ProjectTeam):
        GPMSAccessControl.require_roles(
            actor_user,
            cls.MANAGER_ROLES,
            'إدارة لجان وجلسات المناقشة محصورة برئيس القسم أو إدارة الجامعة أو الإدارة المركزية.',
        )
        if GPMSAccessControl.is_central_actor(actor_user):
            return
        roles = GPMSAccessControl.get_user_roles(actor_user)
        allowed_branches = GPMSAccessControl.get_user_branch_ids(actor_user)
        if not allowed_branches or (team.fk_branch_id and team.fk_branch_id not in allowed_branches):
            raise PermissionDenied('لا يمكنك إدارة لجان أو جلسات مناقشة لفريق خارج نطاق جامعتك.')
        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles and GPMSRoleChoices.R05_DEPT_HEAD in roles:
            GPMSAccessControl.require_department_head_for_section(
                actor_user, team.fk_section_id, branch_id=team.fk_branch_id, team=team
            )

    @classmethod
    @transaction.atomic
    def create_committee(
        cls,
        *,
        team: ProjectTeam,
        name: str,
        notes: str = '',
        actor_user=None,
        request=None,
    ) -> DefenseCommittee:
        team = ProjectTeam.objects.select_for_update().select_related('fk_project').get(pk=team.pk)
        cls._require_manager_scope(actor_user, team)

        if team.status in (TeamStatusChoices.REJECTED, TeamStatusChoices.ARCHIVED, TeamStatusChoices.FORMING):
            raise ValidationException(
                f'لا يمكن تشكيل لجنة مناقشة لفريق في حالة ({team.get_status_display()}).'
            )

        if DefenseCommittee.objects.filter(fk_team=team, is_deleted=False).exists():
            raise ValidationException('توجد لجنة مناقشة نشطة بالفعل لهذا الفريق.')

        clean_name = (name or '').strip() or f'لجنة مناقشة فريق #{team.id}'
        committee = DefenseCommittee.objects.create(
            fk_team=team,
            fk_branch_id=team.fk_branch_id,
            name=clean_name,
            notes=notes or '',
            is_confirmed=False,
            fk_created_by=actor_user if getattr(actor_user, 'is_authenticated', False) else None,
        )

        AuditService.log(
            actor_user=actor_user,
            action='CREATE_DEFENSE_COMMITTEE',
            entity_type='DefenseCommittee',
            entity_id=committee.id,
            new_values={'team_id': team.id, 'name': committee.name},
            reason='تشكيل لجنة مناقشة جديدة',
            branch_id=team.fk_branch_id,
            request=request,
        )

        recipients = NotificationService.get_team_member_user_ids(team)
        sup_uid = NotificationService.get_employee_user_id(team.fk_supervisor_employee_id)
        if sup_uid:
            recipients.append(sup_uid)
        NotificationService.notify(
            recipients=recipients,
            title_ar='تم تشكيل لجنة المناقشة',
            title_en='Defense Committee Created',
            body_ar=f'تم تشكيل لجنة المناقشة ({committee.name}) لفريق #{team.id}.',
            body_en=f'Defense committee "{committee.name}" was created for Team #{team.id}.',
            category=NotificationCategoryChoices.DEFENSE,
            severity=NotificationSeverityChoices.INFO,
            action_route='gpms-defense',
            entity_type='DefenseCommittee',
            entity_id=committee.id,
        )
        return committee

    @classmethod
    @transaction.atomic
    def add_member(
        cls,
        *,
        committee: DefenseCommittee,
        role: int,
        fk_employee_id: Optional[int] = None,
        external_name: str = '',
        external_affiliation: str = '',
        notes: str = '',
        actor_user=None,
        request=None,
    ) -> DefenseCommitteeMember:
        committee = DefenseCommittee.objects.select_for_update().select_related('fk_team').get(pk=committee.pk)
        team = committee.fk_team
        cls._require_manager_scope(actor_user, team)

        role = int(role)
        if role not in (
            DefenseRoleChoices.CHAIR,
            DefenseRoleChoices.INTERNAL_EXAMINER,
            DefenseRoleChoices.EXTERNAL_EXAMINER,
        ):
            raise ValidationException('دور عضو لجنة المناقشة غير صالح.')

        emp_id = int(fk_employee_id) if fk_employee_id not in (None, '') else None
        clean_ext_name = (external_name or '').strip()
        clean_ext_aff = (external_affiliation or '').strip()

        if role == DefenseRoleChoices.EXTERNAL_EXAMINER:
            if not emp_id and not clean_ext_name:
                raise ValidationException('يجب إدخال اسم الممتحن الخارجي (أو معرفه الوظيفي).')
        else:
            if not emp_id:
                raise ValidationException('يجب تحديد عضو هيئة التدريس لرئيس اللجنة أو الممتحن الداخلي.')

        # قاعدة منع تضارب المصالح: مشرف الفريق لا يمكن أن يكون رئيساً للجنة أو ممتحناً خارجياً لنفس الفريق!
        if (
            emp_id is not None
            and team.fk_supervisor_employee_id
            and int(team.fk_supervisor_employee_id) == emp_id
            and role in (DefenseRoleChoices.CHAIR, DefenseRoleChoices.EXTERNAL_EXAMINER)
        ):
            raise ValidationException(
                'تعارض مصالح: لا يمكن للمشرف الأكاديمي المعين على الفريق أن يكون رئيساً للجنة أو ممتحناً خارجياً لنفس الفريق.'
            )

        if emp_id is not None:
            if DefenseCommitteeMember.objects.filter(
                fk_committee=committee,
                fk_employee_id=emp_id,
                is_deleted=False,
            ).exists():
                raise ValidationException('عضو هيئة التدريس مسجل بالفعل في لجنة المناقشة هذه.')

        if role == DefenseRoleChoices.CHAIR:
            if DefenseCommitteeMember.objects.filter(
                fk_committee=committee,
                role=DefenseRoleChoices.CHAIR,
                is_deleted=False,
            ).exists():
                raise ValidationException('توجد صفة رئيس لجنة مسجلة بالفعل لهذه اللجنة.')

        member = DefenseCommitteeMember.objects.create(
            fk_committee=committee,
            fk_employee_id=emp_id,
            external_name=clean_ext_name,
            external_affiliation=clean_ext_aff,
            role=role,
            notes=notes or '',
        )

        AuditService.log(
            actor_user=actor_user,
            action='ADD_DEFENSE_COMMITTEE_MEMBER',
            entity_type='DefenseCommitteeMember',
            entity_id=member.id,
            new_values={
                'committee_id': committee.id,
                'fk_employee_id': emp_id,
                'external_name': clean_ext_name,
                'role': role,
            },
            reason='إضافة عضو إلى لجنة المناقشة',
            branch_id=committee.fk_branch_id,
            request=request,
        )
        return member

    @classmethod
    @transaction.atomic
    def remove_member(
        cls,
        *,
        committee: DefenseCommittee,
        member_id: int,
        actor_user=None,
        request=None,
    ):
        committee = DefenseCommittee.objects.select_for_update().select_related('fk_team').get(pk=committee.pk)
        cls._require_manager_scope(actor_user, committee.fk_team)

        member = DefenseCommitteeMember.objects.filter(
            pk=member_id,
            fk_committee=committee,
            is_deleted=False,
        ).first()
        if not member:
            raise ValidationException('عضو اللجنة المحدد غير موجود في هذه اللجنة.')

        member.is_deleted = True
        member.save(update_fields=['is_deleted'])

        AuditService.log(
            actor_user=actor_user,
            action='REMOVE_DEFENSE_COMMITTEE_MEMBER',
            entity_type='DefenseCommitteeMember',
            entity_id=member.id,
            new_values={'committee_id': committee.id, 'is_deleted': True},
            reason='إزالة عضو من لجنة المناقشة',
            branch_id=committee.fk_branch_id,
            request=request,
        )
        return committee

    @classmethod
    @transaction.atomic
    def confirm_committee(
        cls,
        *,
        committee: DefenseCommittee,
        actor_user=None,
        request=None,
    ) -> DefenseCommittee:
        committee = DefenseCommittee.objects.select_for_update().select_related('fk_team').get(pk=committee.pk)
        cls._require_manager_scope(actor_user, committee.fk_team)

        active_members = list(committee.members.filter(is_deleted=False))
        if not any(m.role == DefenseRoleChoices.CHAIR for m in active_members):
            raise ValidationException('لا يمكن اعتماد لجنة المناقشة قبل تعيين رئيس اللجنة.')
        if len(active_members) < 2:
            raise ValidationException('يجب أن تضم لجنة المناقشة عضوين على الأقل قبل اعتمادها.')

        committee.is_confirmed = True
        committee.save(update_fields=['is_confirmed'])

        AuditService.log(
            actor_user=actor_user,
            action='CONFIRM_DEFENSE_COMMITTEE',
            entity_type='DefenseCommittee',
            entity_id=committee.id,
            new_values={'is_confirmed': True, 'members_count': len(active_members)},
            reason='اعتماد تشكيل لجنة المناقشة',
            branch_id=committee.fk_branch_id,
            request=request,
        )

        recipients = NotificationService.get_team_member_user_ids(committee.fk_team)
        for m in active_members:
            if m.fk_employee_id:
                uid = NotificationService.get_employee_user_id(m.fk_employee_id)
                if uid:
                    recipients.append(uid)
        NotificationService.notify(
            recipients=recipients,
            title_ar='تم اعتماد لجنة المناقشة',
            title_en='Defense Committee Confirmed',
            body_ar=f'تم اعتماد تشكيل لجنة المناقشة ({committee.name}) رسمياً.',
            body_en=f'Defense committee "{committee.name}" has been officially confirmed.',
            category=NotificationCategoryChoices.DEFENSE,
            severity=NotificationSeverityChoices.SUCCESS,
            action_route='gpms-defense',
            entity_type='DefenseCommittee',
            entity_id=committee.id,
        )
        return committee

    @classmethod
    def check_session_conflicts(
        cls,
        *,
        committee: DefenseCommittee,
        scheduled_date: date,
        start_time: time,
        end_time: time,
        location: str = '',
        exclude_session_id: Optional[int] = None,
    ):
        """
        فحص صارم لتعارض القاعة (location) وتعارض أعضاء اللجنة (fk_employee_id)
        في نفس اليوم (scheduled_date) ضمن الفترة الزمنية المتداخلة.
        """
        if not scheduled_date or not start_time or not end_time:
            raise ValidationException('يجب تحديد تاريخ الجلسة ووقت البداية ووقت النهاية.')
        if start_time >= end_time:
            raise ValidationException('وقت انتهاء جلسة المناقشة يجب أن يكون بعد وقت البداية.')

        overlapping_qs = DefenseSession.objects.filter(
            is_deleted=False,
            scheduled_date=scheduled_date,
            start_time__lt=end_time,
            end_time__gt=start_time,
        ).exclude(status=DefenseSessionStatusChoices.CANCELLED).select_related('fk_committee')

        if exclude_session_id:
            overlapping_qs = overlapping_qs.exclude(pk=exclude_session_id)

        overlapping_sessions = list(overlapping_qs)
        if not overlapping_sessions:
            return

        # 1. تعارض القاعة / المكان
        clean_loc = (location or '').strip().lower()
        if clean_loc:
            for existing in overlapping_sessions:
                if (existing.location or '').strip().lower() == clean_loc:
                    raise ValidationException(
                        f'تعارض في حجز القاعة ({location}): توجد جلسة مناقشة أخرى مجدولة في نفس القاعة '
                        f'من {existing.start_time.strftime("%H:%M")} إلى {existing.end_time.strftime("%H:%M")}.'
                    )

        # 2. تعارض أعضاء لجنة المناقشة (الممتحنين الداخليين / رئيس اللجنة)
        my_emp_ids = set(
            DefenseCommitteeMember.objects.filter(
                fk_committee=committee,
                fk_employee_id__isnull=False,
                is_deleted=False,
            ).values_list('fk_employee_id', flat=True)
        )
        if my_emp_ids:
            other_committee_ids = [s.fk_committee_id for s in overlapping_sessions]
            busy_emps = set(
                DefenseCommitteeMember.objects.filter(
                    fk_committee_id__in=other_committee_ids,
                    fk_employee_id__in=my_emp_ids,
                    is_deleted=False,
                ).values_list('fk_employee_id', flat=True)
            )
            if busy_emps:
                names_map = dict(
                    Employee.objects.filter(id__in=busy_emps, is_deleted=False).values_list('id', 'name_ar')
                )
                emp_names = [names_map.get(eid) or f'#{eid}' for eid in sorted(busy_emps)]
                raise ValidationException(
                    f'تعارض في جدول الممتحنين: عضو اللجنة ({", ".join(emp_names)}) مرتبط بجلسة مناقشة أخرى في نفس الوقت.'
                )

    @classmethod
    @transaction.atomic
    def schedule_session(
        cls,
        *,
        committee: DefenseCommittee,
        scheduled_date: date,
        start_time: time,
        end_time: time,
        location: str = '',
        online_link: str = '',
        actor_user=None,
        request=None,
    ) -> DefenseSession:
        committee = DefenseCommittee.objects.select_for_update().select_related('fk_team').get(pk=committee.pk)
        team = committee.fk_team
        cls._require_manager_scope(actor_user, team)

        cls.check_session_conflicts(
            committee=committee,
            scheduled_date=scheduled_date,
            start_time=start_time,
            end_time=end_time,
            location=location,
        )

        session = DefenseSession.objects.create(
            fk_committee=committee,
            fk_team=team,
            fk_branch_id=team.fk_branch_id,
            scheduled_date=scheduled_date,
            start_time=start_time,
            end_time=end_time,
            location=(location or '').strip(),
            online_link=(online_link or '').strip(),
            status=DefenseSessionStatusChoices.SCHEDULED,
        )

        AuditService.log(
            actor_user=actor_user,
            action='SCHEDULE_DEFENSE_SESSION',
            entity_type='DefenseSession',
            entity_id=session.id,
            new_values={
                'committee_id': committee.id,
                'team_id': team.id,
                'scheduled_date': str(scheduled_date),
                'start_time': str(start_time),
                'end_time': str(end_time),
                'location': session.location,
            },
            reason='جدولة جلسة مناقشة',
            branch_id=team.fk_branch_id,
            request=request,
        )

        recipients = NotificationService.get_team_member_user_ids(team)
        sup_uid = NotificationService.get_employee_user_id(team.fk_supervisor_employee_id)
        if sup_uid:
            recipients.append(sup_uid)
        for emp_id in committee.members.filter(fk_employee_id__isnull=False, is_deleted=False).values_list('fk_employee_id', flat=True):
            uid = NotificationService.get_employee_user_id(emp_id)
            if uid:
                recipients.append(uid)

        NotificationService.notify(
            recipients=recipients,
            title_ar='تم جدولة موعد المناقشة',
            title_en='Defense Session Scheduled',
            body_ar=f'تم جدولة جلسة مناقشة فريق #{team.id} بتاريخ {scheduled_date} الساعة {start_time.strftime("%H:%M")} ({session.location or "أونلاين"}).',
            body_en=f'Defense session for Team #{team.id} scheduled on {scheduled_date} at {start_time.strftime("%H:%M")}.',
            category=NotificationCategoryChoices.DEFENSE,
            severity=NotificationSeverityChoices.INFO,
            action_route='gpms-defense',
            entity_type='DefenseSession',
            entity_id=session.id,
        )
        return session

    @classmethod
    @transaction.atomic
    def record_minutes(
        cls,
        *,
        session: DefenseSession,
        minutes: str,
        status: Optional[int] = None,
        required_revisions: str = '',
        revisions_deadline: Optional[date] = None,
        actor_user=None,
        request=None,
    ) -> DefenseSession:
        session = DefenseSession.objects.select_for_update().select_related('fk_team', 'fk_committee').get(pk=session.pk)
        team = session.fk_team

        is_manager = GPMSAccessControl.has_any_role(actor_user, cls.MANAGER_ROLES)
        if is_manager:
            cls._require_manager_scope(actor_user, team)
        else:
            # يُسمح للمشرف المعين على الفريق بإضافة ملاحظات/محضر
            GPMSAccessControl.require_assigned_supervisor(actor_user, team)

        if not minutes or not str(minutes).strip():
            raise ValidationException('يجب كتابة محضر أو ملاحظات جلسة المناقشة.')

        session.minutes = str(minutes).strip()
        if is_manager:
            if status is not None and str(status).strip() != '':
                status_int = int(status)
                if status_int not in (
                    DefenseSessionStatusChoices.COMPLETED,
                    DefenseSessionStatusChoices.CONDITIONAL_REVISIONS,
                    DefenseSessionStatusChoices.SCHEDULED,
                    DefenseSessionStatusChoices.CANCELLED,
                ):
                    raise ValidationException('حالة جلسة المناقشة غير صالحة.')
                session.status = status_int
            elif session.status == DefenseSessionStatusChoices.SCHEDULED:
                session.status = (
                    DefenseSessionStatusChoices.CONDITIONAL_REVISIONS
                    if (required_revisions and str(required_revisions).strip())
                    else DefenseSessionStatusChoices.COMPLETED
                )
            if required_revisions is not None:
                session.required_revisions = str(required_revisions).strip()
            if revisions_deadline is not None:
                session.revisions_deadline = revisions_deadline

        session.save()

        AuditService.log(
            actor_user=actor_user,
            action='RECORD_DEFENSE_MINUTES',
            entity_type='DefenseSession',
            entity_id=session.id,
            new_values={'status': session.status, 'has_revisions': bool(session.required_revisions)},
            reason='توثيق محضر جلسة المناقشة',
            branch_id=session.fk_branch_id,
            request=request,
        )

        recipients = NotificationService.get_team_member_user_ids(team)
        sup_uid = NotificationService.get_employee_user_id(team.fk_supervisor_employee_id)
        if sup_uid:
            recipients.append(sup_uid)
        NotificationService.notify(
            recipients=recipients,
            title_ar='تم توثيق محضر جلسة المناقشة',
            title_en='Defense Minutes Recorded',
            body_ar=f'تم تسجيل محضر جلسة المناقشة لفريق #{team.id} ({session.get_status_display()}).',
            body_en=f'Defense session minutes recorded for Team #{team.id}.',
            category=NotificationCategoryChoices.DEFENSE,
            severity=(
                NotificationSeverityChoices.WARNING
                if session.status == DefenseSessionStatusChoices.CONDITIONAL_REVISIONS
                else NotificationSeverityChoices.SUCCESS
            ),
            action_route='gpms-defense',
            entity_type='DefenseSession',
            entity_id=session.id,
        )
        return session

    @classmethod
    @transaction.atomic
    def mark_revisions_verified(
        cls,
        *,
        session: DefenseSession,
        actor_user=None,
        request=None,
    ) -> DefenseSession:
        session = DefenseSession.objects.select_for_update().select_related('fk_team').get(pk=session.pk)
        team = session.fk_team
        if GPMSAccessControl.has_any_role(actor_user, cls.MANAGER_ROLES):
            cls._require_manager_scope(actor_user, team)
        else:
            GPMSAccessControl.require_assigned_supervisor(actor_user, team)

        session.revisions_verified = True
        if session.status == DefenseSessionStatusChoices.CONDITIONAL_REVISIONS:
            session.status = DefenseSessionStatusChoices.COMPLETED
        session.save(update_fields=['revisions_verified', 'status'])

        AuditService.log(
            actor_user=actor_user,
            action='VERIFY_DEFENSE_REVISIONS',
            entity_type='DefenseSession',
            entity_id=session.id,
            new_values={'revisions_verified': True, 'status': session.status},
            reason='التحقق من استيفاء تعديلات المناقشة المشروطة',
            branch_id=session.fk_branch_id,
            request=request,
        )

        NotificationService.notify(
            recipients=NotificationService.get_team_member_user_ids(team),
            title_ar='تم التحقق من تعديلات المناقشة',
            title_en='Defense Revisions Verified',
            body_ar=f'تم التحقق من استيفاء جميع تعديلات المناقشة لفريق #{team.id} بنجاح.',
            body_en=f'Defense revisions for Team #{team.id} have been verified.',
            category=NotificationCategoryChoices.DEFENSE,
            severity=NotificationSeverityChoices.SUCCESS,
            action_route='gpms-defense',
            entity_type='DefenseSession',
            entity_id=session.id,
        )
        return session

    @classmethod
    @transaction.atomic
    def postpone_session(
        cls,
        *,
        session: DefenseSession,
        scheduled_date: date,
        start_time: time,
        end_time: time,
        location: Optional[str] = None,
        online_link: Optional[str] = None,
        reason: str = '',
        actor_user=None,
        request=None,
    ) -> DefenseSession:
        session = DefenseSession.objects.select_for_update().select_related('fk_team', 'fk_committee').get(pk=session.pk)
        cls._require_manager_scope(actor_user, session.fk_team)

        if session.status == DefenseSessionStatusChoices.COMPLETED:
            raise ValidationException('لا يمكن تأجيل جلسة مناقشة مكتملة بالفعل.')

        new_loc = session.location if location is None else (location or '').strip()
        cls.check_session_conflicts(
            committee=session.fk_committee,
            scheduled_date=scheduled_date,
            start_time=start_time,
            end_time=end_time,
            location=new_loc,
            exclude_session_id=session.pk,
        )

        session.scheduled_date = scheduled_date
        session.start_time = start_time
        session.end_time = end_time
        session.location = new_loc
        if online_link is not None:
            session.online_link = (online_link or '').strip()
        session.status = DefenseSessionStatusChoices.POSTPONED
        if reason and str(reason).strip():
            prefix = f"[تأجيل الجلسة]: {str(reason).strip()}"
            session.minutes = f"{session.minutes}\n{prefix}".strip() if session.minutes else prefix
        session.save()

        AuditService.log(
            actor_user=actor_user,
            action='POSTPONE_DEFENSE_SESSION',
            entity_type='DefenseSession',
            entity_id=session.id,
            new_values={
                'scheduled_date': str(scheduled_date),
                'start_time': str(start_time),
                'end_time': str(end_time),
                'location': session.location,
                'status': session.status,
            },
            reason=reason or 'تأجيل وإعادة جدولة جلسة المناقشة',
            branch_id=session.fk_branch_id,
            request=request,
        )

        recipients = NotificationService.get_team_member_user_ids(session.fk_team)
        sup_uid = NotificationService.get_employee_user_id(session.fk_team.fk_supervisor_employee_id)
        if sup_uid:
            recipients.append(sup_uid)
        NotificationService.notify(
            recipients=recipients,
            title_ar='تم تأجيل موعد جلسة المناقشة',
            title_en='Defense Session Postponed',
            body_ar=f'تم تأجيل جلسة مناقشة فريق #{session.fk_team_id} إلى {scheduled_date} الساعة {start_time.strftime("%H:%M")}.',
            body_en=f'Defense session for Team #{session.fk_team_id} postponed to {scheduled_date} at {start_time.strftime("%H:%M")}.',
            category=NotificationCategoryChoices.DEFENSE,
            severity=NotificationSeverityChoices.WARNING,
            action_route='gpms-defense',
            entity_type='DefenseSession',
            entity_id=session.id,
        )
        return session
