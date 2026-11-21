"""
gpms/admin.py
لوحة التحكم وإدارة نماذج GPMS
"""
from django.contrib import admin
from django.contrib.admin.sites import AlreadyRegistered
from .models import (
    OutputType, ProjectTrack, DifficultyLevel, TargetSector, Tag,
    SuggestedProject, SuggestedProjectSpecialization, SuggestedProjectLevel,
    SuggestedProjectUniversity, ProjectPublicationDecision, ProjectTag, ExecutedProject,
    ProjectTeam, TeamMember, TeamDecisionLog, TeamJoinRequest, TeamWithdrawalRequest,
    StudentSuggestion, StudentProposal, ProposalVersion, ProposalReview, ProposalChairDecision,
    JourneyStep, CriteriaSet, SelectionCriterion,
    RoadmapTemplate, MasterRoadmapPhase, YearlyRoadmap, YearlyRoadmapPhase, SharedService,
    FAQCategory, FAQ, ContentPage, Announcement, EcosystemNode, SystemSetting, ContactInquiry, AuditLog
)

def safe_register(model, admin_class=None):
    try:
        if admin_class:
            admin.site.register(model, admin_class)
        else:
            admin.site.register(model)
    except AlreadyRegistered:
        pass


class OutputTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_ar', 'name_en', 'order', 'is_active')
    search_fields = ('name_ar', 'name_en')
safe_register(OutputType, OutputTypeAdmin)


class ProjectTrackAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_ar', 'name_en', 'is_active')
    search_fields = ('name_ar', 'name_en')
safe_register(ProjectTrack, ProjectTrackAdmin)


class DifficultyLevelAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_ar', 'order')
safe_register(DifficultyLevel, DifficultyLevelAdmin)


class TargetSectorAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_ar', 'is_active')
safe_register(TargetSector, TargetSectorAdmin)


class TagAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_ar', 'name_en', 'is_active')
    search_fields = ('name_ar', 'name_en')
safe_register(Tag, TagAdmin)


class SuggestedProjectAdmin(admin.ModelAdmin):
    list_display = ('number', 'title', 'fk_output_type', 'fk_track', 'is_published', 'publication_status', 'created_at')
    list_filter = ('is_published', 'publication_status', 'fk_output_type', 'fk_track')
    search_fields = ('number', 'title', 'description')
safe_register(SuggestedProject, SuggestedProjectAdmin)


class ExecutedProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'fk_branch', 'fk_academic_year_id', 'status', 'final_score', 'completed_at')
    list_filter = ('status', 'fk_branch')
    search_fields = ('title',)
safe_register(ExecutedProject, ExecutedProjectAdmin)


class ProjectTeamAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_project', 'fk_branch', 'status', 'active_members_count', 'capacity_snapshot', 'created_at')
    list_filter = ('status', 'fk_branch')
    search_fields = ('fk_project__title',)
safe_register(ProjectTeam, ProjectTeamAdmin)


class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_team', 'fk_student_id', 'status', 'is_representative', 'joined_at')
    list_filter = ('status', 'is_representative')
safe_register(TeamMember, TeamMemberAdmin)


class TeamJoinRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_team', 'fk_student_id', 'status', 'submitted_at')
    list_filter = ('status',)
safe_register(TeamJoinRequest, TeamJoinRequestAdmin)


class TeamWithdrawalRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_team', 'fk_member', 'status', 'created_at')
    list_filter = ('status',)
safe_register(TeamWithdrawalRequest, TeamWithdrawalRequestAdmin)


class StudentSuggestionAdmin(admin.ModelAdmin):
    list_display = ('title', 'fk_student_id', 'fk_output_type', 'status', 'created_at')
    list_filter = ('status', 'fk_output_type')
    search_fields = ('title', 'description')
safe_register(StudentSuggestion, StudentSuggestionAdmin)


class StudentProposalAdmin(admin.ModelAdmin):
    list_display = ('title', 'fk_team', 'status', 'current_version', 'created_at')
    list_filter = ('status',)
    search_fields = ('title',)
safe_register(StudentProposal, StudentProposalAdmin)


class ProposalVersionAdmin(admin.ModelAdmin):
    list_display = ('fk_proposal', 'version_number', 'fk_submitted_by_id', 'submitted_at')
safe_register(ProposalVersion, ProposalVersionAdmin)


class ProposalReviewAdmin(admin.ModelAdmin):
    list_display = ('fk_version', 'fk_reviewer_employee_id', 'decision', 'score', 'reviewed_at')
    list_filter = ('decision',)
safe_register(ProposalReview, ProposalReviewAdmin)


class CriteriaSetAdmin(admin.ModelAdmin):
    list_display = ('name_ar', 'fk_output_type', 'version', 'is_published')
safe_register(CriteriaSet, CriteriaSetAdmin)


class SelectionCriterionAdmin(admin.ModelAdmin):
    list_display = ('name_ar', 'fk_set', 'weight', 'order')
safe_register(SelectionCriterion, SelectionCriterionAdmin)


class RoadmapTemplateAdmin(admin.ModelAdmin):
    list_display = ('title_ar', 'fk_output_type', 'fk_track', 'is_default')
safe_register(RoadmapTemplate, RoadmapTemplateAdmin)


class YearlyRoadmapAdmin(admin.ModelAdmin):
    list_display = ('fk_template', 'fk_academic_year_id', 'fk_branch', 'is_customized')
safe_register(YearlyRoadmap, YearlyRoadmapAdmin)


class FAQAdmin(admin.ModelAdmin):
    list_display = ('question_ar', 'fk_category', 'is_published', 'order')
safe_register(FAQ, FAQAdmin)


class ContentPageAdmin(admin.ModelAdmin):
    list_display = ('title_ar', 'slug', 'is_published', 'published_at')
safe_register(ContentPage, ContentPageAdmin)


class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title_ar', 'is_published', 'published_at', 'expires_at')
safe_register(Announcement, AnnouncementAdmin)


class SystemSettingAdmin(admin.ModelAdmin):
    list_display = ('key', 'description')
    search_fields = ('key',)
safe_register(SystemSetting, SystemSettingAdmin)


class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('action', 'entity_type', 'entity_id', 'fk_actor_user_id', 'created_at')
    list_filter = ('action', 'entity_type')
safe_register(AuditLog, AuditLogAdmin)
