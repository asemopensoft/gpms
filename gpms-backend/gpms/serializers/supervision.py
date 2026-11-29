"""gpms/serializers/supervision.py"""
from rest_framework import serializers
from .base import GPMSBaseSerializer, format_user_name
from gpms.models import SupervisionMeeting, MeetingAttendance


class MeetingAttendanceSerializer(GPMSBaseSerializer):
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    student_name = serializers.SerializerMethodField(read_only=True)
    academic_no = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = MeetingAttendance
        fields = '__all__'
        extra_kwargs = {
            'fk_meeting': {'required': False},
            'fk_student': {'required': False},
        }

    def get_student_name(self, obj):
        if obj.fk_student_id and getattr(obj, 'fk_student', None):
            return obj.fk_student.full_name_ar
        return f"طالب #{obj.fk_student_id}"

    def get_academic_no(self, obj):
        member = getattr(obj, 'fk_team_member', None)
        sb = getattr(member, 'fk_student_batch', None) if member else None
        if sb and sb.academic_no:
            return sb.academic_no
        stu = getattr(obj, 'fk_student', None)
        if stu and stu.academice_no:
            return stu.academice_no
        return str(obj.fk_student_id)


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
            'fk_supervisor_employee': {'required': False},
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
        if obj.fk_supervisor_employee_id and getattr(obj, 'fk_supervisor_employee', None):
            return obj.fk_supervisor_employee.name_ar
        return ''

    def get_created_by_name(self, obj):
        return format_user_name(obj.fk_created_by) if obj.fk_created_by else ''
