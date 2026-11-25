"""gpms/serializers/defense.py"""
from rest_framework import serializers
from .base import GPMSBaseSerializer
from gpms.models import DefenseCommittee, DefenseCommitteeMember, DefenseSession
from gpms.services import UMSIntegrationBridge


class DefenseCommitteeMemberSerializer(GPMSBaseSerializer):
    role_label = serializers.CharField(source='get_role_display', read_only=True)
    employee_name = serializers.SerializerMethodField(read_only=True)
    display_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = DefenseCommitteeMember
        fields = '__all__'

    def get_employee_name(self, obj):
        if obj.fk_employee_id:
            dto = UMSIntegrationBridge.get_employee_by_id(obj.fk_employee_id)
            return dto.full_name_ar if dto else f"عضو هيئة تدريس #{obj.fk_employee_id}"
        return ''

    def get_display_name(self, obj):
        if obj.fk_employee_id:
            return self.get_employee_name(obj)
        return obj.external_name or 'ممتحن خارجي'


class DefenseCommitteeSerializer(GPMSBaseSerializer):
    members = serializers.SerializerMethodField(read_only=True)
    members_count = serializers.SerializerMethodField(read_only=True)
    project_title = serializers.CharField(source='fk_team.fk_project.title', read_only=True, default='')
    branch_name = serializers.CharField(source='fk_branch.name_ar', read_only=True, default='')
    team_label = serializers.SerializerMethodField(read_only=True)
    created_by_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = DefenseCommittee
        fields = '__all__'
        read_only_fields = ['is_confirmed', 'fk_created_by']
        extra_kwargs = {
            'fk_branch': {'required': False},
            'name': {'required': False},
        }

    def get_members(self, obj):
        active_members = [m for m in obj.members.all() if not m.is_deleted]
        return DefenseCommitteeMemberSerializer(active_members, many=True, context=self.context).data

    def get_members_count(self, obj):
        return len([m for m in obj.members.all() if not m.is_deleted])

    def get_team_label(self, obj):
        team = getattr(obj, 'fk_team', None)
        if team:
            title = getattr(getattr(team, 'fk_project', None), 'title', '')
            return f"فريق #{team.id} - {title}" if title else f"فريق #{team.id}"
        return ''

    def get_created_by_name(self, obj):
        if obj.fk_created_by:
            return UMSIntegrationBridge.format_user_name(obj.fk_created_by)
        return ''


class DefenseSessionSerializer(GPMSBaseSerializer):
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    committee_name = serializers.CharField(source='fk_committee.name', read_only=True, default='')
    committee_members = serializers.SerializerMethodField(read_only=True)
    project_title = serializers.CharField(source='fk_team.fk_project.title', read_only=True, default='')
    branch_name = serializers.CharField(source='fk_branch.name_ar', read_only=True, default='')
    team_label = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = DefenseSession
        fields = '__all__'
        extra_kwargs = {
            'fk_team': {'required': False},
            'fk_branch': {'required': False},
        }

    def get_committee_members(self, obj):
        comm = getattr(obj, 'fk_committee', None)
        if not comm:
            return []
        active_members = [m for m in comm.members.all() if not m.is_deleted]
        return DefenseCommitteeMemberSerializer(active_members, many=True, context=self.context).data

    def get_team_label(self, obj):
        team = getattr(obj, 'fk_team', None)
        if team:
            title = getattr(getattr(team, 'fk_project', None), 'title', '')
            return f"فريق #{team.id} - {title}" if title else f"فريق #{team.id}"
        return ''
