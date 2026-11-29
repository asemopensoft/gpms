"""
gpms/apis/supervision.py
APIs لاجتماعات الإشراف الدوري وحضور الطلاب وتنبيهات التعثر (P2)
"""
from .base import GPMSScopedMVS
from gpms.choices import GPMSRoleChoices
from gpms.permissions import GPMSAccessControl
from gpms.models import SupervisionMeeting
from gpms.serializers import SupervisionMeetingSerializer
from gpms.services import SupervisionService


class SupervisionMeetingMVS(GPMSScopedMVS):
    queryset = SupervisionMeeting.objects.filter(
        is_deleted=False
    ).select_related(
        'fk_team__fk_project', 'fk_branch', 'fk_created_by', 'fk_supervisor_employee'
    ).prefetch_related('attendances__fk_student', 'attendances__fk_team_member__fk_student_batch')
    serializer_class = SupervisionMeetingSerializer
    branch_lookup_field = 'fk_branch_id'

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()

        if GPMSAccessControl.is_privileged_user(user):
            return qs

        if GPMSAccessControl.is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            if not student:
                return qs.none()
            return qs.filter(
                fk_team__members__fk_student_id=student.id,
                fk_team__members__is_deleted=False,
            ).distinct()

        if GPMSAccessControl.is_supervisor_user(user):
            emp = GPMSAccessControl.get_employee_for_user(user)
            if not emp:
                return qs.none()
            return qs.filter(fk_team__fk_supervisor_employee_id=emp.id).distinct()

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed = GPMSAccessControl.get_chair_section_ids(user)
            if not headed:
                return qs.none()
            return qs.filter(fk_team__fk_section_id__in=headed).distinct()

        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            return qs

        return qs.none()

    def _extract_attendances(self, serializer):
        raw = serializer.validated_data.pop('attendances_input', None)
        if raw is None and isinstance(self.request.data, dict) and 'attendances' in self.request.data:
            raw = self.request.data.get('attendances')
        return raw

    def perform_create(self, serializer):
        attendances = self._extract_attendances(serializer)
        vd = serializer.validated_data
        meeting = SupervisionService.create_meeting(
            team=vd.get('fk_team'),
            meeting_date=vd.get('meeting_date'),
            topic=vd.get('topic', ''),
            minutes=vd.get('minutes', ''),
            action_items=vd.get('action_items', ''),
            is_at_risk=bool(vd.get('is_at_risk', False)),
            at_risk_reason=vd.get('at_risk_reason', ''),
            meeting_number=vd.get('meeting_number'),
            attendances=attendances,
            actor_user=self.request.user,
            request=self.request,
        )
        serializer.instance = meeting
        return meeting

    def perform_update(self, serializer):
        attendances = self._extract_attendances(serializer)
        meeting = SupervisionService.update_meeting(
            meeting=serializer.instance,
            validated_data=serializer.validated_data,
            attendances=attendances,
            actor_user=self.request.user,
            request=self.request,
        )
        serializer.instance = meeting
        return meeting

    def validate_destroy(self, instance):
        SupervisionService._require_meeting_manage_access(self.request.user, instance.fk_team)
