"""gpms/serializers/proposals.py"""
from rest_framework import serializers
from .base import GPMSBaseSerializer, format_user_name
from gpms.models import (
    StudentSuggestion,
    StudentProposal,
    ProposalVersion,
    ProposalReview,
    ProposalChairDecision,
)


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
            'fk_student': {'required': False},
            'fk_student_batch': {'required': False},
            'fk_specialization': {'required': False},
        }

    def get_student_name(self, obj):
        stu = getattr(obj, 'fk_student', None)
        return stu.full_name_ar if stu and stu.full_name_ar else f"طالب #{obj.fk_student_id}"

    def get_academic_no(self, obj):
        sb = getattr(obj, 'fk_student_batch', None)
        if sb and sb.academic_no:
            return sb.academic_no
        stu = getattr(obj, 'fk_student', None)
        if stu and stu.academice_no:
            return stu.academice_no
        return str(getattr(obj, 'fk_student_id', ''))

    def get_specialization_name(self, obj):
        if obj.fk_specialization_id and getattr(obj, 'fk_specialization', None):
            return obj.fk_specialization.name_ar
        return ''

    def get_reviewer_name(self, obj):
        return format_user_name(obj.fk_reviewer) if obj.fk_reviewer else ''


class ProposalReviewSerializer(GPMSBaseSerializer):
    decision_label = serializers.CharField(source='get_decision_display', read_only=True)
    reviewer_name = serializers.SerializerMethodField(read_only=True)
    criteria_set_name = serializers.CharField(source='fk_criteria_set.name_ar', read_only=True, default='')

    class Meta:
        model = ProposalReview
        fields = '__all__'
        read_only_fields = [
            'fk_version',
            'fk_reviewer_employee',
            'decision',
            'score',
            'criterion_scores',
            'review_notes',
            'reviewed_at',
        ]

    def get_reviewer_name(self, obj):
        if obj.fk_reviewer_employee_id and getattr(obj, 'fk_reviewer_employee', None):
            return obj.fk_reviewer_employee.name_ar
        return f"المشرف الأكاديمي (#{obj.fk_reviewer_employee_id})"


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
        return format_user_name(obj.fk_actor) if obj.fk_actor else 'رئيس القسم'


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
            'fk_submitted_by',
            'team_snapshot',
            'submitted_at',
        ]

    def get_submitted_by_name(self, obj):
        stu = getattr(obj, 'fk_submitted_by', None)
        return stu.full_name_ar if stu and stu.full_name_ar else f"ممثل الفريق (#{obj.fk_submitted_by_id})"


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
        team = getattr(obj, 'fk_team', None)
        emp = getattr(team, 'fk_supervisor_employee', None) if team else None
        if emp and emp.name_ar:
            return emp.name_ar
        return "بانتظار التعيين"

    def get_section_name(self, obj):
        team = getattr(obj, 'fk_team', None)
        sec = getattr(team, 'fk_section', None) if team else None
        if sec and sec.name_ar:
            return sec.name_ar
        return 'بانتظار تحديد القسم'
