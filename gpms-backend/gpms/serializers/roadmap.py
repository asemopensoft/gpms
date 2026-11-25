"""gpms/serializers/roadmap.py"""
from rest_framework import serializers
from .base import GPMSBaseSerializer
from gpms.models import (
    RoadmapTemplate,
    MasterRoadmapPhase,
    YearlyRoadmap,
    YearlyRoadmapPhase,
    TeamProgressUpdate,
    SharedService,
)
from gpms.services import UMSIntegrationBridge


class MasterRoadmapPhaseSerializer(GPMSBaseSerializer):
    class Meta:
        model = MasterRoadmapPhase
        fields = '__all__'


class RoadmapTemplateSerializer(GPMSBaseSerializer):
    output_type_name = serializers.CharField(source='fk_output_type.name_ar', read_only=True, default='')
    track_name = serializers.CharField(source='fk_track.name_ar', read_only=True, default='')
    phases = MasterRoadmapPhaseSerializer(many=True, read_only=True)

    class Meta:
        model = RoadmapTemplate
        fields = '__all__'


class YearlyRoadmapPhaseSerializer(GPMSBaseSerializer):
    class Meta:
        model = YearlyRoadmapPhase
        fields = '__all__'

    def validate(self, data):
        start_date = data.get('start_date', getattr(self.instance, 'start_date', None))
        end_date = data.get('end_date', getattr(self.instance, 'end_date', None))
        if start_date and end_date and start_date > end_date:
            raise serializers.ValidationError({
                'end_date': 'تاريخ انتهاء المرحلة يجب أن يكون بعد أو مساوياً لتاريخ البدء.'
            })
        return data


class YearlyRoadmapSerializer(GPMSBaseSerializer):
    template_name = serializers.CharField(source='fk_template.title_ar', read_only=True, default='')
    branch_name = serializers.CharField(source='fk_branch.name_ar', read_only=True, default='جميع الجامعات')
    academic_year_name = serializers.SerializerMethodField(read_only=True)
    phases = YearlyRoadmapPhaseSerializer(many=True, read_only=True)

    class Meta:
        model = YearlyRoadmap
        fields = '__all__'

    def get_academic_year_name(self, obj):
        return UMSIntegrationBridge.get_academic_year_label(obj.fk_academic_year_id)


class TeamProgressUpdateSerializer(GPMSBaseSerializer):
    phase_title = serializers.CharField(source='fk_yearly_roadmap_phase.title_ar', read_only=True, default='')
    phase_label = serializers.CharField(source='fk_yearly_roadmap_phase.phase_label', read_only=True, default='')
    project_title = serializers.CharField(source='fk_team.fk_project.title', read_only=True, default='')
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    deliverable_type_label = serializers.CharField(source='get_deliverable_type_display', read_only=True)
    submitted_by_name = serializers.SerializerMethodField(read_only=True)
    reviewed_by_name = serializers.SerializerMethodField(read_only=True)
    is_late = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TeamProgressUpdate
        fields = '__all__'
        read_only_fields = [
            'status',
            'supervisor_feedback',
            'fk_reviewed_by_employee_id',
            'reviewed_at',
        ]
        extra_kwargs = {
            'fk_submitted_by_student_id': {'required': False},
        }

    def get_is_late(self, obj):
        phase = getattr(obj, 'fk_yearly_roadmap_phase', None)
        end_date = getattr(phase, 'end_date', None) if phase else None
        created_at = getattr(obj, 'created_at', None)
        if not end_date or not created_at:
            return False
        submitted_date = created_at.date() if hasattr(created_at, 'date') else created_at
        return submitted_date > end_date

    def get_submitted_by_name(self, obj):
        dto = UMSIntegrationBridge.get_student_by_id(getattr(obj, 'fk_submitted_by_student_id', None))
        return dto.full_name_ar if dto else f"ممثل الفريق (#{obj.fk_submitted_by_student_id})"

    def get_reviewed_by_name(self, obj):
        if obj.fk_reviewed_by_employee_id:
            emp = UMSIntegrationBridge.get_employee_by_id(obj.fk_reviewed_by_employee_id)
            return emp.full_name_ar if emp else f"د. المشرف (#{obj.fk_reviewed_by_employee_id})"
        return ''


class SharedServiceSerializer(GPMSBaseSerializer):
    class Meta:
        model = SharedService
        fields = '__all__'
