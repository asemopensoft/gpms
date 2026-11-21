import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from OpenSoftCoreV41.screens.models.screen import Screen

SCREEN_MODELS_MAP = {
    "gpms-suggested-projects": {
        "main_model": "SuggestedProject",
        "fields": ["number", "title", "fk_output_type", "fk_track", "fk_difficulty", "fk_sector", "description", "problem", "example", "student_benefits", "community_impact", "suggested_tech", "min_team_size", "max_team_size"]
    },
    "gpms-executed-projects": {
        "main_model": "ExecutedProject",
        "fields": ["title", "fk_branch", "methodologies", "status", "outcome_summary", "recommendations", "final_score"]
    },
    "gpms-teams": {
        "main_model": "ProjectTeam",
        "fields": ["fk_project", "fk_branch", "min_size_at_creation", "capacity_snapshot", "status", "decision_reason"]
    },
    "gpms-team-members": {
        "main_model": "TeamMember",
        "fields": ["fk_team", "fk_student_id", "status", "is_representative"]
    },
    "gpms-join-requests": {
        "main_model": "TeamJoinRequest",
        "fields": ["fk_team", "fk_student_id", "status", "decision_reason"]
    },
    "gpms-withdrawal-requests": {
        "main_model": "TeamWithdrawalRequest",
        "fields": ["fk_team", "fk_member", "reason", "status", "decision_reason"]
    },
    "gpms-team-decisions": {
        "main_model": "TeamDecisionLog",
        "fields": ["fk_team", "decision", "reason", "is_override"]
    },
    "gpms-student-suggestions": {
        "main_model": "StudentSuggestion",
        "fields": ["title", "fk_output_type", "fk_track", "description", "problem", "proposed_solution", "suggested_tech", "status"]
    },
    "gpms-proposals": {
        "main_model": "StudentProposal",
        "fields": ["fk_team", "title", "status", "current_version"]
    },
    "gpms-proposal-versions": {
        "main_model": "ProposalVersion",
        "fields": ["fk_proposal", "version_number", "problem_statement", "proposed_solution", "methodology", "technologies", "work_plan"]
    },
    "gpms-journey-steps": {
        "main_model": "JourneyStep",
        "fields": ["fk_output_type", "title_ar", "title_en", "icon", "short_description", "detailed_explanation", "tips", "examples", "resource_links", "duration", "order", "is_published"]
    },
    "gpms-criteria-sets": {
        "main_model": "CriteriaSet",
        "fields": ["name_ar", "fk_output_type", "version", "is_published"]
    },
    "gpms-selection-criteria": {
        "main_model": "SelectionCriterion",
        "fields": ["fk_set", "name_ar", "name_en", "description", "weight", "questions", "order"]
    },
    "gpms-roadmap-templates": {
        "main_model": "RoadmapTemplate",
        "fields": ["title_ar", "fk_output_type", "fk_track", "is_default"]
    },
    "gpms-yearly-roadmaps": {
        "main_model": "YearlyRoadmap",
        "fields": ["fk_template", "fk_branch", "is_customized"]
    },
    "gpms-shared-services": {
        "main_model": "SharedService",
        "fields": ["name_ar", "name_en", "description", "icon", "is_future", "order"]
    },
    "gpms-output-types": {
        "main_model": "OutputType",
        "fields": ["name_ar", "name_en", "code_prefix", "icon", "color", "description", "order"]
    },
    "gpms-project-tracks": {
        "main_model": "ProjectTrack",
        "fields": ["name_ar", "name_en", "icon", "color", "description", "skills", "career_paths", "why_important"]
    },
    "gpms-difficulty-levels": {
        "main_model": "DifficultyLevel",
        "fields": ["name_ar", "name_en", "color", "description", "order"]
    },
    "gpms-target-sectors": {
        "main_model": "TargetSector",
        "fields": ["name_ar", "name_en", "icon", "color", "description"]
    },
    "gpms-tags": {
        "main_model": "Tag",
        "fields": ["name", "color", "description", "is_active"]
    },
    "gpms-faqs": {
        "main_model": "FAQ",
        "fields": ["fk_category", "question_ar", "question_en", "answer_ar", "answer_en", "is_published", "order"]
    },
    "gpms-system-settings": {
        "main_model": "SystemSetting",
        "fields": ["key", "value", "description"]
    },
    "gpms-audit-logs": {
        "main_model": "AuditLog",
        "fields": ["action", "entity_type", "entity_id", "reason", "ip_address"]
    },
}

for route, config in SCREEN_MODELS_MAP.items():
    try:
        screen = Screen.objects.using('screen').get(route=route)
        json_fields = {
            "main_model": config["main_model"],
            "fields": [{"name": fn} for fn in config["fields"]]
        }
        screen.json_fields = json_fields
        screen.save(using='screen')
        print(f"Updated {route} -> main_model: {config['main_model']} ({len(config['fields'])} fields)")
    except Screen.DoesNotExist:
        print(f"Screen with route {route} not found!")

print("All screens updated successfully!")

