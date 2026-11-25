"""
gpms/apis/reports.py
التقارير الرسمية للجامعات والأقسام وتصدير CSV المتوافق مع Excel العربي (UTF-8 BOM) (P2)
"""
import csv
import io
from django.db.models import Avg, Count, Q
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from OpenSoftCoreV41.usermanager.models.User import User
from OpenSoftCoreV41.usermanager.permissions import CorePermission
from OpenSoftCoreV41.utils.helpers.exceptions import handle_exceptions
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler

from gpms.apis.base import GPMSScopedMVS
from gpms.choices import (
    GPMSRoleChoices,
    TeamStatusChoices,
    MemberStatusChoices,
    ProposalStatusChoices,
    ProgressUpdateStatusChoices,
    GradeRatificationStatusChoices,
    DefenseSessionStatusChoices,
)
from gpms.models import (
    ProjectTeam,
    TeamMember,
    StudentProposal,
    ExecutedProject,
    YearlyRoadmap,
    YearlyRoadmapPhase,
    TeamProgressUpdate,
    SupervisionMeeting,
    DefenseSession,
    TeamGradeRecord,
    StudentIndividualGrade,
)
from gpms.permissions import GPMSAccessControl
from gpms.services import SettingsService, UMSIntegrationBridge


REPORT_ALLOWED_ROLES = [
    GPMSRoleChoices.R01_ADMIN,
    GPMSRoleChoices.R02_MINISTRY,
    GPMSRoleChoices.R03_DATA_ENTRY,
    GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
    GPMSRoleChoices.R05_DEPT_HEAD,
    GPMSRoleChoices.R06_SUPERVISOR,
]


def _resolve_report_scope(request):
    """حل نطاق الفرع والأقسام والدور للمستخدم مع منع الطلاب (R07) والزوار (R08)."""
    user = request.user
    GPMSAccessControl.require_roles(
        user,
        REPORT_ALLOWED_ROLES,
        'التقارير الرسمية محصورة بالمشرفين ورؤساء الأقسام وإدارة الجامعة والإدارة المركزية فقط.',
    )

    is_central = GPMSAccessControl.is_privileged_user(user)
    roles = GPMSAccessControl.get_user_roles(user)
    active_org_id = GPMSScopedMVS._resolve_active_org_id(request, user)

    branch_param = request.query_params.get('branch_id')
    if is_central and branch_param:
        try:
            active_org_id = int(branch_param)
        except (TypeError, ValueError):
            pass

    if is_central and not active_org_id:
        branch_ids = None  # جميع الفروع
    elif active_org_id:
        branch_ids = GPMSScopedMVS._expand_org_with_children(active_org_id)
    else:
        branch_ids = []

    supervisor_emp_id = None
    headed_sections = None

    if not is_central:
        if GPMSAccessControl.is_supervisor_user(user):
            emp = UMSIntegrationBridge.get_employee_by_user(user)
            supervisor_emp_id = emp.employee_id if emp else -1
        elif GPMSRoleChoices.R05_DEPT_HEAD in roles and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles:
            headed_sections = GPMSAccessControl.get_chair_section_ids(user) or [-1]

    return {
        'is_central': is_central,
        'active_org_id': active_org_id,
        'branch_ids': branch_ids,
        'supervisor_emp_id': supervisor_emp_id,
        'headed_sections': headed_sections,
    }


def _build_scoped_querysets(scope):
    teams_qs = ProjectTeam.objects.filter(is_deleted=False).select_related('fk_project', 'fk_branch')
    proposals_qs = StudentProposal.objects.filter(is_deleted=False).select_related('fk_team')
    sessions_qs = DefenseSession.objects.filter(is_deleted=False).select_related('fk_team')
    grades_qs = TeamGradeRecord.objects.filter(is_deleted=False).select_related('fk_team__fk_project', 'fk_scheme')
    student_grades_qs = StudentIndividualGrade.objects.filter(is_deleted=False).select_related(
        'fk_team_grade__fk_team__fk_project', 'fk_team_grade__fk_scheme'
    )
    executed_qs = ExecutedProject.objects.filter(is_deleted=False)

    branch_ids = scope['branch_ids']
    if branch_ids is not None:
        if not branch_ids:
            return (
                teams_qs.none(),
                proposals_qs.none(),
                sessions_qs.none(),
                grades_qs.none(),
                student_grades_qs.none(),
                executed_qs.none(),
            )
        teams_qs = teams_qs.filter(fk_branch_id__in=branch_ids)
        proposals_qs = proposals_qs.filter(fk_team__fk_branch_id__in=branch_ids)
        sessions_qs = sessions_qs.filter(fk_branch_id__in=branch_ids)
        grades_qs = grades_qs.filter(fk_branch_id__in=branch_ids)
        student_grades_qs = student_grades_qs.filter(fk_team_grade__fk_branch_id__in=branch_ids)
        executed_qs = executed_qs.filter(fk_branch_id__in=branch_ids)

    if scope['supervisor_emp_id'] is not None:
        eid = scope['supervisor_emp_id']
        teams_qs = teams_qs.filter(fk_supervisor_employee_id=eid)
        proposals_qs = proposals_qs.filter(fk_team__fk_supervisor_employee_id=eid)
        sessions_qs = sessions_qs.filter(fk_team__fk_supervisor_employee_id=eid)
        grades_qs = grades_qs.filter(fk_team__fk_supervisor_employee_id=eid)
        student_grades_qs = student_grades_qs.filter(fk_team_grade__fk_team__fk_supervisor_employee_id=eid)
        executed_qs = executed_qs.filter(fk_supervisor_employee_id=eid)
    elif scope['headed_sections'] is not None:
        secs = scope['headed_sections']
        teams_qs = teams_qs.filter(Q(fk_section_id__in=secs) | Q(status=TeamStatusChoices.PENDING_SECTION))
        proposals_qs = proposals_qs.filter(fk_team__fk_section_id__in=secs)
        sessions_qs = sessions_qs.filter(fk_team__fk_section_id__in=secs)
        grades_qs = grades_qs.filter(fk_team__fk_section_id__in=secs)
        student_grades_qs = student_grades_qs.filter(fk_team_grade__fk_team__fk_section_id__in=secs)
        executed_qs = executed_qs.filter(fk_section_id__in=secs)

    return teams_qs, proposals_qs, sessions_qs, grades_qs, student_grades_qs, executed_qs


def _build_report_data(scope):
    teams_qs, proposals_qs, sessions_qs, grades_qs, student_grades_qs, executed_qs = _build_scoped_querysets(scope)

    active_org_id = scope['active_org_id']
    branch_ids = scope['branch_ids']
    max_teams_limit = SettingsService.get_max_teams_per_supervisor(branch_id=active_org_id)
    default_year = SettingsService.get_current_academic_year_id(branch_id=active_org_id)
    registry = UMSIntegrationBridge._get_custom_registry()
    sections_map = UMSIntegrationBridge.get_sections_map()
    specs_map = UMSIntegrationBridge.get_specializations_map()
    supervisor_counts = UMSIntegrationBridge.get_supervisor_active_team_counts()

    users_qs = (
        User.objects.filter(is_active=True)
        .select_related('fk_organization', 'fk_user_type')
        .prefetch_related('groups')
        .order_by('id')
    )
    if branch_ids is not None:
        users_qs = users_qs.filter(fk_organization_id__in=branch_ids) if branch_ids else users_qs.none()

    active_student_ids = set(
        TeamMember.objects.filter(
            status=MemberStatusChoices.ACTIVE,
            is_deleted=False,
            fk_team__is_deleted=False,
        ).values_list('fk_student_id', flat=True)
    )

    unassigned_students = []
    supervisor_workload = []

    for u in users_qs:
        u_groups = UMSIntegrationBridge._get_user_active_group_names(u)
        u_is_student = (
            getattr(u, 'fk_user_type_id', None) == 2
            or (getattr(getattr(u, 'fk_user_type', None), 'name_en', '') or '').lower() == 'student'
            or 'gpms students' in u_groups
            or 'مجموعة الطلاب' in u_groups
        )
        if u_is_student:
            if scope['supervisor_emp_id'] is not None:
                continue
            stu = UMSIntegrationBridge._build_student_dto_from_user(
                u,
                registry=registry,
                sections_map=sections_map,
                specs_map=specs_map,
                default_year=default_year,
            )
            if not stu or not stu.is_eligible_status:
                continue
            if scope['headed_sections'] is not None and stu.section_id not in scope['headed_sections']:
                continue
            if stu.student_id not in active_student_ids:
                unassigned_students.append({
                    'student_id': stu.student_id,
                    'full_name_ar': stu.full_name_ar,
                    'academic_no': stu.academic_no,
                    'branch_id': stu.branch_id,
                    'branch_name': stu.branch_name,
                    'section_id': stu.section_id,
                    'section_name': stu.section_name,
                    'specialization_name': stu.specialization_name,
                    'level_number': stu.level_number,
                })
        else:
            emp = UMSIntegrationBridge._build_employee_dto(
                u, registry=registry, sections_map=sections_map
            )
            if not emp or not emp.is_supervisor_eligible:
                continue
            if scope['supervisor_emp_id'] is not None and emp.employee_id != scope['supervisor_emp_id']:
                continue
            if scope['headed_sections'] is not None and emp.section_id not in scope['headed_sections']:
                continue
            active_count = supervisor_counts.get(emp.employee_id, 0)
            util_pct = round((active_count / max_teams_limit) * 100, 1) if max_teams_limit else 0.0
            supervisor_workload.append({
                'employee_id': emp.employee_id,
                'full_name_ar': emp.full_name_ar,
                'section_id': emp.section_id,
                'section_name': emp.section_name,
                'active_teams_count': active_count,
                'max_teams_limit': max_teams_limit,
                'utilization_pct': util_pct,
                'is_overloaded': active_count >= max_teams_limit,
            })

    # الفرق المتأخرة أو المتعثرة (at-risk meetings / late progress updates / overdue roadmap phases with 0 approved updates)
    today = timezone.now().date()
    active_teams = list(
        teams_qs.filter(status__in=[TeamStatusChoices.APPROVED, TeamStatusChoices.IN_PROGRESS])
    )
    active_team_ids = [t.id for t in active_teams]

    at_risk_meetings_map = {}
    for mtg in SupervisionMeeting.objects.filter(
        fk_team_id__in=active_team_ids, is_at_risk=True, is_deleted=False
    ).order_by('-meeting_date'):
        at_risk_meetings_map.setdefault(mtg.fk_team_id, mtg.at_risk_reason or 'تنبيه تعثر مسجل من المشرف')

    late_updates_team_ids = set()
    approved_phase_pairs = set()
    for upd in TeamProgressUpdate.objects.filter(
        fk_team_id__in=active_team_ids, is_deleted=False
    ).select_related('fk_yearly_roadmap_phase'):
        if upd.status == ProgressUpdateStatusChoices.APPROVED:
            approved_phase_pairs.add((upd.fk_team_id, upd.fk_yearly_roadmap_phase_id))
        phase = upd.fk_yearly_roadmap_phase
        if phase and phase.end_date and upd.created_at:
            sub_date = upd.created_at.date() if hasattr(upd.created_at, 'date') else upd.created_at
            if sub_date > phase.end_date:
                late_updates_team_ids.add(upd.fk_team_id)

    overdue_phases = list(
        YearlyRoadmapPhase.objects.filter(
            is_deleted=False,
            fk_yearly_roadmap__is_deleted=False,
            end_date__isnull=False,
            end_date__lt=today,
        ).select_related('fk_yearly_roadmap')
    )

    delayed_or_at_risk_teams = []
    for team in active_teams:
        reasons = []
        if team.id in at_risk_meetings_map:
            reasons.append(f'تنبيه تعثر: {at_risk_meetings_map[team.id]}')
        if team.id in late_updates_team_ids:
            reasons.append('تقديم تحديثات تقدم متأخرة عن الموعد')

        team_overdue = [
            p for p in overdue_phases
            if p.fk_yearly_roadmap.fk_academic_year_id == team.fk_academic_year_id
            and (p.fk_yearly_roadmap.fk_branch_id is None or p.fk_yearly_roadmap.fk_branch_id == team.fk_branch_id)
            and (team.id, p.id) not in approved_phase_pairs
        ]
        if team_overdue:
            reasons.append(f'مراحل خارطة متأخرة بدون تحديث معتمد ({len(team_overdue)})')

        if reasons:
            sup_dto = UMSIntegrationBridge.get_employee_by_id(team.fk_supervisor_employee_id) if team.fk_supervisor_employee_id else None
            delayed_or_at_risk_teams.append({
                'team_id': team.id,
                'project_title': team.fk_project.title if team.fk_project else '',
                'branch_name': team.fk_branch.name_ar if team.fk_branch else '',
                'status': team.status,
                'status_label': team.get_status_display(),
                'supervisor_name': sup_dto.full_name_ar if sup_dto else 'غير معين',
                'reasons': reasons,
            })

    # ملخص الفصل / السنة الأكاديمية
    teams_status_map = {str(choice.name).lower(): 0 for choice in TeamStatusChoices}
    for row in teams_qs.values('status').annotate(c=Count('id')):
        try:
            key = TeamStatusChoices(row['status']).name.lower()
            teams_status_map[key] = row['c']
        except ValueError:
            pass

    proposals_status_map = {str(choice.name).lower(): 0 for choice in ProposalStatusChoices}
    for row in proposals_qs.values('status').annotate(c=Count('id')):
        try:
            key = ProposalStatusChoices(row['status']).name.lower()
            proposals_status_map[key] = row['c']
        except ValueError:
            pass

    ratified_grades_qs = grades_qs.filter(status=GradeRatificationStatusChoices.RATIFIED)
    ratified_student_grades_qs = student_grades_qs.filter(
        fk_team_grade__status=GradeRatificationStatusChoices.RATIFIED,
        final_score__isnull=False,
    )
    avg_val = ratified_student_grades_qs.aggregate(avg=Avg('final_score'))['avg']
    total_graded_students = ratified_student_grades_qs.count()
    passed_students = ratified_student_grades_qs.filter(is_passed=True).count()
    pass_rate = round((passed_students / total_graded_students) * 100, 1) if total_graded_students else None

    term_summary = {
        'teams_total': teams_qs.count(),
        'teams_by_status': teams_status_map,
        'proposals_total': proposals_qs.count(),
        'proposals_by_status': proposals_status_map,
        'defense_sessions_count': sessions_qs.count(),
        'defense_sessions_completed': sessions_qs.filter(status=DefenseSessionStatusChoices.COMPLETED).count(),
        'defense_sessions_scheduled': sessions_qs.filter(status=DefenseSessionStatusChoices.SCHEDULED).count(),
        'ratified_team_grades_count': ratified_grades_qs.count(),
        'ratified_student_grades_count': total_graded_students,
        'average_grade': round(float(avg_val), 2) if avg_val is not None else None,
        'pass_rate_pct': pass_rate,
        'executed_projects_count': executed_qs.count(),
    }

    return {
        'unassigned_students': unassigned_students,
        'supervisor_workload': supervisor_workload,
        'delayed_or_at_risk_teams': delayed_or_at_risk_teams,
        'term_summary': term_summary,
        '_querysets': {
            'teams': teams_qs,
            'student_grades': student_grades_qs,
        },
    }


class GPMSReportsSummaryAPIView(APIView):
    """GET /gpms/reports/summary/ — تقرير شامل مفلتر حسب النطاق والدور"""
    permission_classes = [IsAuthenticated, CorePermission]

    @handle_exceptions
    def get(self, request):
        scope = _resolve_report_scope(request)
        report = _build_report_data(scope)
        report.pop('_querysets', None)
        return ResponseHandler.success(data=report)


class GPMSReportsExportCSVAPIView(APIView):
    """GET /gpms/reports/export-csv/?report_type=teams|supervisors|unassigned|grades"""
    permission_classes = [IsAuthenticated, CorePermission]

    @handle_exceptions
    def get(self, request):
        scope = _resolve_report_scope(request)
        report_type = (request.query_params.get('report_type') or 'teams').strip().lower()
        if report_type not in ('teams', 'supervisors', 'unassigned', 'grades'):
            raise ValidationException('نوع التقرير غير صالح. القيم المسموحة: teams, supervisors, unassigned, grades.')

        report = _build_report_data(scope)
        querysets = report.pop('_querysets')

        buf = io.StringIO()
        buf.write('\ufeff')  # UTF-8 BOM لتوافق Excel العربي الكامل
        writer = csv.writer(buf)

        if report_type == 'teams':
            writer.writerow(['رقم الفريق', 'المشروع', 'الجامعة/الفرع', 'الحالة', 'المشرف الأكاديمي', 'الأعضاء النشطون', 'السعة'])
            for t in querysets['teams']:
                sup = UMSIntegrationBridge.get_employee_by_id(t.fk_supervisor_employee_id) if t.fk_supervisor_employee_id else None
                writer.writerow([
                    t.id,
                    t.fk_project.title if t.fk_project else '',
                    t.fk_branch.name_ar if t.fk_branch else '',
                    t.get_status_display(),
                    sup.full_name_ar if sup else '',
                    t.active_members_count,
                    t.capacity_snapshot,
                ])

        elif report_type == 'supervisors':
            writer.writerow(['معرف المشرف', 'اسم المشرف', 'القسم', 'الفرق النشطة', 'الحد الأقصى', 'نسبة العبء %', 'مكتمل العبء'])
            for s in report['supervisor_workload']:
                writer.writerow([
                    s['employee_id'],
                    s['full_name_ar'],
                    s['section_name'],
                    s['active_teams_count'],
                    s['max_teams_limit'],
                    s['utilization_pct'],
                    'نعم' if s['is_overloaded'] else 'لا',
                ])

        elif report_type == 'unassigned':
            writer.writerow(['معرف الطالب', 'الاسم الكامل', 'الرقم الأكاديمي', 'الكلية/الفرع', 'القسم', 'التخصص', 'المستوى'])
            for st in report['unassigned_students']:
                writer.writerow([
                    st['student_id'],
                    st['full_name_ar'],
                    st['academic_no'],
                    st['branch_name'],
                    st['section_name'],
                    st['specialization_name'],
                    st['level_number'],
                ])

        elif report_type == 'grades':
            writer.writerow([
                'رقم الفريق', 'المشروع', 'معرف الطالب', 'اسم الطالب',
                'المشرف', 'النصفي', 'المناقشة', 'التعديل الفردي',
                'الدرجة النهائية', 'التقدير', 'الحالة', 'اعتماد السجل'
            ])
            for sg in querysets['student_grades']:
                stu = UMSIntegrationBridge.get_student_by_id(sg.fk_student_id)
                tg = sg.fk_team_grade
                writer.writerow([
                    tg.fk_team_id,
                    tg.fk_team.fk_project.title if tg.fk_team and tg.fk_team.fk_project else '',
                    sg.fk_student_id,
                    stu.full_name_ar if stu else f'#{sg.fk_student_id}',
                    sg.supervisor_score if sg.supervisor_score is not None else '',
                    sg.midterm_score if sg.midterm_score is not None else '',
                    sg.defense_score if sg.defense_score is not None else '',
                    sg.individual_adjustment,
                    sg.final_score if sg.final_score is not None else '',
                    sg.letter_grade,
                    'ناجح' if sg.is_passed else 'راسب',
                    tg.get_status_display(),
                ])

        response = HttpResponse(buf.getvalue(), content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = f'attachment; filename="gpms_{report_type}_report.csv"'
        return response
