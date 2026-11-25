"""
gpms/admin.py
لوحة التحكم وإدارة جميع نماذج GPMS (بما فيها موديلات P2)
"""
from django.contrib import admin
from django.contrib.admin.sites import AlreadyRegistered
from .models import (
    OutputType, ProjectTrack, ProjectTrackSpecialization, DifficultyLevel, TargetSector, Tag,
    SuggestedProject, SuggestedProjectRevision, SuggestedProjectSpecialization, SuggestedProjectLevel,
    SuggestedProjectUniversity, ProjectPublicationDecision, ProjectTag, ExecutedProject,
    ProjectTeam, TeamMember, TeamDecisionLog, TeamJoinRequest, TeamWithdrawalRequest, TeamInvitation,
    StudentSuggestion, StudentProposal, ProposalVersion, ProposalReview, ProposalChairDecision,
    JourneyStep, CriteriaSet, SelectionCriterion,
    RoadmapTemplate, MasterRoadmapPhase, YearlyRoadmap, YearlyRoadmapPhase, TeamProgressUpdate, SharedService,
    FAQCategory, FAQ, ContentPage, Announcement, EcosystemNode, SystemSetting, ContactInquiry, AuditLog,
    UserRoleAssignment,
    DefenseCommittee, DefenseCommitteeMember, DefenseSession,
    GradeScheme, TeamGradeRecord, StudentIndividualGrade,
    SupervisionMeeting, MeetingAttendance,
    GPMSNotification,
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
    list_display = ('id', 'name_ar', 'name_en', 'code_prefix', 'order', 'is_deleted')
    search_fields = ('name_ar', 'name_en', 'code_prefix')
safe_register(OutputType, OutputTypeAdmin)


class ProjectTrackAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_ar', 'name_en', 'fk_ums_specialization_id', 'is_deleted')
    search_fields = ('name_ar', 'name_en')
safe_register(ProjectTrack, ProjectTrackAdmin)


class ProjectTrackSpecializationAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_track', 'fk_specialization_id', 'is_deleted')
safe_register(ProjectTrackSpecialization, ProjectTrackSpecializationAdmin)


class DifficultyLevelAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_ar', 'name_en', 'order', 'is_deleted')
    search_fields = ('name_ar', 'name_en')
safe_register(DifficultyLevel, DifficultyLevelAdmin)


class TargetSectorAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_ar', 'name_en', 'is_deleted')
    search_fields = ('name_ar', 'name_en')
safe_register(TargetSector, TargetSectorAdmin)


class TagAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'color', 'is_active', 'is_deleted')
    search_fields = ('name',)
safe_register(Tag, TagAdmin)


class SuggestedProjectAdmin(admin.ModelAdmin):
    list_display = ('number', 'title', 'fk_output_type', 'fk_track', 'is_published', 'publication_status', 'created_at')
    list_filter = ('is_published', 'publication_status', 'fk_output_type', 'fk_track')
    search_fields = ('number', 'title', 'description')
safe_register(SuggestedProject, SuggestedProjectAdmin)

safe_register(SuggestedProjectRevision)
safe_register(SuggestedProjectSpecialization)
safe_register(SuggestedProjectLevel)
safe_register(SuggestedProjectUniversity)
safe_register(ProjectPublicationDecision)
safe_register(ProjectTag)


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

safe_register(TeamDecisionLog)


class TeamJoinRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_team', 'fk_student_id', 'status', 'submitted_at')
    list_filter = ('status',)
safe_register(TeamJoinRequest, TeamJoinRequestAdmin)


class TeamWithdrawalRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_team', 'fk_member', 'status', 'created_at')
    list_filter = ('status',)
safe_register(TeamWithdrawalRequest, TeamWithdrawalRequestAdmin)


class TeamInvitationAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_team', 'fk_invited_student_id', 'fk_invited_by', 'status', 'responded_at')
    list_filter = ('status',)
safe_register(TeamInvitation, TeamInvitationAdmin)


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

safe_register(ProposalChairDecision)
safe_register(JourneyStep)


class CriteriaSetAdmin(admin.ModelAdmin):
    list_display = ('name_ar', 'fk_output_type', 'version', 'is_published')
safe_register(CriteriaSet, CriteriaSetAdmin)


class SelectionCriterionAdmin(admin.ModelAdmin):
    list_display = ('name_ar', 'fk_set', 'weight', 'order')
safe_register(SelectionCriterion, SelectionCriterionAdmin)


class RoadmapTemplateAdmin(admin.ModelAdmin):
    list_display = ('title_ar', 'fk_output_type', 'fk_track', 'is_default')
safe_register(RoadmapTemplate, RoadmapTemplateAdmin)

safe_register(MasterRoadmapPhase)


class YearlyRoadmapAdmin(admin.ModelAdmin):
    list_display = ('fk_template', 'fk_academic_year_id', 'fk_branch', 'is_customized')
safe_register(YearlyRoadmap, YearlyRoadmapAdmin)

safe_register(YearlyRoadmapPhase)


class TeamProgressUpdateAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_team', 'fk_yearly_roadmap_phase', 'deliverable_type', 'progress_percent', 'status', 'created_at')
    list_filter = ('status', 'deliverable_type')
safe_register(TeamProgressUpdate, TeamProgressUpdateAdmin)

safe_register(SharedService)
safe_register(FAQCategory)


class FAQAdmin(admin.ModelAdmin):
    list_display = ('question_ar', 'fk_category', 'is_published', 'order')
safe_register(FAQ, FAQAdmin)


class ContentPageAdmin(admin.ModelAdmin):
    list_display = ('title_ar', 'slug', 'is_published', 'published_at')
safe_register(ContentPage, ContentPageAdmin)


class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title_ar', 'is_published', 'published_at', 'expires_at')
safe_register(Announcement, AnnouncementAdmin)

safe_register(EcosystemNode)


class SystemSettingAdmin(admin.ModelAdmin):
    list_display = ('key', 'fk_branch', 'description')
    search_fields = ('key',)
safe_register(SystemSetting, SystemSettingAdmin)

safe_register(ContactInquiry)


class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('action', 'entity_type', 'entity_id', 'fk_actor_user_id', 'created_at')
    list_filter = ('action', 'entity_type')
safe_register(AuditLog, AuditLogAdmin)

safe_register(UserRoleAssignment)


# ═══ P2 Models ═══

class DefenseCommitteeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'fk_team', 'fk_branch', 'is_confirmed', 'created_at')
    list_filter = ('is_confirmed', 'fk_branch')
    search_fields = ('name',)
safe_register(DefenseCommittee, DefenseCommitteeAdmin)


class DefenseCommitteeMemberAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_committee', 'fk_employee_id', 'external_name', 'role')
    list_filter = ('role',)
safe_register(DefenseCommitteeMember, DefenseCommitteeMemberAdmin)


class DefenseSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_team', 'fk_committee', 'scheduled_date', 'start_time', 'end_time', 'location', 'status')
    list_filter = ('status', 'scheduled_date', 'fk_branch')
    search_fields = ('location',)
safe_register(DefenseSession, DefenseSessionAdmin)


class GradeSchemeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_ar', 'fk_branch', 'supervisor_weight', 'midterm_weight', 'defense_weight', 'passing_score', 'is_active')
    list_filter = ('is_active', 'fk_branch')
safe_register(GradeScheme, GradeSchemeAdmin)


class TeamGradeRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_team', 'fk_scheme', 'weighted_total', 'status', 'ratified_at')
    list_filter = ('status', 'fk_branch')
safe_register(TeamGradeRecord, TeamGradeRecordAdmin)


class StudentIndividualGradeAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_team_grade', 'fk_student_id', 'final_score', 'letter_grade', 'is_passed')
    list_filter = ('letter_grade', 'is_passed')
safe_register(StudentIndividualGrade, StudentIndividualGradeAdmin)


class SupervisionMeetingAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_team', 'meeting_number', 'meeting_date', 'topic', 'is_at_risk')
    list_filter = ('is_at_risk', 'fk_branch')
    search_fields = ('topic',)
safe_register(SupervisionMeeting, SupervisionMeetingAdmin)


class MeetingAttendanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_meeting', 'fk_student_id', 'status')
    list_filter = ('status',)
safe_register(MeetingAttendance, MeetingAttendanceAdmin)


class GPMSNotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'fk_recipient', 'title_ar', 'category', 'severity', 'is_read', 'created_at')
    list_filter = ('category', 'severity', 'is_read')
    search_fields = ('title_ar', 'body_ar')
safe_register(GPMSNotification, GPMSNotificationAdmin)
