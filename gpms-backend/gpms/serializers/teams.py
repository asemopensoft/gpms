"""gpms/serializers/teams.py"""
from django.utils.translation import gettext as _
from rest_framework import serializers
from .base import GPMSBaseSerializer
from gpms.models import (
    ProjectTeam,
    TeamMember,
    TeamDecisionLog,
    TeamJoinRequest,
    TeamWithdrawalRequest,
)
from gpms.services import UMSIntegrationBridge


def _get_cached_student_dto(serializer, student_id: int):
    if not student_id:
        return None
    cache = serializer.context.setdefault('_students_dto_cache', {})
    if student_id not in cache:
        dto = UMSIntegrationBridge.get_student_by_id(student_id)
        cache[student_id] = dto
    return cache.get(student_id)


def _get_cached_employee_dto(serializer, employee_id: int):
    if not employee_id:
        return None
    cache = serializer.context.setdefault('_employees_dto_cache', {})
    if employee_id not in cache:
        dto = UMSIntegrationBridge.get_employee_by_id(employee_id)
        cache[employee_id] = dto
    return cache.get(employee_id)


class TeamMemberSerializer(GPMSBaseSerializer):
    student_name = serializers.SerializerMethodField(read_only=True)
    academic_no = serializers.SerializerMethodField(read_only=True)
    specialization_name = serializers.SerializerMethodField(read_only=True)
    section_name = serializers.SerializerMethodField(read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    team_label = serializers.SerializerMethodField(read_only=True)
    project_title = serializers.CharField(source='fk_team.fk_project.title', read_only=True, default='')

    class Meta:
        model = TeamMember
        fields = '__all__'
        read_only_fields = ['status', 'joined_at', 'left_at']

    def get_student_name(self, obj):
        dto = _get_cached_student_dto(self, getattr(obj, 'fk_student_id', None))
        if dto:
            return dto.full_name_ar
        return f"طالب #{obj.fk_student_id}" if getattr(obj, 'fk_student_id', None) else "طالب أكاديمي"

    def get_academic_no(self, obj):
        dto = _get_cached_student_dto(self, getattr(obj, 'fk_student_id', None))
        return dto.academic_no if dto else str(getattr(obj, 'fk_student_id', ''))

    def get_specialization_name(self, obj):
        dto = _get_cached_student_dto(self, getattr(obj, 'fk_student_id', None))
        return dto.specialization_name if dto else ''

    def get_section_name(self, obj):
        dto = _get_cached_student_dto(self, getattr(obj, 'fk_student_id', None))
        return dto.section_name if dto else ''

    def get_team_label(self, obj):
        team = getattr(obj, 'fk_team', None)
        if team:
            proj_title = getattr(team.fk_project, 'title', '')
            return f"فريق #{team.id} - {proj_title}" if proj_title else f"فريق #{team.id}"
        return "غير محدد"


class ProjectTeamListSerializer(GPMSBaseSerializer):
    active_members_count = serializers.IntegerField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)
    project_title = serializers.CharField(source='fk_project.title', read_only=True, default='')
    project_number = serializers.CharField(source='fk_project.number', read_only=True, default='')
    branch_name = serializers.CharField(source='fk_branch.name_ar', read_only=True, default='الجامعة')
    section_name = serializers.SerializerMethodField(read_only=True)
    academic_year_name = serializers.SerializerMethodField(read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    supervisor_name = serializers.SerializerMethodField(read_only=True)
    representative_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ProjectTeam
        fields = [
            'id', 'fk_project', 'project_title', 'project_number',
            'fk_branch', 'branch_name', 'fk_section_id', 'section_name',
            'fk_academic_year_id', 'academic_year_name', 'status', 'status_label',
            'capacity_snapshot', 'min_size_at_creation', 'active_members_count', 'is_full',
            'fk_supervisor_employee_id', 'supervisor_name', 'representative_name',
            'requires_policy_review', 'decision_reason', 'approved_at', 'created_at',
        ]

    def get_section_name(self, obj):
        if obj.fk_section_id:
            sec_map = UMSIntegrationBridge.get_sections_map([obj.fk_section_id])
            return sec_map.get(obj.fk_section_id, {}).get('name_ar', f'#{obj.fk_section_id}')
        return _('بانتظار تحديد القسم')

    def get_academic_year_name(self, obj):
        return UMSIntegrationBridge.get_academic_year_label(obj.fk_academic_year_id)

    def get_supervisor_name(self, obj):
        if obj.fk_supervisor_employee_id:
            emp = _get_cached_employee_dto(self, obj.fk_supervisor_employee_id)
            if emp:
                return emp.full_name_ar
            return f"#{obj.fk_supervisor_employee_id}"
        return _('بانتظار التعيين')

    def get_representative_name(self, obj):
        rep = obj.members.filter(is_representative=True, is_deleted=False).first()
        if rep:
            dto = _get_cached_student_dto(self, rep.fk_student_id)
            return dto.full_name_ar if dto else f"#{rep.fk_student_id}"
        return _('غير محدد')


class ProjectTeamSerializer(GPMSBaseSerializer):
    members = TeamMemberSerializer(many=True, read_only=True)
    active_members_count = serializers.IntegerField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)
    project_title = serializers.CharField(source='fk_project.title', read_only=True, default='')
    project_number = serializers.CharField(source='fk_project.number', read_only=True, default='')
    branch_name = serializers.CharField(source='fk_branch.name_ar', read_only=True, default='الجامعة')
    section_name = serializers.SerializerMethodField(read_only=True)
    academic_year_name = serializers.SerializerMethodField(read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    supervisor_name = serializers.SerializerMethodField(read_only=True)
    representative_name = serializers.SerializerMethodField(read_only=True)
    candidate_sections = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ProjectTeam
        fields = '__all__'
        read_only_fields = [
            'status',
            'fk_supervisor_employee_id',
            'fk_approved_by',
            'approved_at',
            'decision_reason',
            'version',
        ]
        extra_kwargs = {
            'fk_branch':          {'required': False},
            'fk_section_id':      {'required': False},
            'fk_academic_year_id':{'required': False},
            'min_size_at_creation':{'required': False},
            'capacity_snapshot':  {'required': False},
        }

    def get_section_name(self, obj):
        if obj.fk_section_id:
            sec_map = UMSIntegrationBridge.get_sections_map([obj.fk_section_id])
            return sec_map.get(obj.fk_section_id, {}).get('name_ar', f'#{obj.fk_section_id}')
        return _('بانتظار تحديد القسم')

    def get_academic_year_name(self, obj):
        return UMSIntegrationBridge.get_academic_year_label(obj.fk_academic_year_id)

    def get_supervisor_name(self, obj):
        if obj.fk_supervisor_employee_id:
            emp = _get_cached_employee_dto(self, obj.fk_supervisor_employee_id)
            if emp:
                return emp.full_name_ar
            return f"#{obj.fk_supervisor_employee_id}"
        return _('بانتظار التعيين')

    def get_representative_name(self, obj):
        rep = obj.members.filter(is_representative=True, is_deleted=False).first()
        if rep:
            dto = _get_cached_student_dto(self, rep.fk_student_id)
            return dto.full_name_ar if dto else f"#{rep.fk_student_id}"
        return _('غير محدد')

    def get_candidate_sections(self, obj):
        """إرجاع الأقسام العلمية الممثلة في أعضاء الفريق النشطين (لدعم BR16 في الواجهة)"""
        student_ids = [
            m.fk_student_id
            for m in obj.members.all()
            if not m.is_deleted and m.status == 1
        ]
        students_map = UMSIntegrationBridge.get_students_map(student_ids)
        section_ids = sorted({dto.section_id for dto in students_map.values() if dto and dto.section_id})
        secs_map = UMSIntegrationBridge.get_sections_map(section_ids)
        return [secs_map[sid] for sid in section_ids if sid in secs_map]


class TeamDecisionLogSerializer(GPMSBaseSerializer):
    decision_label = serializers.CharField(source='get_decision_display', read_only=True)
    team_label = serializers.SerializerMethodField(read_only=True)
    actor_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TeamDecisionLog
        fields = '__all__'
        read_only_fields = ['fk_team', 'decision', 'reason', 'fk_actor', 'fk_supervisor_employee_id', 'is_override']

    def get_team_label(self, obj):
        team = getattr(obj, 'fk_team', None)
        if team:
            proj_title = getattr(team.fk_project, 'title', '')
            return f"فريق #{team.id} - {proj_title}" if proj_title else f"فريق #{team.id}"
        return "غير محدد"

    def get_actor_name(self, obj):
        if obj.fk_actor:
            return UMSIntegrationBridge.format_user_name(obj.fk_actor)
        return 'النظام'


class TeamJoinRequestSerializer(GPMSBaseSerializer):
    student_name = serializers.SerializerMethodField(read_only=True)
    academic_no = serializers.SerializerMethodField(read_only=True)
    specialization_name = serializers.SerializerMethodField(read_only=True)
    team_label = serializers.SerializerMethodField(read_only=True)
    project_title = serializers.CharField(source='fk_team.fk_project.title', read_only=True, default='')
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    reviewer_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TeamJoinRequest
        fields = '__all__'
        read_only_fields = [
            'status',
            'submitted_at',
            'fk_reviewed_by',
            'reviewed_at',
            'decision_reason',
        ]
        extra_kwargs = {
            'fk_student_id': {'required': False},
            'fk_student_batch_id': {'required': False},
        }

    def get_student_name(self, obj):
        dto = _get_cached_student_dto(self, getattr(obj, 'fk_student_id', None))
        return dto.full_name_ar if dto else f"طالب #{obj.fk_student_id}"

    def get_academic_no(self, obj):
        dto = _get_cached_student_dto(self, getattr(obj, 'fk_student_id', None))
        return dto.academic_no if dto else str(getattr(obj, 'fk_student_id', ''))

    def get_specialization_name(self, obj):
        dto = _get_cached_student_dto(self, getattr(obj, 'fk_student_id', None))
        return dto.specialization_name if dto else ''

    def get_team_label(self, obj):
        if hasattr(obj, 'fk_team') and obj.fk_team:
            proj_title = getattr(obj.fk_team.fk_project, 'title', '')
            return f"فريق #{obj.fk_team.id} ({proj_title})" if proj_title else f"فريق #{obj.fk_team.id}"
        return "فريق غير محدد"

    def get_reviewer_name(self, obj):
        if obj.fk_reviewed_by:
            return UMSIntegrationBridge.format_user_name(obj.fk_reviewed_by)
        return ''


class TeamWithdrawalRequestSerializer(GPMSBaseSerializer):
    student_name = serializers.SerializerMethodField(read_only=True)
    academic_no = serializers.SerializerMethodField(read_only=True)
    team_label = serializers.SerializerMethodField(read_only=True)
    project_title = serializers.CharField(source='fk_team.fk_project.title', read_only=True, default='')
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    reviewer_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TeamWithdrawalRequest
        fields = '__all__'
        read_only_fields = [
            'status',
            'fk_reviewed_by',
            'reviewed_at',
            'decision_reason',
        ]
        extra_kwargs = {
            'fk_team': {'required': False},
            'fk_member': {'required': False},
        }

    def get_student_name(self, obj):
        member = getattr(obj, 'fk_member', None)
        student_id = getattr(member, 'fk_student_id', None) if member else None
        dto = _get_cached_student_dto(self, student_id)
        return dto.full_name_ar if dto else (f"طالب #{student_id}" if student_id else "طالب أكاديمي")

    def get_academic_no(self, obj):
        member = getattr(obj, 'fk_member', None)
        student_id = getattr(member, 'fk_student_id', None) if member else None
        dto = _get_cached_student_dto(self, student_id)
        return dto.academic_no if dto else str(student_id or '')

    def get_team_label(self, obj):
        team = getattr(obj, 'fk_team', None) or getattr(getattr(obj, 'fk_member', None), 'fk_team', None)
        if team:
            proj_title = getattr(team.fk_project, 'title', '')
            return f"فريق #{team.id} ({proj_title})" if proj_title else f"فريق #{team.id}"
        return "فريق غير محدد"

    def get_reviewer_name(self, obj):
        if obj.fk_reviewed_by:
            return UMSIntegrationBridge.format_user_name(obj.fk_reviewed_by)
        return ''
