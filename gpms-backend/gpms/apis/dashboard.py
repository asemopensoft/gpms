"""
gpms/apis/dashboard.py
لوحة تحكم GPMS ونقطة استعلام المراجع الأكاديمية من UMS (UMSLookupsAPIView)
بالاعتماد المباشر على موديلات نظام الجامعات (UMS) عبر Django ORM.
"""
from django.db.models import Count, Q
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from OpenSoftCoreV41.usermanager.permissions import CorePermission
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.common.models.Branch import Organization

from academic_affairs.models.Level import Level
from employee_affairs.models.Department import Department
from employee_affairs.models.Employee import Employee
from student_affairs.models.Student import Student
from student_affairs.models.StudentBatch import StudentBatch
from system_management.choices.choices import LevelChoice, StudentStatusChoice
from system_management.models.AcademicYear import AcademicYear
from system_management.models.Section import Section
from system_management.models.Specialization import Specialization

from gpms.permissions import GPMSAccessControl
from gpms.serializers.base import format_user_name
from gpms.models import (
    SuggestedProject,
    SuggestedProjectRevision,
    ProjectTeam,
    StudentProposal,
    ExecutedProject,
    TeamJoinRequest,
    TeamWithdrawalRequest,
    TeamProgressUpdate,
    ContactInquiry,
    ProjectTrack,
)
from gpms.choices import (
    GPMSRoleChoices,
    TeamStatusChoices,
    ProposalStatusChoices,
    ExecutedProjectStatusChoices,
    PublicationStatusChoices,
    RevisionReviewStatusChoices,
    JoinRequestStatusChoices,
    WithdrawalRequestStatusChoices,
    ProgressUpdateStatusChoices,
)
from gpms.services import ALLOWED_STUDENT_STATUSES, SettingsService


_LEVEL_LABELS_AR = {
    1: "المستوى الأول",
    2: "المستوى الثاني",
    3: "المستوى الثالث",
    4: "المستوى الرابع",
    5: "المستوى الخامس",
    6: "المستوى السادس",
    7: "المستوى السابع",
    8: "المستوى الثامن",
}
_LEVEL_LABELS_EN = {i: f"Level {i}" for i in range(1, 9)}


def _is_student_user(user) -> bool:
    """فحص إن كان المستخدم طالباً بناءً على Core عبر GPMSAccessControl"""
    return GPMSAccessControl.is_student_user(user)


def _is_supervisor_user(user) -> bool:
    """فحص إن كان المستخدم مشرفاً أكاديمياً بناءً على Core عبر GPMSAccessControl"""
    return GPMSAccessControl.is_supervisor_user(user)


def _is_privileged_user(user) -> bool:
    """سوبريوزر أو مدير مركزي — يرى كل شيء"""
    return GPMSAccessControl.is_privileged_user(user)


def _serialize_user_roles(user):
    roles_set = GPMSAccessControl.get_user_roles(user)
    labels = dict(GPMSRoleChoices.choices)
    codes = sorted(roles_set)
    items = [{'code': code, 'label': str(labels.get(code, code))} for code in codes]
    return items, codes


def _build_student_record(stu: Student, sb: StudentBatch, default_year: int) -> dict:
    """بناء سجل عرض الطالب الموحد مباشرة من موديلات student_affairs."""
    spec = None
    if sb and getattr(sb, 'fk_batch', None) and getattr(sb.fk_batch, 'fk_specialization', None):
        spec = sb.fk_batch.fk_specialization
    elif getattr(stu, 'fk_coordinations_specialization', None):
        spec = stu.fk_coordinations_specialization

    sec = getattr(spec, 'fk_section', None) if spec else None
    col = getattr(spec, 'fk_college', None) or (getattr(sec, 'fk_college', None) if sec else None)
    user = getattr(stu, 'fk_user', None)

    branch_obj = (
        (sb.fk_branch if sb and sb.fk_branch_id else None)
        or (col.fk_branch if col and col.fk_branch_id else None)
        or (user.fk_organization if user and user.fk_organization_id else None)
    )
    lvl_obj = sb.fk_current_level if sb and sb.fk_current_level_id else None
    level_number = int(lvl_obj.level) if lvl_obj and lvl_obj.level else 0

    status_val = int(sb.student_status) if sb else int(StudentStatusChoice.ACTIVE)
    try:
        status_label = str(StudentStatusChoice(status_val).label)
    except ValueError:
        status_label = 'غير معروف'

    acad_no = (
        ((sb.academic_no or '').strip() if sb else '')
        or (stu.academice_no or '').strip()
        or f"{default_year or 1}{stu.id:04d}"
    )

    return {
        'student_id': stu.id,
        'user_id': stu.fk_user_id,
        'username': user.username if user else f'student_{stu.id}',
        'full_name_ar': stu.full_name_ar or (user.username if user else f'طالب #{stu.id}'),
        'academic_no': acad_no,
        'student_batch_id': sb.id if sb else 0,
        'branch_id': branch_obj.id if branch_obj else 0,
        'branch_name': branch_obj.name_ar if branch_obj else '',
        'section_id': sec.id if sec else 0,
        'section_name': sec.name_ar if sec else '',
        'specialization_id': spec.id if spec else 0,
        'specialization_name': spec.name_ar if spec else '',
        'level_number': level_number,
        'status_label': status_label,
        'is_eligible': status_val in ALLOWED_STUDENT_STATUSES,
    }


class GPMSDashboardAPIView(APIView):
    """لوحة معلومات رئيسية لـ GPMS مع إحصائيات مجمّعة ومحسّنة الأداء ومفلترة حسب نطاق المستخدم ودوره"""
    permission_classes = [IsAuthenticated, CorePermission]

    def get(self, request):
        from .base import GPMSScopedMVS
        user = request.user
        active_org_id = GPMSScopedMVS._resolve_active_org_id(request, user)
        branch_ids = GPMSScopedMVS._expand_org_with_children(active_org_id) if active_org_id else []
        is_central = _is_privileged_user(user)
        roles_list, role_codes = _serialize_user_roles(user)
        roles_set = set(role_codes)

        projects_qs = SuggestedProject.objects.filter(is_deleted=False)
        teams_qs = ProjectTeam.objects.filter(is_deleted=False)
        proposals_qs = StudentProposal.objects.filter(is_deleted=False)
        executed_qs = ExecutedProject.objects.filter(is_deleted=False)
        join_req_qs = TeamJoinRequest.objects.filter(is_deleted=False)
        withdrawal_req_qs = TeamWithdrawalRequest.objects.filter(is_deleted=False)
        progress_qs = TeamProgressUpdate.objects.filter(is_deleted=False)
        revisions_qs = SuggestedProjectRevision.objects.filter(is_deleted=False)
        inquiries_qs = ContactInquiry.objects.filter(is_deleted=False)

        if not is_central:
            if not branch_ids:
                teams_qs = teams_qs.none()
                proposals_qs = proposals_qs.none()
                executed_qs = executed_qs.none()
                join_req_qs = join_req_qs.none()
                withdrawal_req_qs = withdrawal_req_qs.none()
                progress_qs = progress_qs.none()
            else:
                teams_qs = teams_qs.filter(fk_branch_id__in=branch_ids)
                proposals_qs = proposals_qs.filter(fk_team__fk_branch_id__in=branch_ids)
                executed_qs = executed_qs.filter(fk_branch_id__in=branch_ids)
                join_req_qs = join_req_qs.filter(fk_team__fk_branch_id__in=branch_ids)
                withdrawal_req_qs = withdrawal_req_qs.filter(fk_team__fk_branch_id__in=branch_ids)
                progress_qs = progress_qs.filter(fk_team__fk_branch_id__in=branch_ids)

            if _is_supervisor_user(user):
                emp = GPMSAccessControl.get_employee_for_user(user)
                if emp:
                    teams_qs = teams_qs.filter(fk_supervisor_employee_id=emp.id)
                    proposals_qs = proposals_qs.filter(fk_team__fk_supervisor_employee_id=emp.id)
                    join_req_qs = join_req_qs.filter(fk_team__fk_supervisor_employee_id=emp.id)
                    withdrawal_req_qs = withdrawal_req_qs.filter(fk_team__fk_supervisor_employee_id=emp.id)
                    progress_qs = progress_qs.filter(fk_team__fk_supervisor_employee_id=emp.id)
                else:
                    teams_qs = teams_qs.none()
                    proposals_qs = proposals_qs.none()
                    join_req_qs = join_req_qs.none()
                    withdrawal_req_qs = withdrawal_req_qs.none()
                    progress_qs = progress_qs.none()
            elif GPMSRoleChoices.R05_DEPT_HEAD in roles_set and GPMSRoleChoices.R04_UNIVERSITY_ADMIN not in roles_set:
                headed_sections = GPMSAccessControl.get_chair_section_ids(user)
                if headed_sections:
                    teams_qs = teams_qs.filter(
                        Q(fk_section_id__in=headed_sections) | Q(status=TeamStatusChoices.PENDING_SECTION)
                    )
                    proposals_qs = proposals_qs.filter(fk_team__fk_section_id__in=headed_sections)
                    join_req_qs = join_req_qs.filter(fk_team__fk_section_id__in=headed_sections)
                    withdrawal_req_qs = withdrawal_req_qs.filter(fk_team__fk_section_id__in=headed_sections)
                    progress_qs = progress_qs.filter(fk_team__fk_section_id__in=headed_sections)
                else:
                    teams_qs = teams_qs.none()
                    proposals_qs = proposals_qs.none()
                    join_req_qs = join_req_qs.none()
                    withdrawal_req_qs = withdrawal_req_qs.none()
                    progress_qs = progress_qs.none()

        # توزيع المشاريع حسب المسارات الإرشادية (حقيقي من قاعدة البيانات)
        tracks_breakdown = list(
            ProjectTrack.objects.filter(is_deleted=False)
            .annotate(
                projects_count=Count(
                    'projects',
                    filter=Q(projects__is_deleted=False)),
                published_count=Count(
                    'projects',
                    filter=Q(
                        projects__is_deleted=False,
                        projects__publication_status=PublicationStatusChoices.PUBLISHED)))
            .values('id', 'name_ar', 'name_en', 'color', 'projects_count', 'published_count')
        )

        # QA-020: دمج الاستعلامات إلى aggregate() سريعة
        projects_agg = projects_qs.aggregate(
            total=Count('id'),
            draft=Count('id', filter=Q(publication_status=PublicationStatusChoices.DRAFT)),
            published=Count('id', filter=Q(publication_status=PublicationStatusChoices.PUBLISHED, is_published=True)),
            pending_review=Count('id', filter=Q(publication_status=PublicationStatusChoices.PENDING_REVIEW)),
            changes_requested=Count('id', filter=Q(publication_status=PublicationStatusChoices.CHANGES_REQUESTED)),
        )
        teams_agg = teams_qs.aggregate(
            total=Count('id'),
            forming=Count('id', filter=Q(status=TeamStatusChoices.FORMING)),
            pending_section=Count('id', filter=Q(status=TeamStatusChoices.PENDING_SECTION)),
            pending_approval=Count('id', filter=Q(status=TeamStatusChoices.PENDING_APPROVAL)),
            approved=Count('id', filter=Q(status=TeamStatusChoices.APPROVED)),
            in_progress=Count('id', filter=Q(status=TeamStatusChoices.IN_PROGRESS)),
            completed=Count('id', filter=Q(status=TeamStatusChoices.COMPLETED)),
            rejected=Count('id', filter=Q(status=TeamStatusChoices.REJECTED)),
        )
        proposals_agg = proposals_qs.aggregate(
            total=Count('id'),
            waiting_team_approval=Count('id', filter=Q(status=ProposalStatusChoices.WAITING_TEAM_APPROVAL)),
            pending_supervisor=Count('id', filter=Q(status=ProposalStatusChoices.PENDING_SUPERVISOR_REVIEW)),
            changes_requested=Count('id', filter=Q(status=ProposalStatusChoices.CHANGES_REQUESTED)),
            pending_head=Count('id', filter=Q(status=ProposalStatusChoices.PENDING_HEAD_DECISION)),
            final_approved=Count('id', filter=Q(status=ProposalStatusChoices.FINAL_APPROVED)),
            rejected=Count('id', filter=Q(status=ProposalStatusChoices.REJECTED)),
            blocked_team_rejected=Count('id', filter=Q(status=ProposalStatusChoices.BLOCKED_TEAM_REJECTED)),
        )
        executed_agg = executed_qs.aggregate(
            total=Count('id'),
            active=Count('id', filter=Q(status=ExecutedProjectStatusChoices.ACTIVE)),
            completed=Count('id', filter=Q(status=ExecutedProjectStatusChoices.COMPLETED)),
        )

        pending_join = join_req_qs.filter(status=JoinRequestStatusChoices.PENDING).count()
        pending_withdrawal = withdrawal_req_qs.filter(status=WithdrawalRequestStatusChoices.PENDING).count()
        pending_inquiries = inquiries_qs.filter(status='pending').count()
        pending_progress = progress_qs.filter(status=ProgressUpdateStatusChoices.PENDING_REVIEW).count()
        pending_revisions = revisions_qs.filter(review_status=RevisionReviewStatusChoices.PENDING).count()

        # بناء قائمة المهام المخصصة حسب دور المستخدم
        if is_central:
            action_queue = {
                'role': GPMSRoleChoices.R01_ADMIN if GPMSRoleChoices.R01_ADMIN in roles_set else GPMSRoleChoices.R02_MINISTRY,
                'pending_publications': projects_agg['pending_review'],
                'pending_revisions': pending_revisions,
                'pending_inquiries': pending_inquiries,
                'executed_projects': executed_agg['total'],
            }
        elif GPMSRoleChoices.R05_DEPT_HEAD in roles_set:
            action_queue = {
                'role': GPMSRoleChoices.R05_DEPT_HEAD,
                'teams_awaiting_approval': teams_agg['pending_approval'],
                'proposals_awaiting_decision': proposals_agg['pending_head'],
                'pending_requests': pending_join + pending_withdrawal,
            }
        elif GPMSRoleChoices.R06_SUPERVISOR in roles_set:
            action_queue = {
                'role': GPMSRoleChoices.R06_SUPERVISOR,
                'my_teams': teams_agg['approved'] + teams_agg['in_progress'],
                'pending_proposals': proposals_agg['pending_supervisor'],
                'pending_progress': pending_progress,
            }
        elif GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles_set:
            action_queue = {
                'role': GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
                'teams_pending_section': teams_agg['pending_section'],
                'pending_publications': projects_agg['pending_review'],
                'pending_inquiries': pending_inquiries,
                'executed_projects': executed_agg['total'],
            }
        else:
            action_queue = {
                'role': role_codes[0] if role_codes else GPMSRoleChoices.R08_VISITOR,
                'draft_projects': projects_agg['draft'],
                'pending_publications': projects_agg['pending_review'],
                'changes_requested_projects': projects_agg['changes_requested'],
            }

        data = {
            'user_context': {
                'user_id': user.id,
                'username': user.username,
                'full_name': format_user_name(user),
                'is_central': is_central,
                'branch_ids': branch_ids,
                'roles': roles_list,
                'role_codes': role_codes,
            },
            'action_queue': action_queue,
            'projects': projects_agg,
            'teams': teams_agg,
            'proposals': proposals_agg,
            'executed_projects': executed_agg,
            'pending_join_requests': pending_join,
            'pending_withdrawal_requests': pending_withdrawal,
            'pending_inquiries': pending_inquiries,
            'tracks_breakdown': tracks_breakdown,
        }
        return ResponseHandler.success(data=data)


class UMSLookupsAPIView(APIView):
    """
    نقطة استعلام موحدة لتزويد واجهة GPMS بجميع المراجع الأكاديمية من UMS
    مباشرة من جداول النظام (الأقسام، التخصصات، المستويات، السنوات، الطلاب، المشرفين)
    مع حماية خصوصية بيانات الطلاب (PII) ومنع N+1 وسقف 500 مستخدم.
    """
    permission_classes = [IsAuthenticated, CorePermission]

    @staticmethod
    def _parse_int_param(request, name):
        raw = request.query_params.get(name)
        if raw in (None, ''):
            return None
        try:
            return int(raw)
        except (TypeError, ValueError):
            return None

    def get(self, request):
        from .base import GPMSScopedMVS
        user = request.user
        is_central = _is_privileged_user(user)
        is_student = _is_student_user(user)
        roles_list, role_codes = _serialize_user_roles(user)

        active_org_id = GPMSScopedMVS._resolve_active_org_id(request, user)
        branch_param = self._parse_int_param(request, 'branch_id')
        if is_central and branch_param:
            active_org_id = branch_param

        allowed_branch_ids = set(GPMSScopedMVS._expand_org_with_children(active_org_id)) if active_org_id else set()
        # المركزي يرى جميع الفروع ما لم يختر فرعاً محدداً؛ غير المركزي مقيد بنطاق مؤسسته وفروعها للأدنى فقط
        if is_central and not branch_param:
            scope_branch_ids = None
        else:
            scope_branch_ids = sorted(allowed_branch_ids)

        search_q = (request.query_params.get('search') or '').strip() or None
        filter_section_id = self._parse_int_param(request, 'section_id')
        filter_spec_id = self._parse_int_param(request, 'specialization_id')
        filter_level_no = self._parse_int_param(request, 'level_number')

        # 1. الأقسام العلمية (system_management.Section)
        all_sections_objs = list(
            Section.objects.filter(is_deleted=False).select_related('fk_college').order_by('id')
        )
        sections_qs_objs = all_sections_objs
        if scope_branch_ids is not None:
            if not scope_branch_ids:
                sections_qs_objs = []
            else:
                scope_set = set(scope_branch_ids)
                sections_qs_objs = [
                    s for s in all_sections_objs
                    if not getattr(s.fk_college, 'fk_branch_id', None)
                    or s.fk_college.fk_branch_id in scope_set
                ]

        sections = [
            {
                'id': s.id,
                'name_ar': s.name_ar,
                'name_en': s.name_en or '',
                'code': s.section_code or f'SEC-{s.id}',
                'college_id': s.fk_college_id,
                'branch_id': s.fk_college.fk_branch_id if s.fk_college else None,
                'college_name': s.fk_college.name_ar if s.fk_college else '',
            }
            for s in sections_qs_objs
        ]

        # 2. التخصصات الأكاديمية (system_management.Specialization)
        specs_qs = Specialization.objects.filter(is_deleted=False).select_related(
            'fk_college', 'fk_section'
        ).order_by('id')
        if scope_branch_ids is not None:
            if scope_branch_ids:
                specs_qs = specs_qs.filter(
                    Q(fk_college__fk_branch_id__in=scope_branch_ids)
                    | Q(fk_college__fk_branch_id__isnull=True)
                )
            else:
                specs_qs = specs_qs.none()

        specializations = []
        for sp in specs_qs:
            col = getattr(sp, 'fk_college', None)
            specializations.append({
                'id': sp.id,
                'name_ar': sp.name_ar,
                'name_en': sp.name_en or '',
                'code': sp.specialization_code or f'SPEC-{sp.id}',
                'section_id': sp.fk_section_id,
                'college_id': sp.fk_college_id,
                'branch_id': col.fk_branch_id if col else None,
                'college_name': col.name_ar if col else '',
                'number_of_levels': int(sp.number_of_levels or 4),
                'start_from_level': int(sp.start_from_level or 1),
            })

        # 3. المستويات الدراسية (Specialization + academic_affairs.Level)
        level_numbers = set()
        for sp_item in specializations:
            if filter_spec_id and sp_item['id'] != filter_spec_id:
                continue
            start_l = max(1, sp_item['start_from_level'])
            max_l = min(8, sp_item['number_of_levels'])
            for n in range(start_l, max_l + 1):
                level_numbers.add(n)

        lvl_qs = Level.objects.filter(is_deleted=False)
        if filter_spec_id:
            lvl_qs = lvl_qs.filter(fk_batch__fk_specialization_id=filter_spec_id)
        if scope_branch_ids is not None:
            if scope_branch_ids:
                lvl_qs = lvl_qs.filter(
                    Q(fk_batch__fk_specialization__fk_college__fk_branch_id__in=scope_branch_ids)
                    | Q(fk_batch__fk_specialization__fk_college__fk_branch_id__isnull=True)
                )
            else:
                lvl_qs = lvl_qs.none()
        for lvl_no in lvl_qs.values_list('level', flat=True).distinct():
            if lvl_no and 1 <= int(lvl_no) <= 8:
                level_numbers.add(int(lvl_no))
        if not level_numbers:
            level_numbers = {int(c.value) for c in LevelChoice}

        levels = [
            {
                'level_number': n,
                'name_ar': _LEVEL_LABELS_AR.get(n, f'المستوى {n}'),
                'name_en': _LEVEL_LABELS_EN.get(n, f'Level {n}'),
            }
            for n in sorted(level_numbers)
        ]

        # 4. السنوات الأكاديمية (system_management.AcademicYear)
        academic_years = [
            {'id': ay.id, 'label': str(ay.year_m)}
            for ay in AcademicYear.objects.filter(is_deleted=False).order_by('-id')
        ]
        default_year = SettingsService.get_current_academic_year_id(branch_id=active_org_id)
        max_teams_limit = SettingsService.get_max_teams_per_supervisor(branch_id=active_org_id)

        # 5. عدد الفرق النشطة لكل مشرف (استعلام واحد مجمّع)
        sup_count_rows = (
            ProjectTeam.objects.filter(
                is_deleted=False,
                fk_supervisor_employee__isnull=False,
                status__in=[TeamStatusChoices.APPROVED, TeamStatusChoices.IN_PROGRESS],
            )
            .values('fk_supervisor_employee_id')
            .annotate(active_count=Count('id'))
        )
        supervisor_counts = {
            int(row['fk_supervisor_employee_id']): int(row['active_count'])
            for row in sup_count_rows
        }

        # 6. المشرفون الأكاديميون المؤهلون (employee_affairs.Employee)
        emp_qs = Employee.objects.filter(is_deleted=False).select_related(
            'fk_user__fk_organization',
            'fk_user__fk_user_type',
            'fk_department',
            'fk_job_type',
            'fk_rank_type',
        ).prefetch_related('fk_user__groups').order_by('id')

        if scope_branch_ids is not None:
            if scope_branch_ids:
                emp_qs = emp_qs.filter(
                    Q(fk_department__fk_organization_id__in=scope_branch_ids)
                    | Q(fk_department__fk_organization_id__isnull=True, fk_user__fk_organization_id__in=scope_branch_ids)
                )
            else:
                emp_qs = emp_qs.none()

        if search_q:
            emp_qs = emp_qs.filter(
                Q(name_ar__icontains=search_q)
                | Q(name_en__icontains=search_q)
                | Q(fk_user__username__icontains=search_q)
            )

        emps = list(emp_qs)
        emp_ids = [e.id for e in emps]
        managed_emp_ids = set(
            Department.objects.filter(
                fk_employee_manager_id__in=emp_ids,
                is_deleted=False,
            ).values_list('fk_employee_manager_id', flat=True)
        ) if emp_ids else set()

        supervisors = []
        for emp in emps:
            if not GPMSAccessControl.is_employee_supervisor_eligible(emp):
                continue
            br_id = GPMSAccessControl.get_employee_branch_id(emp)
            dept = getattr(emp, 'fk_department', None)
            sec_obj = GPMSAccessControl.match_section_for_department(
                dept.name_ar if dept else None, br_id, sections_cache=all_sections_objs
            )
            sec_id = sec_obj.id if sec_obj else None
            if filter_section_id and sec_id != filter_section_id:
                continue
            u = getattr(emp, 'fk_user', None)
            group_names = GPMSAccessControl._get_active_group_names(u)
            is_dept_head = (
                emp.id in managed_emp_ids
                or bool(group_names.intersection({'r05', 'gpms department heads', 'مجموعة رؤساء الأقسام'}))
            )
            item = {
                'employee_id': emp.id,
                'user_id': emp.fk_user_id,
                'full_name_ar': emp.name_ar or format_user_name(u),
                'section_id': sec_id,
                'section_name': sec_obj.name_ar if sec_obj else '',
                'is_department_head': is_dept_head,
                'active_teams_count': supervisor_counts.get(emp.id, 0),
                'max_teams_limit': max_teams_limit,
            }
            if not is_student:
                item['username'] = u.username if u else f'emp_{emp.id}'
            supervisors.append(item)
            if len(supervisors) >= 500:
                break

        # 7. ملف المستخدم الحالي (طالب أو موظف) وقائمة الطلاب (مع حماية PII للطلاب)
        student_profile = None
        employee_profile = None
        students = []

        if is_student:
            cur_stu = (
                Student.objects.filter(fk_user_id=user.id, is_deleted=False)
                .select_related(
                    'fk_user__fk_organization',
                    'fk_coordinations_specialization__fk_section',
                    'fk_coordinations_specialization__fk_college__fk_branch',
                )
                .first()
            )
            if cur_stu:
                cur_sb = (
                    StudentBatch.objects.filter(
                        fk_student_id=cur_stu.id, is_current=True, is_deleted=False
                    )
                    .select_related(
                        'fk_branch',
                        'fk_current_level',
                        'fk_batch__fk_specialization__fk_section',
                        'fk_batch__fk_specialization__fk_college__fk_branch',
                    )
                    .order_by('-id')
                    .first()
                )
                rec = _build_student_record(cur_stu, cur_sb, default_year)
                student_profile = {
                    'student_id': rec['student_id'],
                    'full_name_ar': rec['full_name_ar'],
                    'academic_no': rec['academic_no'],
                    'student_batch_id': rec['student_batch_id'],
                    'branch_id': rec['branch_id'],
                    'branch_name': rec['branch_name'],
                    'section_id': rec['section_id'],
                    'section_name': rec['section_name'],
                    'specialization_id': rec['specialization_id'],
                    'specialization_name': rec['specialization_name'],
                    'level_number': rec['level_number'],
                    'status_label': rec['status_label'],
                    'is_eligible': rec['is_eligible'],
                }
                # حماية PII: الطالب لا يرى بيانات الطلاب الآخرين مطلقاً (ملفه الشخصي فقط)
                students.append({k: v for k, v in rec.items() if k != 'branch_name'})
        else:
            cur_emp = GPMSAccessControl.get_employee_for_user(user)
            if cur_emp:
                br_id = GPMSAccessControl.get_employee_branch_id(cur_emp)
                dept = getattr(cur_emp, 'fk_department', None)
                sec_obj = GPMSAccessControl.match_section_for_department(
                    dept.name_ar if dept else None, br_id, sections_cache=all_sections_objs
                )
                employee_profile = {
                    'employee_id': cur_emp.id,
                    'full_name_ar': cur_emp.name_ar or format_user_name(user),
                    'section_id': sec_obj.id if sec_obj else None,
                    'section_name': sec_obj.name_ar if sec_obj else '',
                    'is_supervisor_eligible': GPMSAccessControl.is_employee_supervisor_eligible(cur_emp),
                    'is_department_head': GPMSAccessControl.is_employee_department_head(cur_emp),
                    'headed_section_ids': GPMSAccessControl.get_employee_headed_section_ids(
                        cur_emp, sections_cache=all_sections_objs
                    ),
                }

            stu_qs = Student.objects.filter(is_deleted=False).select_related(
                'fk_user__fk_organization',
                'fk_coordinations_specialization__fk_section',
                'fk_coordinations_specialization__fk_college__fk_branch',
            ).order_by('id')

            if scope_branch_ids is not None:
                if scope_branch_ids:
                    stu_qs = stu_qs.filter(
                        Q(
                            student_batch__is_current=True,
                            student_batch__is_deleted=False,
                            student_batch__fk_branch_id__in=scope_branch_ids,
                        )
                        | Q(fk_user__fk_organization_id__in=scope_branch_ids)
                    ).distinct()
                else:
                    stu_qs = stu_qs.none()

            if search_q:
                stu_qs = stu_qs.filter(
                    Q(full_name_ar__icontains=search_q)
                    | Q(academice_no__icontains=search_q)
                    | Q(fk_user__username__icontains=search_q)
                    | Q(student_batch__academic_no__icontains=search_q)
                ).distinct()

            stu_list = list(stu_qs)
            stu_ids = [s.id for s in stu_list]
            sb_by_stu = {}
            if stu_ids:
                for sb in (
                    StudentBatch.objects.filter(
                        fk_student_id__in=stu_ids,
                        is_current=True,
                        is_deleted=False,
                    )
                    .select_related(
                        'fk_branch',
                        'fk_current_level',
                        'fk_batch__fk_specialization__fk_section',
                        'fk_batch__fk_specialization__fk_college__fk_branch',
                    )
                    .order_by('-id')
                ):
                    sb_by_stu.setdefault(sb.fk_student_id, sb)

            scope_branch_set = set(scope_branch_ids) if scope_branch_ids is not None else None
            for stu in stu_list:
                rec = _build_student_record(stu, sb_by_stu.get(stu.id), default_year)
                if scope_branch_set is not None and rec['branch_id'] not in scope_branch_set:
                    continue
                if filter_section_id and rec['section_id'] != filter_section_id:
                    continue
                if filter_spec_id and rec['specialization_id'] != filter_spec_id:
                    continue
                if filter_level_no and rec['level_number'] != filter_level_no:
                    continue
                students.append({k: v for k, v in rec.items() if k != 'branch_name'})
                if len(students) >= 500:
                    break

        branches_qs = Organization.objects.filter(is_deleted=False).order_by('id')
        if not is_central:
            branches_qs = branches_qs.filter(id__in=allowed_branch_ids) if allowed_branch_ids else branches_qs.none()

        return ResponseHandler.success(
            data={
                'current_user': {
                    'id': user.id,
                    'username': user.username,
                    'full_name_ar': format_user_name(user),
                    'is_central': is_central,
                    'roles': roles_list,
                    'role_codes': role_codes,
                    'student_profile': student_profile,
                    'employee_profile': employee_profile,
                },
                'policies': {
                    'proposal_max_file_size_mb': SettingsService.get_proposal_max_file_size_mb(branch_id=active_org_id),
                    'withdrawal_window_days': SettingsService.get_withdrawal_window_days(branch_id=active_org_id),
                    'withdrawal_lock_phase_order': SettingsService.get_withdrawal_lock_phase_order(branch_id=active_org_id),
                    'current_academic_year_id': default_year,
                    'max_teams_per_supervisor': max_teams_limit,
                    'require_team_invitation': SettingsService.require_team_invitation(branch_id=active_org_id),
                },
                'sections': sections,
                'specializations': specializations,
                'levels': levels,
                'academic_years': academic_years,
                'supervisors': supervisors,
                'students': students,
                'branches': list(
                    branches_qs.values('id', 'name_ar', 'name_en', 'company_level', 'fk_parent_organization_id')
                ),
            }
        )
