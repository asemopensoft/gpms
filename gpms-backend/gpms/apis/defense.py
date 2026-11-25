"""
gpms/apis/defense.py
APIs للجان المناقشة وجدولة الجلسات وتوثيق المحاضر (P2)
"""
from datetime import date, time
from django.db.models import Q
from rest_framework.decorators import action
from OpenSoftCoreV41.utils.helpers.exceptions import handle_exceptions
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.choices import GPMSRoleChoices
from gpms.permissions import GPMSAccessControl
from gpms.models import DefenseCommittee, DefenseCommitteeMember, DefenseSession
from gpms.serializers import (
    DefenseCommitteeSerializer,
    DefenseCommitteeMemberSerializer,
    DefenseSessionSerializer,
)
from gpms.services import DefenseService, UMSIntegrationBridge


def _parse_date(val, label='التاريخ'):
    if isinstance(val, date):
        return val
    if not val:
        return None
    try:
        return date.fromisoformat(str(val).strip()[:10])
    except ValueError:
        raise ValidationException(f'تنسيق {label} غير صالح (المتوقع YYYY-MM-DD).')


def _parse_time(val, label='الوقت'):
    if isinstance(val, time):
        return val
    if not val:
        return None
    try:
        raw = str(val).strip()
        if len(raw) == 5:
            raw = f'{raw}:00'
        return time.fromisoformat(raw[:8])
    except ValueError:
        raise ValidationException(f'تنسيق {label} غير صالح (المتوقع HH:MM).')


class DefenseCommitteeMVS(GPMSScopedMVS):
    queryset = DefenseCommittee.objects.filter(
        is_deleted=False
    ).select_related('fk_team__fk_project', 'fk_branch', 'fk_created_by').prefetch_related('members')
    serializer_class = DefenseCommitteeSerializer
    branch_lookup_field = 'fk_branch_id'

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if GPMSAccessControl.is_privileged_user(user):
            return qs

        if GPMSAccessControl.is_student_user(user):
            s_dto = UMSIntegrationBridge.get_student_by_user(user)
            if not s_dto:
                return qs.none()
            return qs.filter(
                fk_team__members__fk_student_id=s_dto.student_id,
                fk_team__members__is_deleted=False,
            ).distinct()

        if GPMSAccessControl.is_supervisor_user(user):
            emp = UMSIntegrationBridge.get_employee_by_user(user)
            if not emp:
                return qs.none()
            return qs.filter(
                Q(fk_team__fk_supervisor_employee_id=emp.employee_id)
                | Q(members__fk_employee_id=emp.employee_id, members__is_deleted=False)
            ).distinct()

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed = GPMSAccessControl.get_chair_section_ids(user)
            if not headed:
                return qs.none()
            return qs.filter(fk_team__fk_section_id__in=headed).distinct()

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            return qs

        return qs.none()

    def perform_create(self, serializer):
        team = serializer.validated_data.get('fk_team')
        name = serializer.validated_data.get('name', '')
        notes = serializer.validated_data.get('notes', '')
        instance = DefenseService.create_committee(
            team=team,
            name=name,
            notes=notes,
            actor_user=self.request.user,
            request=self.request,
        )
        serializer.instance = instance
        return instance

    def perform_update(self, serializer):
        DefenseService._require_manager_scope(self.request.user, serializer.instance.fk_team)
        return super().perform_update(serializer)

    def validate_destroy(self, instance):
        DefenseService._require_manager_scope(self.request.user, instance.fk_team)

    @action(detail=True, methods=['post'], url_path='add-member')
    @handle_exceptions
    def add_member(self, request, pk=None):
        committee = self.get_object()
        role = request.data.get('role')
        if role in (None, ''):
            raise ValidationException('يجب تحديد دور عضو اللجنة.')
        member = DefenseService.add_member(
            committee=committee,
            role=int(role),
            fk_employee_id=request.data.get('fk_employee_id'),
            external_name=request.data.get('external_name', ''),
            external_affiliation=request.data.get('external_affiliation', ''),
            notes=request.data.get('notes', ''),
            actor_user=request.user,
            request=request,
        )
        committee.refresh_from_db()
        return ResponseHandler.success(
            data={
                'member': DefenseCommitteeMemberSerializer(member, context={'request': request}).data,
                'committee': DefenseCommitteeSerializer(committee, context={'request': request}).data,
            },
            message='تمت إضافة عضو لجنة المناقشة بنجاح',
        )

    @action(detail=True, methods=['post', 'delete'], url_path='remove-member')
    @handle_exceptions
    def remove_member(self, request, pk=None):
        committee = self.get_object()
        member_id = request.data.get('member_id') or request.query_params.get('member_id')
        if not member_id:
            raise ValidationException('يجب تحديد معرف عضو اللجنة المراد إزالته (member_id).')
        committee = DefenseService.remove_member(
            committee=committee,
            member_id=int(member_id),
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=DefenseCommitteeSerializer(committee, context={'request': request}).data,
            message='تمت إزالة عضو لجنة المناقشة بنجاح',
        )

    @action(detail=True, methods=['post', 'patch'], url_path='confirm')
    @handle_exceptions
    def confirm(self, request, pk=None):
        committee = self.get_object()
        committee = DefenseService.confirm_committee(
            committee=committee,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=DefenseCommitteeSerializer(committee, context={'request': request}).data,
            message='تم اعتماد تشكيل لجنة المناقشة بنجاح',
        )


class DefenseSessionMVS(GPMSScopedMVS):
    queryset = DefenseSession.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_committee', 'fk_team__fk_project', 'fk_branch'
    ).prefetch_related('fk_committee__members')
    serializer_class = DefenseSessionSerializer
    branch_lookup_field = 'fk_branch_id'

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if GPMSAccessControl.is_privileged_user(user):
            return qs

        if GPMSAccessControl.is_student_user(user):
            s_dto = UMSIntegrationBridge.get_student_by_user(user)
            if not s_dto:
                return qs.none()
            return qs.filter(
                fk_team__members__fk_student_id=s_dto.student_id,
                fk_team__members__is_deleted=False,
            ).distinct()

        if GPMSAccessControl.is_supervisor_user(user):
            emp = UMSIntegrationBridge.get_employee_by_user(user)
            if not emp:
                return qs.none()
            return qs.filter(
                Q(fk_team__fk_supervisor_employee_id=emp.employee_id)
                | Q(fk_committee__members__fk_employee_id=emp.employee_id, fk_committee__members__is_deleted=False)
            ).distinct()

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed = GPMSAccessControl.get_chair_section_ids(user)
            if not headed:
                return qs.none()
            return qs.filter(fk_team__fk_section_id__in=headed).distinct()

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            return qs

        return qs.none()

    def perform_create(self, serializer):
        committee = serializer.validated_data.get('fk_committee')
        if not committee:
            raise ValidationException('يجب تحديد لجنة المناقشة لجدولة الجلسة.')
        instance = DefenseService.schedule_session(
            committee=committee,
            scheduled_date=serializer.validated_data.get('scheduled_date'),
            start_time=serializer.validated_data.get('start_time'),
            end_time=serializer.validated_data.get('end_time'),
            location=serializer.validated_data.get('location', ''),
            online_link=serializer.validated_data.get('online_link', ''),
            actor_user=self.request.user,
            request=self.request,
        )
        serializer.instance = instance
        return instance

    def perform_update(self, serializer):
        session = serializer.instance
        DefenseService._require_manager_scope(self.request.user, session.fk_team)
        scheduled_date = serializer.validated_data.get('scheduled_date', session.scheduled_date)
        start_time = serializer.validated_data.get('start_time', session.start_time)
        end_time = serializer.validated_data.get('end_time', session.end_time)
        location = serializer.validated_data.get('location', session.location)
        committee = serializer.validated_data.get('fk_committee', session.fk_committee)
        DefenseService.check_session_conflicts(
            committee=committee,
            scheduled_date=scheduled_date,
            start_time=start_time,
            end_time=end_time,
            location=location,
            exclude_session_id=session.pk,
        )
        return super().perform_update(serializer)

    def validate_destroy(self, instance):
        DefenseService._require_manager_scope(self.request.user, instance.fk_team)

    @action(detail=True, methods=['post', 'patch'], url_path='record-minutes')
    @handle_exceptions
    def record_minutes(self, request, pk=None):
        session = self.get_object()
        deadline = _parse_date(request.data.get('revisions_deadline'), 'آخر موعد للتعديلات')
        session = DefenseService.record_minutes(
            session=session,
            minutes=request.data.get('minutes', ''),
            status=request.data.get('status'),
            required_revisions=request.data.get('required_revisions', ''),
            revisions_deadline=deadline,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=DefenseSessionSerializer(session, context={'request': request}).data,
            message='تم توثيق محضر جلسة المناقشة بنجاح',
        )

    @action(detail=True, methods=['post', 'patch'], url_path='mark-revisions-verified')
    @handle_exceptions
    def mark_revisions_verified(self, request, pk=None):
        session = self.get_object()
        session = DefenseService.mark_revisions_verified(
            session=session,
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=DefenseSessionSerializer(session, context={'request': request}).data,
            message='تم تأكيد استيفاء تعديلات المناقشة بنجاح',
        )

    @action(detail=True, methods=['post', 'patch'], url_path='postpone')
    @handle_exceptions
    def postpone(self, request, pk=None):
        session = self.get_object()
        new_date = _parse_date(request.data.get('scheduled_date'), 'تاريخ المناقشة الجديد')
        new_start = _parse_time(request.data.get('start_time'), 'وقت البداية الجديد')
        new_end = _parse_time(request.data.get('end_time'), 'وقت النهاية الجديد')
        session = DefenseService.postpone_session(
            session=session,
            scheduled_date=new_date,
            start_time=new_start,
            end_time=new_end,
            location=request.data.get('location') if 'location' in request.data else None,
            online_link=request.data.get('online_link') if 'online_link' in request.data else None,
            reason=request.data.get('reason', ''),
            actor_user=request.user,
            request=request,
        )
        return ResponseHandler.success(
            data=DefenseSessionSerializer(session, context={'request': request}).data,
            message='تم تأجيل وإعادة جدولة جلسة المناقشة بنجاح',
        )
