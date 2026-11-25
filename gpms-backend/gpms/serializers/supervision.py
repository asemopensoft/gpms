"""gpms/serializers/supervision.py"""
from rest_framework import serializers
from .base import GPMSBaseSerializer
from gpms.models import SupervisionMeeting, MeetingAttendance
from gpms.services import UMSIntegrationBridge


class MeetingAttendanceSerializer(GPMSBaseSerializer):
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    student_name = serializers.SerializerMethodField(read_only=True)
    academic_no = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = MeetingAttendance
        fields = '__all__'
        extra_kwargs = {
            'fk_meeting': {'required': False},
            'fk_student_id': {'required': False},
        }

    def get_student_name(self, obj):
        dto = UMSIntegrationBridge.get_student_by_id(obj.fk_student_id)
        return dto.full_name_ar if dto else f"طالب #{obj.fk_student_id}"

    def get_academic_no(self, obj):
        dto = UMSIntegrationBridge.get_student_by_id(obj.fk_student_id)
        return dto.academic_no if dto else str(obj.fk_student_id)


class SupervisionMeetingSerializer(GPMSBaseSerializer):
    attendances = serializers.SerializerMethodField(read_only=True)
    attendances_input = serializers.ListField(
        child=serializers.DictField(),
        write_only=True,
        required=False,
    )
    project_title = serializers.CharField(source='fk_team.fk_project.title', read_only=True, default='')
    branch_name = serializers.CharField(source='fk_branch.name_ar', read_only=True, default='')
    team_label = serializers.SerializerMethodField(read_only=True)
    supervisor_name = serializers.SerializerMethodField(read_only=True)
    created_by_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = SupervisionMeeting
        fields = '__all__'
        read_only_fields = ['fk_created_by']
        extra_kwargs = {
            'fk_branch': {'required': False},
            'fk_supervisor_employee_id': {'required': False},
            'meeting_number': {'required': False},
        }

    def get_attendances(self, obj):
        rows = [a for a in obj.attendances.all() if not a.is_deleted]
        return MeetingAttendanceSerializer(rows, many=True, context=self.context).data

    def get_team_label(self, obj):
        team = getattr(obj, 'fk_team', None)
        if team:
            title = getattr(getattr(team, 'fk_project', None), 'title', '')
            return f"فريق #{team.id} - {title}" if title else f"فريق #{team.id}"
        return ''

    def get_supervisor_name(self, obj):
        if obj.fk_supervisor_employee_id:
            dto = UMSIntegrationBridge.get_employee_by_id(obj.fk_supervisor_employee_id)
            return dto.full_name_ar if dto else f"مشرف #{obj.fk_supervisor_employee_id}"
        return ''

    def get_created_by_name(self, obj):
        if obj.fk_created_by:
            return UMSIntegrationBridge.format_user_name(obj.fk_created_by)
        return ''
