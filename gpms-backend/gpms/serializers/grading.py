"""gpms/serializers/grading.py"""
from decimal import Decimal
from rest_framework import serializers
from .base import GPMSBaseSerializer, format_user_name
from gpms.models import GradeScheme, TeamGradeRecord, StudentIndividualGrade
from gpms.services import GradingService


class GradeSchemeSerializer(GPMSBaseSerializer):
    branch_name = serializers.CharField(source='fk_branch.name_ar', read_only=True, default='عام (جميع الجامعات)')
    output_type_name = serializers.CharField(source='fk_output_type.name_ar', read_only=True, default='جميع أنواع المخرجات')
    total_weight = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = GradeScheme
        fields = '__all__'

    def get_total_weight(self, obj):
        return (obj.supervisor_weight or Decimal('0')) + (obj.midterm_weight or Decimal('0')) + (obj.defense_weight or Decimal('0'))

    def validate(self, attrs):
        sup = attrs.get('supervisor_weight', getattr(self.instance, 'supervisor_weight', Decimal('30.00')))
        mid = attrs.get('midterm_weight', getattr(self.instance, 'midterm_weight', Decimal('20.00')))
        dfn = attrs.get('defense_weight', getattr(self.instance, 'defense_weight', Decimal('50.00')))
        GradingService.validate_scheme_weights(sup, mid, dfn)
        return attrs


class StudentIndividualGradeSerializer(GPMSBaseSerializer):
    student_name = serializers.SerializerMethodField(read_only=True)
    academic_no = serializers.SerializerMethodField(read_only=True)
    team_id = serializers.IntegerField(source='fk_team_grade.fk_team_id', read_only=True)
    project_title = serializers.CharField(source='fk_team_grade.fk_team.fk_project.title', read_only=True, default='')
    team_grade_status = serializers.IntegerField(source='fk_team_grade.status', read_only=True)
    team_grade_status_label = serializers.CharField(source='fk_team_grade.get_status_display', read_only=True)
    scheme_name = serializers.CharField(source='fk_team_grade.fk_scheme.name_ar', read_only=True, default='')
    is_representative = serializers.BooleanField(source='fk_team_member.is_representative', read_only=True)

    class Meta:
        model = StudentIndividualGrade
        fields = '__all__'
        read_only_fields = ['final_score', 'letter_grade', 'is_passed']

    def get_student_name(self, obj):
        stu = getattr(obj, 'fk_student', None)
        return stu.full_name_ar if stu and stu.full_name_ar else f"طالب #{obj.fk_student_id}"

    def get_academic_no(self, obj):
        member = getattr(obj, 'fk_team_member', None)
        sb = getattr(member, 'fk_student_batch', None) if member else None
        if sb and sb.academic_no:
            return sb.academic_no
        stu = getattr(obj, 'fk_student', None)
        if stu and stu.academice_no:
            return stu.academice_no
        return str(obj.fk_student_id)


class TeamGradeRecordSerializer(GPMSBaseSerializer):
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    scheme_name = serializers.CharField(source='fk_scheme.name_ar', read_only=True, default='')
    scheme_weights = serializers.SerializerMethodField(read_only=True)
    project_title = serializers.CharField(source='fk_team.fk_project.title', read_only=True, default='')
    branch_name = serializers.CharField(source='fk_branch.name_ar', read_only=True, default='')
    team_label = serializers.SerializerMethodField(read_only=True)
    ratified_by_name = serializers.SerializerMethodField(read_only=True)
    student_grades = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TeamGradeRecord
        fields = '__all__'
        read_only_fields = ['weighted_total', 'status', 'fk_ratified_by', 'ratified_at']
        extra_kwargs = {
            'fk_branch': {'required': False},
        }

    def get_scheme_weights(self, obj):
        s = getattr(obj, 'fk_scheme', None)
        if not s:
            return {}
        return {
            'supervisor_weight': float(s.supervisor_weight),
            'midterm_weight': float(s.midterm_weight),
            'defense_weight': float(s.defense_weight),
            'passing_score': float(s.passing_score),
        }

    def get_team_label(self, obj):
        team = getattr(obj, 'fk_team', None)
        if team:
            title = getattr(getattr(team, 'fk_project', None), 'title', '')
            return f"فريق #{team.id} - {title}" if title else f"فريق #{team.id}"
        return ''

    def get_ratified_by_name(self, obj):
        return format_user_name(obj.fk_ratified_by) if obj.fk_ratified_by else ''

    def get_student_grades(self, obj):
        active_rows = [sg for sg in obj.student_grades.all() if not sg.is_deleted]
        return StudentIndividualGradeSerializer(active_rows, many=True, context=self.context).data
