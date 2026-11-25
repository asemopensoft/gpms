"""gpms/serializers/proposals.py"""
from rest_framework import serializers
from .base import GPMSBaseSerializer
from gpms.models import (
    StudentSuggestion,
    StudentProposal,
    ProposalVersion,
    ProposalReview,
    ProposalChairDecision,
)
from gpms.services import UMSIntegrationBridge


def _cached_student(serializer, student_id):
    if not student_id:
        return None
    cache = serializer.context.setdefault('_students_dto_cache', {})
    if student_id not in cache:
        cache[student_id] = UMSIntegrationBridge.get_student_by_id(student_id)
    return cache.get(student_id)


def _cached_employee(serializer, employee_id):
    if not employee_id:
        return None
    cache = serializer.context.setdefault('_employees_dto_cache', {})
    if employee_id not in cache:
        cache[employee_id] = UMSIntegrationBridge.get_employee_by_id(employee_id)
    return cache.get(employee_id)


def _cached_sections_map(serializer):
    if '_sections_map_cache' not in serializer.context:
        serializer.context['_sections_map_cache'] = UMSIntegrationBridge.get_sections_map()
    return serializer.context['_sections_map_cache']


def _cached_specs_map(serializer):
    if '_specs_map_cache' not in serializer.context:
        serializer.context['_specs_map_cache'] = UMSIntegrationBridge.get_specializations_map()
    return serializer.context['_specs_map_cache']


class StudentSuggestionSerializer(GPMSBaseSerializer):
    output_type_name = serializers.CharField(source='fk_output_type.name_ar', read_only=True, default='')
    output_type_name_en = serializers.CharField(source='fk_output_type.name_en', read_only=True, default='')
    track_name = serializers.CharField(source='fk_track.name_ar', read_only=True, default='')
    track_name_en = serializers.CharField(source='fk_track.name_en', read_only=True, default='')
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    student_name = serializers.SerializerMethodField(read_only=True)
    academic_no = serializers.SerializerMethodField(read_only=True)
    specialization_name = serializers.SerializerMethodField(read_only=True)
    approved_project_number = serializers.CharField(source='fk_approved_project.number', read_only=True, default='')
    reviewer_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = StudentSuggestion
        fields = '__all__'
        read_only_fields = [
            'status',
            'fk_approved_project',
            'fk_reviewer',
            'admin_feedback',
            'reviewed_at',
        ]
        extra_kwargs = {
            'fk_student_id': {'required': False},
            'fk_student_batch_id': {'required': False},
            'fk_specialization_id': {'required': False},
        }

    def get_student_name(self, obj):
        dto = _cached_student(self, getattr(obj, 'fk_student_id', None))
        return dto.full_name_ar if dto else f"طالب #{obj.fk_student_id}"

    def get_academic_no(self, obj):
        dto = _cached_student(self, getattr(obj, 'fk_student_id', None))
        return dto.academic_no if dto else str(getattr(obj, 'fk_student_id', ''))

    def get_specialization_name(self, obj):
        spec_id = getattr(obj, 'fk_specialization_id', None)
        if spec_id:
            return _cached_specs_map(self).get(spec_id, {}).get('name_ar', '')
        return ''

    def get_reviewer_name(self, obj):
        if obj.fk_reviewer:
            return UMSIntegrationBridge.format_user_name(obj.fk_reviewer)
        return ''


class ProposalReviewSerializer(GPMSBaseSerializer):
    decision_label = serializers.CharField(source='get_decision_display', read_only=True)
    reviewer_name = serializers.SerializerMethodField(read_only=True)
    criteria_set_name = serializers.CharField(source='fk_criteria_set.name_ar', read_only=True, default='')

    class Meta:
        model = ProposalReview
        fields = '__all__'
        read_only_fields = [
            'fk_version',
            'fk_reviewer_employee_id',
            'decision',
            'score',
            'criterion_scores',
            'review_notes',
            'reviewed_at',
        ]

    def get_reviewer_name(self, obj):
        emp = _cached_employee(self, getattr(obj, 'fk_reviewer_employee_id', None))
        return emp.full_name_ar if emp else f"المشرف الأكاديمي (#{obj.fk_reviewer_employee_id})"


class ProposalChairDecisionSerializer(GPMSBaseSerializer):
    decision_label = serializers.CharField(source='get_decision_display', read_only=True)
    actor_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ProposalChairDecision
        fields = '__all__'
        read_only_fields = [
            'fk_proposal',
            'fk_version',
            'fk_actor',
            'decision',
            'reason',
            'decided_at',
        ]

    def get_actor_name(self, obj):
        if obj.fk_actor:
            return UMSIntegrationBridge.format_user_name(obj.fk_actor)
        return 'رئيس القسم'


class ProposalVersionSerializer(GPMSBaseSerializer):
    proposal_title = serializers.CharField(source='fk_proposal.title', read_only=True, default='')
    submitted_by_name = serializers.SerializerMethodField(read_only=True)
    reviews = ProposalReviewSerializer(many=True, read_only=True)
    chair_decisions = ProposalChairDecisionSerializer(many=True, read_only=True)

    class Meta:
        model = ProposalVersion
        fields = '__all__'
        read_only_fields = [
            'version_number',
            'fk_submitted_by_id',
            'team_snapshot',
            'submitted_at',
        ]

    def get_submitted_by_name(self, obj):
        dto = _cached_student(self, getattr(obj, 'fk_submitted_by_id', None))
        return dto.full_name_ar if dto else f"ممثل الفريق (#{obj.fk_submitted_by_id})"


class StudentProposalSerializer(GPMSBaseSerializer):
    project_title = serializers.CharField(source='fk_team.fk_project.title', read_only=True, default='')
    project_number = serializers.CharField(source='fk_team.fk_project.number', read_only=True, default='')
    team_status = serializers.IntegerField(source='fk_team.status', read_only=True)
    team_status_label = serializers.CharField(source='fk_team.get_status_display', read_only=True, default='')
    supervisor_employee_id = serializers.IntegerField(source='fk_team.fk_supervisor_employee_id', read_only=True)
    supervisor_name = serializers.SerializerMethodField(read_only=True)
    section_id = serializers.IntegerField(source='fk_team.fk_section_id', read_only=True)
    section_name = serializers.SerializerMethodField(read_only=True)
    team_label = serializers.SerializerMethodField(read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    versions = ProposalVersionSerializer(many=True, read_only=True)
    chair_decisions = ProposalChairDecisionSerializer(many=True, read_only=True)

    class Meta:
        model = StudentProposal
        fields = '__all__'
        read_only_fields = [
            'status',
            'current_version',
        ]

    def get_team_label(self, obj):
        if hasattr(obj, 'fk_team') and obj.fk_team:
            proj_title = getattr(obj.fk_team.fk_project, 'title', '')
            return f"فريق #{obj.fk_team.id} - {proj_title}" if proj_title else f"فريق #{obj.fk_team.id}"
        return "فريق غير محدد"

    def get_supervisor_name(self, obj):
        sup_id = getattr(getattr(obj, 'fk_team', None), 'fk_supervisor_employee_id', None)
        if sup_id:
            emp = _cached_employee(self, sup_id)
            return emp.full_name_ar if emp else f"د. المشرف (#{sup_id})"
        return "بانتظار التعيين"

    def get_section_name(self, obj):
        sec_id = getattr(getattr(obj, 'fk_team', None), 'fk_section_id', None)
        if sec_id:
            return _cached_sections_map(self).get(sec_id, {}).get('name_ar', f'القسم #{sec_id}')
        return 'بانتظار تحديد القسم'
