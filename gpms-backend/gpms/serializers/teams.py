"""gpms/serializers/teams.py"""
from django.utils.translation import gettext as _
from rest_framework import serializers
from .base import GPMSBaseSerializer, format_user_name
from gpms.models import (
    ProjectTeam,
    TeamMember,
    TeamDecisionLog,
    TeamJoinRequest,
    TeamWithdrawalRequest,
    TeamInvitation,
)
from gpms.permissions import GPMSAccessControl


def _get_current_user_student_id(serializer):
    """استرجاع معرف الطالب للمستخدم الحالي مع التخزين المؤقت على مستوى الطلب لتفادي N+1."""
    if '_current_user_student_id' in serializer.context:
        return serializer.context['_current_user_student_id']
    request = serializer.context.get('request')
    user = getattr(request, 'user', None) if request else None
    student = GPMSAccessControl.get_student_for_user(user) if user else None
    student_id = student.id if student else None
    serializer.context['_current_user_student_id'] = student_id
    return student_id


def _get_active_members_from_team(obj):
    """قراءة الأعضاء النشطين من العلاقة المحملة مسبقاً دون استعلامات إضافية."""
    return [
        m for m in obj.members.all()
        if not m.is_deleted and m.status == 1
    ]


def _resolve_spec_for_member_or_req(obj):
    sb = getattr(obj, 'fk_student_batch', None)
    spec = getattr(getattr(sb, 'fk_batch', None), 'fk_specialization', None) if sb else None
    if spec is None:
        stu = getattr(obj, 'fk_student', None)
        spec = getattr(stu, 'fk_coordinations_specialization', None) if stu else None
    return spec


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
        stu = getattr(obj, 'fk_student', None)
        if stu and stu.full_name_ar:
            return stu.full_name_ar
        return f"طالب #{obj.fk_student_id}" if getattr(obj, 'fk_student_id', None) else "طالب أكاديمي"

    def get_academic_no(self, obj):
        sb = getattr(obj, 'fk_student_batch', None)
        if sb and sb.academic_no:
            return sb.academic_no
        stu = getattr(obj, 'fk_student', None)
        if stu and stu.academice_no:
            return stu.academice_no
        return str(getattr(obj, 'fk_student_id', ''))

    def get_specialization_name(self, obj):
        spec = _resolve_spec_for_member_or_req(obj)
        return spec.name_ar if spec else ''

    def get_section_name(self, obj):
        spec = _resolve_spec_for_member_or_req(obj)
        sec = getattr(spec, 'fk_section', None) if spec else None
        return sec.name_ar if sec else ''

    def get_team_label(self, obj):
        team = getattr(obj, 'fk_team', None)
        if team:
            proj_title = getattr(team.fk_project, 'title', '')
            return f"فريق #{team.id} - {proj_title}" if proj_title else f"فريق #{team.id}"
        return "غير محدد"


class ProjectTeamListSerializer(GPMSBaseSerializer):
    active_members_count = serializers.SerializerMethodField(read_only=True)
    is_full = serializers.SerializerMethodField(read_only=True)
    project_title = serializers.CharField(source='fk_project.title', read_only=True, default='')
    project_number = serializers.CharField(source='fk_project.number', read_only=True, default='')
    branch_name = serializers.CharField(source='fk_branch.name_ar', read_only=True, default='الجامعة')
    fk_section_id = serializers.IntegerField(read_only=True)
    section_name = serializers.SerializerMethodField(read_only=True)
    fk_academic_year_id = serializers.IntegerField(read_only=True)
    academic_year_name = serializers.SerializerMethodField(read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    fk_supervisor_employee_id = serializers.IntegerField(read_only=True)
    supervisor_name = serializers.SerializerMethodField(read_only=True)
    representative_name = serializers.SerializerMethodField(read_only=True)
    is_current_user_member = serializers.SerializerMethodField(read_only=True)
    is_current_user_representative = serializers.SerializerMethodField(read_only=True)
    has_proposal = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ProjectTeam
        fields = [
            'id', 'fk_project', 'project_title', 'project_number',
            'fk_branch', 'branch_name', 'fk_section', 'fk_section_id', 'section_name',
            'fk_academic_year', 'fk_academic_year_id', 'academic_year_name', 'status', 'status_label',
            'capacity_snapshot', 'min_size_at_creation', 'active_members_count', 'is_full',
            'fk_supervisor_employee', 'fk_supervisor_employee_id', 'supervisor_name', 'representative_name',
            'is_current_user_member', 'is_current_user_representative', 'has_proposal',
            'requires_policy_review', 'decision_reason', 'approved_at', 'created_at',
        ]

    def get_active_members_count(self, obj):
        return len(_get_active_members_from_team(obj))

    def get_is_full(self, obj):
        return len(_get_active_members_from_team(obj)) >= (obj.capacity_snapshot or 0)

    def get_section_name(self, obj):
        if obj.fk_section_id and getattr(obj, 'fk_section', None):
            return obj.fk_section.name_ar
        return _('بانتظار تحديد القسم')

    def get_academic_year_name(self, obj):
        if obj.fk_academic_year_id and getattr(obj, 'fk_academic_year', None):
            return str(obj.fk_academic_year.year_m)
        return str(obj.fk_academic_year_id or '')

    def get_supervisor_name(self, obj):
        if obj.fk_supervisor_employee_id and getattr(obj, 'fk_supervisor_employee', None):
            return obj.fk_supervisor_employee.name_ar
        return _('بانتظار التعيين')

    def get_representative_name(self, obj):
        rep = next((m for m in _get_active_members_from_team(obj) if m.is_representative), None)
        if rep:
            stu = getattr(rep, 'fk_student', None)
            return stu.full_name_ar if stu and stu.full_name_ar else f"#{rep.fk_student_id}"
        return _('غير محدد')

    def get_is_current_user_member(self, obj):
        student_id = _get_current_user_student_id(self)
        if not student_id:
            return False
        return any(m.fk_student_id == student_id for m in _get_active_members_from_team(obj))

    def get_is_current_user_representative(self, obj):
        student_id = _get_current_user_student_id(self)
        if not student_id:
            return False
        return any(
            m.fk_student_id == student_id and m.is_representative
            for m in _get_active_members_from_team(obj)
        )

    def get_has_proposal(self, obj):
        try:
            prop = obj.proposal
            return bool(prop and not prop.is_deleted)
        except Exception:
            return False


class ProjectTeamSerializer(GPMSBaseSerializer):
    members = serializers.SerializerMethodField(read_only=True)
    active_members_count = serializers.SerializerMethodField(read_only=True)
    is_full = serializers.SerializerMethodField(read_only=True)
    project_title = serializers.CharField(source='fk_project.title', read_only=True, default='')
    project_number = serializers.CharField(source='fk_project.number', read_only=True, default='')
    branch_name = serializers.CharField(source='fk_branch.name_ar', read_only=True, default='الجامعة')
    section_name = serializers.SerializerMethodField(read_only=True)
    academic_year_name = serializers.SerializerMethodField(read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    supervisor_name = serializers.SerializerMethodField(read_only=True)
    representative_name = serializers.SerializerMethodField(read_only=True)
    is_current_user_member = serializers.SerializerMethodField(read_only=True)
    is_current_user_representative = serializers.SerializerMethodField(read_only=True)
    has_proposal = serializers.SerializerMethodField(read_only=True)
    candidate_sections = serializers.SerializerMethodField(read_only=True)

    SYSTEM_LOCKED_UPDATE_FIELDS = (
        'fk_branch',
        'fk_section',
        'fk_section_id',
        'fk_academic_year',
        'fk_academic_year_id',
        'min_size_at_creation',
        'capacity_snapshot',
        'requires_policy_review',
    )

    class Meta:
        model = ProjectTeam
        fields = '__all__'
        read_only_fields = [
            'status',
            'fk_supervisor_employee',
            'fk_approved_by',
            'approved_at',
            'decision_reason',
            'version',
        ]
        extra_kwargs = {
            'fk_branch':            {'required': False},
            'fk_section':           {'required': False},
            'fk_academic_year':     {'required': False},
            'min_size_at_creation': {'required': False},
            'capacity_snapshot':    {'required': False},
        }

    def get_fields(self):
        fields = super().get_fields()
        if self.instance is not None:
            request = self.context.get('request')
            user = getattr(request, 'user', None) if request else None
            if not user or not GPMSAccessControl.is_central_actor(user):
                for fname in self.SYSTEM_LOCKED_UPDATE_FIELDS:
                    if fname in fields:
                        fields[fname].read_only = True
        return fields

    def get_members(self, obj):
        active_and_valid = [
            m for m in obj.members.all()
            if not getattr(m, 'is_deleted', False)
        ]
        active_and_valid.sort(
            key=lambda m: (
                0 if m.status == 1 else 1,
                0 if m.is_representative else 1,
                str(m.joined_at or ''),
                m.id or 0,
            )
        )
        return TeamMemberSerializer(active_and_valid, many=True, context=self.context).data

    def get_active_members_count(self, obj):
        return len(_get_active_members_from_team(obj))

    def get_is_full(self, obj):
        return len(_get_active_members_from_team(obj)) >= (obj.capacity_snapshot or 0)

    def get_section_name(self, obj):
        if obj.fk_section_id and getattr(obj, 'fk_section', None):
            return obj.fk_section.name_ar
        return _('بانتظار تحديد القسم')

    def get_academic_year_name(self, obj):
        if obj.fk_academic_year_id and getattr(obj, 'fk_academic_year', None):
            return str(obj.fk_academic_year.year_m)
        return str(obj.fk_academic_year_id or '')

    def get_supervisor_name(self, obj):
        if obj.fk_supervisor_employee_id and getattr(obj, 'fk_supervisor_employee', None):
            return obj.fk_supervisor_employee.name_ar
        return _('بانتظار التعيين')

    def get_representative_name(self, obj):
        rep = next((m for m in _get_active_members_from_team(obj) if m.is_representative), None)
        if rep:
            stu = getattr(rep, 'fk_student', None)
            return stu.full_name_ar if stu and stu.full_name_ar else f"#{rep.fk_student_id}"
        return _('غير محدد')

    def get_is_current_user_member(self, obj):
        student_id = _get_current_user_student_id(self)
        if not student_id:
            return False
        return any(m.fk_student_id == student_id for m in _get_active_members_from_team(obj))

    def get_is_current_user_representative(self, obj):
        student_id = _get_current_user_student_id(self)
        if not student_id:
            return False
        return any(
            m.fk_student_id == student_id and m.is_representative
            for m in _get_active_members_from_team(obj)
        )

    def get_has_proposal(self, obj):
        try:
            prop = obj.proposal
            return bool(prop and not prop.is_deleted)
        except Exception:
            return False

    def get_candidate_sections(self, obj):
        """إرجاع الأقسام العلمية الممثلة في أعضاء الفريق النشطين (لدعم BR16 في الواجهة)."""
        seen = {}
        for m in _get_active_members_from_team(obj):
            spec = _resolve_spec_for_member_or_req(m)
            sec = getattr(spec, 'fk_section', None) if spec else None
            if sec and sec.id not in seen:
                col = getattr(sec, 'fk_college', None)
                seen[sec.id] = {
                    'id': sec.id,
                    'name_ar': sec.name_ar,
                    'name_en': sec.name_en or sec.name_ar,
                    'college_id': sec.fk_college_id,
                    'branch_id': col.fk_branch_id if col else None,
                }
        return [seen[sid] for sid in sorted(seen.keys())]


class TeamDecisionLogSerializer(GPMSBaseSerializer):
    decision_label = serializers.CharField(source='get_decision_display', read_only=True)
    team_label = serializers.SerializerMethodField(read_only=True)
    actor_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TeamDecisionLog
        fields = '__all__'
        read_only_fields = ['fk_team', 'decision', 'reason', 'fk_actor', 'fk_supervisor_employee', 'is_override']

    def get_team_label(self, obj):
        team = getattr(obj, 'fk_team', None)
        if team:
            proj_title = getattr(team.fk_project, 'title', '')
            return f"فريق #{team.id} - {proj_title}" if proj_title else f"فريق #{team.id}"
        return "غير محدد"

    def get_actor_name(self, obj):
        return format_user_name(obj.fk_actor) if obj.fk_actor else 'النظام'


class TeamJoinRequestSerializer(GPMSBaseSerializer):
    student_name = serializers.SerializerMethodField(read_only=True)
    academic_no = serializers.SerializerMethodField(read_only=True)
    specialization_name = serializers.SerializerMethodField(read_only=True)
    team_label = serializers.SerializerMethodField(read_only=True)
    project_title = serializers.CharField(source='fk_team.fk_project.title', read_only=True, default='')
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    reviewer_name = serializers.SerializerMethodField(read_only=True)
    queue_position = serializers.SerializerMethodField(read_only=True)
    is_next_in_queue = serializers.SerializerMethodField(read_only=True)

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
            'fk_student': {'required': False},
            'fk_student_batch': {'required': False},
        }

    def _get_team_pending_queue_ids(self, team_id):
        cache = self.context.setdefault('_join_queue_cache', {})
        if team_id not in cache:
            cache[team_id] = list(
                TeamJoinRequest.objects.filter(
                    fk_team_id=team_id,
                    status=1,
                    is_deleted=False,
                ).order_by('submitted_at', 'id').values_list('id', flat=True)
            )
        return cache[team_id]

    def get_queue_position(self, obj):
        if obj.status != 1:
            return None
        ids = self._get_team_pending_queue_ids(obj.fk_team_id)
        try:
            return ids.index(obj.id) + 1
        except ValueError:
            return None

    def get_is_next_in_queue(self, obj):
        return self.get_queue_position(obj) == 1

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
        spec = _resolve_spec_for_member_or_req(obj)
        return spec.name_ar if spec else ''

    def get_team_label(self, obj):
        if hasattr(obj, 'fk_team') and obj.fk_team:
            proj_title = getattr(obj.fk_team.fk_project, 'title', '')
            return f"فريق #{obj.fk_team.id} ({proj_title})" if proj_title else f"فريق #{obj.fk_team.id}"
        return "فريق غير محدد"

    def get_reviewer_name(self, obj):
        return format_user_name(obj.fk_reviewed_by) if obj.fk_reviewed_by else ''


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
        stu = getattr(member, 'fk_student', None) if member else None
        if stu and stu.full_name_ar:
            return stu.full_name_ar
        student_id = getattr(member, 'fk_student_id', None) if member else None
        return f"طالب #{student_id}" if student_id else "طالب أكاديمي"

    def get_academic_no(self, obj):
        member = getattr(obj, 'fk_member', None)
        sb = getattr(member, 'fk_student_batch', None) if member else None
        if sb and sb.academic_no:
            return sb.academic_no
        stu = getattr(member, 'fk_student', None) if member else None
        if stu and stu.academice_no:
            return stu.academice_no
        student_id = getattr(member, 'fk_student_id', None) if member else None
        return str(student_id or '')

    def get_team_label(self, obj):
        team = getattr(obj, 'fk_team', None) or getattr(getattr(obj, 'fk_member', None), 'fk_team', None)
        if team:
            proj_title = getattr(team.fk_project, 'title', '')
            return f"فريق #{team.id} ({proj_title})" if proj_title else f"فريق #{team.id}"
        return "فريق غير محدد"

    def get_reviewer_name(self, obj):
        return format_user_name(obj.fk_reviewed_by) if obj.fk_reviewed_by else ''


class TeamInvitationSerializer(GPMSBaseSerializer):
    invited_student_name = serializers.SerializerMethodField(read_only=True)
    invited_student_academic_no = serializers.SerializerMethodField(read_only=True)
    invited_by_name = serializers.SerializerMethodField(read_only=True)
    team_label = serializers.SerializerMethodField(read_only=True)
    project_title = serializers.CharField(source='fk_team.fk_project.title', read_only=True, default='')
    status_label = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = TeamInvitation
        fields = '__all__'
        read_only_fields = ['fk_invited_by', 'status', 'responded_at']

    def get_invited_student_name(self, obj):
        stu = getattr(obj, 'fk_invited_student', None)
        return stu.full_name_ar if stu and stu.full_name_ar else f"طالب #{obj.fk_invited_student_id}"

    def get_invited_student_academic_no(self, obj):
        stu = getattr(obj, 'fk_invited_student', None)
        if stu and stu.academice_no:
            return stu.academice_no
        return str(getattr(obj, 'fk_invited_student_id', ''))

    def get_invited_by_name(self, obj):
        return format_user_name(obj.fk_invited_by) if obj.fk_invited_by else ''

    def get_team_label(self, obj):
        team = getattr(obj, 'fk_team', None)
        if team:
            proj_title = getattr(team.fk_project, 'title', '')
            return f"فريق #{team.id} ({proj_title})" if proj_title else f"فريق #{team.id}"
        return "فريق غير محدد"
