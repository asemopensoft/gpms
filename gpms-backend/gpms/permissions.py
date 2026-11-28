"""
gpms/permissions.py
منظومة التحكم بالصلاحيات وعزل النطاق البياني (Authorization & Scope Isolation) لنظام GPMS
تطبق الأدوار المعتمدة R01–R08 والقاعدتين BR33 و BR34 بمبدأ المنع الافتراضي (Deny-by-Default).
"""
from typing import Set, List, Optional
from rest_framework.exceptions import PermissionDenied

from gpms.choices import GPMSRoleChoices, MemberStatusChoices, TeamStatusChoices
from gpms.models import TeamMember, ProjectTeam


class GPMSAccessControl:
    """
    المحلل المركزي لأدوار المستخدم ونطاق صلاحياته الأكاديمية والمؤسسية.
    يعتمد حصراً على مجموعات Core (CustomGroup)، ونوع المستخدم (fk_user_type)،
    وسمات Core (is_superuser / is_manager)، وبيانات UMS — دون أي مطابقة نصية لاسم المستخدم.
    """

    @classmethod
    def _get_active_group_names(cls, user) -> Set[str]:
        group_names: Set[str] = set()
        try:
            for g_en, g_ar in user.groups.filter(is_active=True).values_list('name_en', 'name_ar'):
                if g_en:
                    group_names.add(g_en.strip().lower())
                if g_ar:
                    group_names.add(g_ar.strip().lower())
        except Exception:
            pass
        return group_names

    @classmethod
    def get_user_roles(cls, user) -> Set[str]:
        if not user or not getattr(user, 'is_authenticated', False):
            return {GPMSRoleChoices.R08_VISITOR}

        ut_id = getattr(user, 'fk_user_type_id', None)
        ut_name = (getattr(getattr(user, 'fk_user_type', None), 'name_en', '') or '').lower()
        group_names = cls._get_active_group_names(user)

        # 1. الطالب (R07): لا يرث إطلاقاً أي صلاحية إدارية
        if (
            ut_id == 2
            or ut_name == 'student'
            or 'r07' in group_names
            or 'gpms students' in group_names
            or 'مجموعة الطلاب' in group_names
        ):
            return {GPMSRoleChoices.R07_STUDENT}

        roles: Set[str] = set()

        # 2. مدخل البيانات (R03)
        if (
            'r03' in group_names
            or 'gpms data entry' in group_names
            or 'مدخل بيانات' in group_names
            or 'مجموعة مدخلي البيانات' in group_names
        ):
            roles.add(GPMSRoleChoices.R03_DATA_ENTRY)

        # 3. مسؤول الجامعة (R04)
        if (
            'r04' in group_names
            or 'gpms university admins' in group_names
            or 'مسؤول جامعة' in group_names
            or 'مجموعة مديري الجامعات' in group_names
        ):
            roles.add(GPMSRoleChoices.R04_UNIVERSITY_ADMIN)

        # 4. رئيس القسم (R05)
        from gpms.services.ums_bridge import UMSIntegrationBridge
        emp_dto = UMSIntegrationBridge.get_employee_by_user(user)
        if (
            'r05' in group_names
            or 'gpms department heads' in group_names
            or 'مجموعة رؤساء الأقسام' in group_names
            or (emp_dto and emp_dto.is_department_head)
        ):
            roles.add(GPMSRoleChoices.R05_DEPT_HEAD)

        # 5. المشرف الأكاديمي (R06)
        if (
            ut_id == 5
            or ut_name == 'teacher'
            or 'r06' in group_names
            or 'gpms supervisors' in group_names
            or 'مجموعة المشرفين الأكاديميين' in group_names
        ):
            roles.add(GPMSRoleChoices.R06_SUPERVISOR)

        # 6. مسؤول الوزارة / الإدارة المركزية (R02)
        if (
            'r02' in group_names
            or 'gpms ministry' in group_names
            or 'مسؤول وزارة' in group_names
        ):
            roles.add(GPMSRoleChoices.R02_MINISTRY)

        # 7. المدير العام للنظام (R01) مقابل مدير الجامعة/الكلية (R04)
        # في OpenSoftCoreV41 يحصل كل مدير جامعة أو كلية (company_level >= 50) على is_manager=True؛
        # لذا يُمنح R01 المركزي فقط لـ is_superuser أو مجموعة R01 الصريحة أو is_manager بمستوى ADMIN/MINISTRY (<= 20).
        # أما is_manager على مستوى جامعة/كلية/مديرية (> 20) فيحصل على R04_UNIVERSITY_ADMIN معزولاً بجامعته فقط.
        if getattr(user, 'is_manager', False):
            org_level = getattr(getattr(user, 'fk_organization', None), 'company_level', None)
            if org_level is not None and int(org_level) <= 20:
                roles.add(GPMSRoleChoices.R01_ADMIN)
            else:
                roles.add(GPMSRoleChoices.R04_UNIVERSITY_ADMIN)

        if (
            'r01' in group_names
            or 'gpms administrators' in group_names
            or 'مجموعة مديري gpms' in group_names
            or getattr(user, 'is_superuser', False)
        ):
            roles.add(GPMSRoleChoices.R01_ADMIN)

        # مبدأ المنع الافتراضي (Deny-by-Default): أي موظف دون مجموعة مصرح بها لا يرث R03 تلقائياً
        return roles or {GPMSRoleChoices.R08_VISITOR}

    @classmethod
    def is_student_user(cls, user) -> bool:
        if not user or not getattr(user, 'is_authenticated', False):
            return False
        return GPMSRoleChoices.R07_STUDENT in cls.get_user_roles(user)

    @classmethod
    def is_supervisor_user(cls, user) -> bool:
        if not user or not getattr(user, 'is_authenticated', False):
            return False
        roles = cls.get_user_roles(user)
        return (
            GPMSRoleChoices.R06_SUPERVISOR in roles
            and GPMSRoleChoices.R05_DEPT_HEAD not in roles
            and GPMSRoleChoices.R01_ADMIN not in roles
            and GPMSRoleChoices.R02_MINISTRY not in roles
        )

    @classmethod
    def is_privileged_user(cls, user) -> bool:
        if not user or not getattr(user, 'is_authenticated', False):
            return False
        return (
            getattr(user, 'is_superuser', False)
            or cls.is_central_actor(user)
        )

    @classmethod
    def has_any_role(cls, user, allowed_roles: List[str]) -> bool:
        user_roles = cls.get_user_roles(user)
        return bool(user_roles.intersection(set(allowed_roles)))

    @classmethod
    def require_roles(cls, user, allowed_roles: List[str], message: str = None):
        if not cls.has_any_role(user, allowed_roles):
            raise PermissionDenied(message or 'لا تملك الصلاحية الوظيفية لتنفيذ هذه العملية.')

    @classmethod
    def is_central_actor(cls, user) -> bool:
        return cls.has_any_role(user, [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY])

    @classmethod
    def get_user_branch_ids(cls, user) -> List[int]:
        """
        استرجاع معرفات الفروع/الجامعات التابعة لنطاق المستخدم (للأسفل فقط عبر الشجرة — بدون تسريب للأب).
        يطابق BranchScopeViewSetMixin في UMS: يجمع fk_organization + user_organizations ويتوسع للأسفل عبر BFS.
        """
        if not user or not getattr(user, 'is_authenticated', False):
            return []
        seed_ids = set()
        org_id = getattr(user, 'fk_organization_id', None)
        if org_id:
            seed_ids.add(int(org_id))
        try:
            user_orgs = getattr(user, 'user_organizations', None)
            if user_orgs is not None:
                for uo_org_id in user_orgs.filter(is_deleted=False).values_list('fk_organization_id', flat=True):
                    if uo_org_id:
                        seed_ids.add(int(uo_org_id))
        except Exception:
            pass

        if not seed_ids:
            return []

        branch_ids = set(seed_ids)
        try:
            from OpenSoftCoreV41.common.models.Branch import Organization
            frontier = list(seed_ids)
            while frontier:
                children = list(
                    Organization.objects.filter(
                        fk_parent_organization_id__in=frontier,
                        is_deleted=False,
                    ).values_list('id', flat=True)
                )
                next_frontier = []
                for cid in children:
                    cid_int = int(cid)
                    if cid_int not in branch_ids:
                        branch_ids.add(cid_int)
                        next_frontier.append(cid_int)
                frontier = next_frontier
        except Exception:
            pass
        return list(branch_ids)

    @classmethod
    def get_chair_section_ids(cls, user) -> List[int]:
        """استرجاع الأقسام الأكاديمية التي يرأسها المستخدم (R05)"""
        from gpms.services.ums_bridge import UMSIntegrationBridge
        emp = UMSIntegrationBridge.get_employee_by_user(user)
        if emp and emp.is_department_head:
            return emp.headed_section_ids
        return []

    @classmethod
    def require_department_head_for_section(
        cls,
        user,
        section_id: Optional[int],
        branch_id: Optional[int] = None,
        team: Optional[ProjectTeam] = None,
    ):
        """
        التحقق الصارم (Fail-Closed) من أن المستخدم هو رئيس القسم الأكاديمي المختص بهذا القسم والفرع.
        - الإدارة المركزية (R01/R02) معفاة من قيد القسم الفردي.
        - إذا كانت الفروع أو الأقسام المسندة لرئيس القسم فارغة → يُرفض الطلب (Fail-Closed).
        - إذا كان section_id غير محدد (None) → يُرفض الطلب، ويُسمح لحالة PENDING_SECTION فقط
          عندما يكون الفريق ضمن فرع رئيس القسم ويضم عضواً نشطاً في أحد الأقسام التي يرأسها.
        """
        if cls.is_central_actor(user):
            return

        roles = cls.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD not in roles:
            raise PermissionDenied('هذه العملية محصورة برئيس القسم الأكاديمي المختص فقط.')

        allowed_branches = cls.get_user_branch_ids(user)
        if not allowed_branches:
            raise PermissionDenied('حساب رئيس القسم غير مرتبط بنطاق جامعة/كلية صالح.')

        resolved_branch_id = branch_id if branch_id is not None else getattr(team, 'fk_branch_id', None)
        if resolved_branch_id is not None and resolved_branch_id not in allowed_branches:
            raise PermissionDenied('لا يمكنك اتخاذ قرار على فريق خارج نطاق جامعتك/كليتك.')

        headed_sections = cls.get_chair_section_ids(user)
        if not headed_sections:
            raise PermissionDenied('لا توجد أقسام أكاديمية مسندة إلى حساب رئيس القسم.')

        if section_id is None:
            if team is not None and team.status == TeamStatusChoices.PENDING_SECTION:
                from gpms.services.ums_bridge import UMSIntegrationBridge
                student_ids = list(
                    team.members.filter(
                        status=MemberStatusChoices.ACTIVE,
                        is_deleted=False,
                    ).values_list('fk_student_id', flat=True)
                )
                students_map = UMSIntegrationBridge.get_students_map(student_ids)
                candidate_sections = {
                    dto.section_id
                    for dto in students_map.values()
                    if dto and dto.section_id
                }
                if candidate_sections and set(headed_sections).intersection(candidate_sections):
                    return
                raise PermissionDenied('لا تملك صلاحية على أي من الأقسام المرشحة لهذا الفريق.')
            raise PermissionDenied('لم يتم تحديد القسم الأكاديمي المسؤول عن هذا الفريق بعد.')

        if int(section_id) not in headed_sections:
            raise PermissionDenied(f'لا تملك صلاحية رئاسة القسم الأكاديمي رقم #{section_id}.')

    @classmethod
    def require_assigned_supervisor(cls, user, team: ProjectTeam) -> int:
        """التحقق من أن المستخدم المتصل هو المشرف الأكاديمي المعين فعلياً على الفريق"""
        roles = cls.get_user_roles(user)
        if GPMSRoleChoices.R06_SUPERVISOR not in roles and GPMSRoleChoices.R05_DEPT_HEAD not in roles:
            raise PermissionDenied('هذه العملية محصورة بالمشرف الأكاديمي فقط.')

        from gpms.services.ums_bridge import UMSIntegrationBridge
        emp = UMSIntegrationBridge.get_employee_by_user(user)
        if not emp:
            raise PermissionDenied('لم يتم العثور على سجل وظيفي للمشرف في نظام الجامعات.')

        if not team.fk_supervisor_employee_id or team.fk_supervisor_employee_id != emp.employee_id:
            raise PermissionDenied('لا يمكنك مراجعة خطة المشروع هذه لأنك لست المشرف الأكاديمي المعين على هذا الفريق.')

        return emp.employee_id

    @classmethod
    def require_team_representative(cls, user, team: ProjectTeam) -> int:
        """التحقق من أن المستخدم المتصل هو الطالب ممثل الفريق النشط"""
        from gpms.services.ums_bridge import UMSIntegrationBridge
        student = UMSIntegrationBridge.get_student_by_user(user)
        if not student:
            raise PermissionDenied('هذه العملية متاحة فقط للطالب ممثل الفريق.')

        is_rep = TeamMember.objects.filter(
            fk_team=team,
            fk_student_id=student.student_id,
            status=MemberStatusChoices.ACTIVE,
            is_representative=True,
            is_deleted=False,
        ).exists()
        if not is_rep:
            raise PermissionDenied('هذه العملية محصورة بممثل الفريق النشط فقط.')

        return student.student_id

