"""
gpms/apis/dashboard.py
لوحة تحكم GPMS ونقطة استعلام المراجع الأكاديمية من UMS (UMSLookupsAPIView)
"""
from django.db.models import Count, Q
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from OpenSoftCoreV41.usermanager.permissions import CorePermission
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.usermanager.models.User import User
from OpenSoftCoreV41.common.models.Branch import Organization

from gpms.permissions import GPMSAccessControl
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
from gpms.services import UMSIntegrationBridge, SettingsService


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
                emp = UMSIntegrationBridge.get_employee_by_user(user)
                if emp:
                    teams_qs = teams_qs.filter(fk_supervisor_employee_id=emp.employee_id)
                    proposals_qs = proposals_qs.filter(fk_team__fk_supervisor_employee_id=emp.employee_id)
                    join_req_qs = join_req_qs.filter(fk_team__fk_supervisor_employee_id=emp.employee_id)
                    withdrawal_req_qs = withdrawal_req_qs.filter(fk_team__fk_supervisor_employee_id=emp.employee_id)
                    progress_qs = progress_qs.filter(fk_team__fk_supervisor_employee_id=emp.employee_id)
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
                'full_name': UMSIntegrationBridge.format_user_name(user),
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
    مع حماية خصوصية بيانات الطلاب (PII) ومنع N+1 في استعلامات قاعدة البيانات.
    """
    permission_classes = [IsAuthenticated, CorePermission]

    def get(self, request):
        from .base import GPMSScopedMVS
        user = request.user
        is_central = _is_privileged_user(user)
        is_student = _is_student_user(user)
        roles_list, role_codes = _serialize_user_roles(user)

        active_org_id = GPMSScopedMVS._resolve_active_org_id(request, user)
        allowed_branch_ids = set(GPMSScopedMVS._expand_org_with_children(active_org_id)) if active_org_id else set()

        # تحميل الجداول المرجعية مرة واحدة لتفادي N+1 وفحص الجداول داخل الحلقة
        registry = UMSIntegrationBridge._get_custom_registry()
        sections_map = UMSIntegrationBridge.get_sections_map()
        specs_map = UMSIntegrationBridge.get_specializations_map()
        years_map = UMSIntegrationBridge.get_academic_years_map()
        default_year = SettingsService.get_current_academic_year_id(branch_id=active_org_id)
        max_teams_limit = SettingsService.get_max_teams_per_supervisor(branch_id=active_org_id)
        supervisor_counts = UMSIntegrationBridge.get_supervisor_active_team_counts()

        student_dto = UMSIntegrationBridge.get_student_by_user(user) if is_student else None
        employee_dto = UMSIntegrationBridge.get_employee_by_user(user) if not is_student else None

        sections = list(sections_map.values())
        specializations = list(specs_map.values())
        academic_years = [
            {'id': k, 'label': v}
            for k, v in sorted(years_map.items(), reverse=True)
        ]

        # تحميل المستخدمين ضمن نطاق المؤسسة مع سقف آمن (500) لتفادي استهلاك الذاكرة في المنصة الوطنية
        users_qs = (
            User.objects.filter(is_active=True)
            .select_related('fk_organization', 'fk_user_type')
            .prefetch_related('groups')
            .order_by('id')
        )
        if not is_central:
            if allowed_branch_ids:
                users_qs = users_qs.filter(fk_organization_id__in=allowed_branch_ids)
            else:
                users_qs = users_qs.filter(id=user.id)
        users_list = list(users_qs[:500])

        has_real_student_tbl = (
            UMSIntegrationBridge._has_table('student_affairs_student')
            or UMSIntegrationBridge._has_table('students_student')
        )
        has_real_emp_tbl = (
            UMSIntegrationBridge._has_table('employee_affairs_employee')
            or UMSIntegrationBridge._has_table('courses_instructor')
        )

        supervisors = []
        students = []

        if is_student:
            # حماية PII: الطالب لا يرى بيانات الطلاب الآخرين مطلقاً (ملفه الشخصي فقط)
            if student_dto:
                students.append({
                    'student_id': student_dto.student_id,
                    'user_id': student_dto.user_id,
                    'username': student_dto.username,
                    'full_name_ar': student_dto.full_name_ar,
                    'academic_no': student_dto.academic_no,
                    'student_batch_id': student_dto.student_batch_id,
                    'section_id': student_dto.section_id,
                    'section_name': student_dto.section_name,
                    'specialization_id': student_dto.specialization_id,
                    'specialization_name': student_dto.specialization_name,
                    'level_number': student_dto.level_number,
                    'status_label': student_dto.status_label,
                    'is_eligible': student_dto.is_eligible_status,
                })
            # الطلاب لا يحتاجون إلا قائمة المشرفين المختصرة بدون تفاصيل حساسة
            for u in users_list:
                if getattr(u, 'fk_user_type_id', None) == 2:
                    continue
                emp = (
                    UMSIntegrationBridge.get_employee_by_user(u)
                    if has_real_emp_tbl
                    else UMSIntegrationBridge._build_employee_dto(u, registry=registry, sections_map=sections_map)
                )
                if emp and emp.is_supervisor_eligible:
                    supervisors.append({
                        'employee_id': emp.employee_id,
                        'user_id': emp.user_id,
                        'full_name_ar': emp.full_name_ar,
                        'section_id': emp.section_id,
                        'section_name': emp.section_name,
                        'is_department_head': emp.is_department_head,
                        'active_teams_count': supervisor_counts.get(emp.employee_id, 0),
                        'max_teams_limit': max_teams_limit,
                    })
        else:
            for u in users_list:
                u_groups = UMSIntegrationBridge._get_user_active_group_names(u)
                u_is_student = (
                    getattr(u, 'fk_user_type_id', None) == 2
                    or (getattr(getattr(u, 'fk_user_type', None), 'name_en', '') or '').lower() == 'student'
                    or 'gpms students' in u_groups
                    or 'مجموعة الطلاب' in u_groups
                )
                if u_is_student:
                    stu = (
                        UMSIntegrationBridge.get_student_by_user(u)
                        if has_real_student_tbl
                        else UMSIntegrationBridge._build_student_dto_from_user(
                            u,
                            registry=registry,
                            sections_map=sections_map,
                            specs_map=specs_map,
                            default_year=default_year,
                        )
                    )
                    if stu:
                        students.append({
                            'student_id': stu.student_id,
                            'user_id': stu.user_id,
                            'username': stu.username,
                            'full_name_ar': stu.full_name_ar,
                            'academic_no': stu.academic_no,
                            'student_batch_id': stu.student_batch_id,
                            'section_id': stu.section_id,
                            'section_name': stu.section_name,
                            'specialization_id': stu.specialization_id,
                            'specialization_name': stu.specialization_name,
                            'level_number': stu.level_number,
                            'status_label': stu.status_label,
                            'is_eligible': stu.is_eligible_status,
                        })
                else:
                    emp = (
                        UMSIntegrationBridge.get_employee_by_user(u)
                        if has_real_emp_tbl
                        else UMSIntegrationBridge._build_employee_dto(u, registry=registry, sections_map=sections_map)
                    )
                    if emp and emp.is_supervisor_eligible:
                        supervisors.append({
                            'employee_id': emp.employee_id,
                            'user_id': emp.user_id,
                            'username': emp.username,
                            'full_name_ar': emp.full_name_ar,
                            'section_id': emp.section_id,
                            'section_name': emp.section_name,
                            'is_department_head': emp.is_department_head,
                            'active_teams_count': supervisor_counts.get(emp.employee_id, 0),
                            'max_teams_limit': max_teams_limit,
                        })

        branches_qs = Organization.objects.filter(is_deleted=False).order_by('id')
        if not is_central:
            branches_qs = branches_qs.filter(id__in=allowed_branch_ids) if allowed_branch_ids else branches_qs.none()

        return ResponseHandler.success(
            data={
                'current_user': {
                    'id': user.id,
                    'username': user.username,
                    'full_name_ar': UMSIntegrationBridge.format_user_name(user),
                    'is_central': is_central,
                    'roles': roles_list,
                    'role_codes': role_codes,
                    'student_profile': {
                        'student_id': student_dto.student_id,
                        'full_name_ar': student_dto.full_name_ar,
                        'academic_no': student_dto.academic_no,
                        'student_batch_id': student_dto.student_batch_id,
                        'branch_id': student_dto.branch_id,
                        'branch_name': student_dto.branch_name,
                        'section_id': student_dto.section_id,
                        'section_name': student_dto.section_name,
                        'specialization_id': student_dto.specialization_id,
                        'specialization_name': student_dto.specialization_name,
                        'level_number': student_dto.level_number,
                        'status_label': student_dto.status_label,
                        'is_eligible': student_dto.is_eligible_status,
                    } if student_dto else None,
                    'employee_profile': {
                        'employee_id': employee_dto.employee_id,
                        'full_name_ar': employee_dto.full_name_ar,
                        'section_id': employee_dto.section_id,
                        'section_name': employee_dto.section_name,
                        'is_supervisor_eligible': employee_dto.is_supervisor_eligible,
                        'is_department_head': employee_dto.is_department_head,
                        'headed_section_ids': employee_dto.headed_section_ids,
                    } if employee_dto else None,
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
                'academic_years': academic_years,
                'supervisors': supervisors,
                'students': students,
                'branches': list(
                    branches_qs.values('id', 'name_ar', 'name_en', 'company_level', 'fk_parent_organization_id')
                ),
            }
        )

