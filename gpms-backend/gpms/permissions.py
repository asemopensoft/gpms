"""
gpms/permissions.py
منظومة التحكم بالصلاحيات وعزل النطاق البياني (Authorization & Scope Isolation) لنظام GPMS
تطبق الأدوار المعتمدة R01–R08 والقاعدتين BR33 و BR34 بمبدأ المنع الافتراضي (Deny-by-Default)
بالاعتماد المباشر على موديلات نظام الجامعات (UMS) و OpenSoftCoreV41 عبر Django ORM.
"""
from typing import Dict, List, Optional, Set
from rest_framework.exceptions import PermissionDenied

from OpenSoftCoreV41.common.models.Branch import Organization
from employee_affairs.models.Department import Department
from employee_affairs.models.Employee import Employee
from student_affairs.models.Student import Student
from system_management.models.Section import Section

from gpms.choices import GPMSRoleChoices, MemberStatusChoices, TeamStatusChoices
from gpms.models import ProjectTeam, TeamMember


_ACADEMIC_JOB_KEYWORDS = (
    'أستاذ', 'استاذ', 'دكتور', 'محاضر', 'معيد', 'عضو هيئة تدريس', 'هيئة تدريس',
    'مشرف أكاديمي', 'مشرف اكاديمي', 'مدرس', 'رئيس قسم', 'عميد',
    'professor', 'lecturer', 'faculty', 'instructor', 'supervisor', 'teacher', 'dean', 'chair',
)


def _normalize_ar(text: Optional[str]) -> str:
    if not text:
        return ''
    s = str(text).strip().lower()
    for src, dst in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ة', 'ه'), ('ى', 'ي')):
        s = s.replace(src, dst)
    return ' '.join(s.split())


def _is_academic_label(text: Optional[str]) -> bool:
    norm = _normalize_ar(text)
    if not norm:
        return False
    return any(_normalize_ar(kw) in norm for kw in _ACADEMIC_JOB_KEYWORDS)


class GPMSAccessControl:
    """
    المحلل المركزي لأدوار المستخدم ونطاق صلاحياته الأكاديمية والمؤسسية.
    يعتمد حصراً على مجموعات Core (CustomGroup)، ونوع المستخدم (fk_user_type)،
    وسمات Core (is_superuser / is_manager)، وموديلات UMS مباشرةً (Employee / Department / Section / Student).
    """

    @classmethod
    def _get_active_group_names(cls, user) -> Set[str]:
        group_names: Set[str] = set()
        if not user:
            return group_names
        try:
            prefetched = getattr(user, '_prefetched_objects_cache', None)
            if isinstance(prefetched, dict) and 'groups' in prefetched:
                for g in prefetched['groups']:
                    if not getattr(g, 'is_active', True):
                        continue
                    if getattr(g, 'name_en', None):
                        group_names.add(g.name_en.strip().lower())
                    if getattr(g, 'name_ar', None):
                        group_names.add(g.name_ar.strip().lower())
                return group_names
            for g_en, g_ar in user.groups.filter(is_active=True).values_list('name_en', 'name_ar'):
                if g_en:
                    group_names.add(g_en.strip().lower())
                if g_ar:
                    group_names.add(g_ar.strip().lower())
        except Exception:
            pass
        return group_names

    @classmethod
    def get_student_for_user(cls, user) -> Optional[Student]:
        """استرجاع سجل الطالب الحقيقي (student_affairs.Student) المرتبط بالمستخدم."""
        if not user or not getattr(user, 'is_authenticated', False):
            return None
        uid = getattr(user, 'id', None)
        if not uid:
            return None
        return (
            Student.objects.select_related(
                'fk_user',
                'fk_coordinations_specialization__fk_section',
                'fk_enrollment_year',
            )
            .filter(fk_user_id=uid, is_deleted=False)
            .first()
        )

    @classmethod
    def get_employee_for_user(cls, user) -> Optional[Employee]:
        """استرجاع سجل الموظف الحقيقي (employee_affairs.Employee) المرتبط بالمستخدم."""
        if not user or not getattr(user, 'is_authenticated', False):
            return None
        uid = getattr(user, 'id', None)
        if not uid:
            return None
        return (
            Employee.objects.select_related(
                'fk_user__fk_organization',
                'fk_user__fk_user_type',
                'fk_department',
                'fk_job_type',
                'fk_rank_type',
            )
            .filter(fk_user_id=uid, is_deleted=False)
            .first()
        )

    @classmethod
    def get_employee_branch_id(cls, employee: Optional[Employee]) -> Optional[int]:
        if not employee:
            return None
        dept = getattr(employee, 'fk_department', None)
        if dept and getattr(dept, 'fk_organization_id', None):
            return dept.fk_organization_id
        user = getattr(employee, 'fk_user', None)
        if user and getattr(user, 'fk_organization_id', None):
            return user.fk_organization_id
        return None

    @classmethod
    def is_employee_supervisor_eligible(cls, employee: Optional[Employee]) -> bool:
        """فحص أهلية الموظف للإشراف الأكاديمي انطلاقاً من مسماه/رتبته أو مجموعاته في UMS."""
        if not employee:
            return False
        job_name = getattr(getattr(employee, 'fk_job_type', None), 'name_ar', '') or ''
        rank_name = getattr(getattr(employee, 'fk_rank_type', None), 'name_ar', '') or ''
        if _is_academic_label(job_name) or _is_academic_label(rank_name):
            return True
        user = getattr(employee, 'fk_user', None)
        if not user:
            return False
        ut_id = getattr(user, 'fk_user_type_id', None)
        ut_name = (getattr(getattr(user, 'fk_user_type', None), 'name_en', '') or '').lower()
        if ut_id == 5 or ut_name == 'teacher':
            return True
        group_names = cls._get_active_group_names(user)
        return bool(
            group_names.intersection({
                'r06', 'gpms supervisors', 'مجموعة المشرفين الأكاديميين',
                'r01', 'gpms administrators', 'مجموعة مديري gpms',
            })
        )

    @classmethod
    def is_employee_department_head(cls, employee: Optional[Employee]) -> bool:
        """فحص ما إذا كان الموظف رئيس قسم (مديراً لقسم في UMS أو عضواً بمجموعة رؤساء الأقسام)."""
        if not employee:
            return False
        if Department.objects.filter(fk_employee_manager_id=employee.id, is_deleted=False).exists():
            return True
        user = getattr(employee, 'fk_user', None)
        group_names = cls._get_active_group_names(user)
        return bool(group_names.intersection({'r05', 'gpms department heads', 'مجموعة رؤساء الأقسام'}))

    @classmethod
    def match_section_for_department(
        cls,
        dept_name: Optional[str],
        branch_id: Optional[int],
        sections_cache: Optional[List[Section]] = None,
    ) -> Optional[Section]:
        """مطابقة القسم الإداري (employee_affairs.Department) بأقرب قسم علمي (system_management.Section) في نفس الفرع."""
        sections = (
            sections_cache
            if sections_cache is not None
            else list(Section.objects.select_related('fk_college').filter(is_deleted=False).order_by('id'))
        )
        if not sections:
            return None
        branch_secs = [
            s for s in sections
            if not branch_id
            or not getattr(s.fk_college, 'fk_branch_id', None)
            or int(s.fk_college.fk_branch_id) == int(branch_id)
        ] or sections
        norm_dept = _normalize_ar(dept_name)
        if norm_dept:
            for s in branch_secs:
                norm_sec = _normalize_ar(s.name_ar)
                if norm_sec and (norm_sec == norm_dept or norm_sec in norm_dept or norm_dept in norm_sec):
                    return s
        return branch_secs[0] if branch_secs else None

    @classmethod
    def get_employee_headed_section_ids(
        cls,
        employee: Optional[Employee],
        sections_cache: Optional[List[Section]] = None,
    ) -> List[int]:
        """استرجاع معرفات الأقسام العلمية (system_management.Section) التي يرأسها الموظف."""
        if not employee:
            return []
        br_id = cls.get_employee_branch_id(employee)
        sections = (
            sections_cache
            if sections_cache is not None
            else list(Section.objects.select_related('fk_college').filter(is_deleted=False).order_by('id'))
        )
        managed = list(Department.objects.filter(fk_employee_manager_id=employee.id, is_deleted=False))
        headed_ids: List[int] = []
        for md in managed:
            matched = cls.match_section_for_department(
                md.name_ar, md.fk_organization_id or br_id, sections_cache=sections
            )
            if matched and matched.id not in headed_ids:
                headed_ids.append(matched.id)

        if headed_ids:
            return headed_ids

        # عضو مجموعة رؤساء الأقسام دون ربط صريح لمدير قسم في employee_affairs
        user = getattr(employee, 'fk_user', None)
        group_names = cls._get_active_group_names(user)
        if group_names.intersection({'r05', 'gpms department heads', 'مجموعة رؤساء الأقسام'}):
            branch_ids = [
                s.id for s in sections
                if not br_id
                or not getattr(s.fk_college, 'fk_branch_id', None)
                or int(s.fk_college.fk_branch_id) == int(br_id)
            ]
            if branch_ids:
                return branch_ids
            dept = getattr(employee, 'fk_department', None)
            matched = cls.match_section_for_department(
                dept.name_ar if dept else None, br_id, sections_cache=sections
            )
            return [matched.id] if matched else []

        return []

    @classmethod
    def is_valid_supervisor_employee(cls, employee_id: int, branch_id: Optional[int] = None) -> bool:
        """التحقق من صلاحية الموظف للإشراف الأكاديمي وتبعيته لنطاق الفرع/الجامعة."""
        if not employee_id:
            return False
        emp = (
            Employee.objects.select_related(
                'fk_user__fk_organization',
                'fk_user__fk_user_type',
                'fk_department',
                'fk_job_type',
                'fk_rank_type',
            )
            .filter(id=int(employee_id), is_deleted=False)
            .first()
        )
        if not emp or not cls.is_employee_supervisor_eligible(emp):
            return False
        emp_branch_id = cls.get_employee_branch_id(emp)
        if branch_id and emp_branch_id and int(emp_branch_id) != int(branch_id):
            org = Organization.objects.filter(id=branch_id).first()
            if org and org.fk_parent_organization_id != emp_branch_id and emp_branch_id != org.id:
                return False
        return True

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
        is_managed_chair = False
        uid = getattr(user, 'id', None)
        if uid:
            is_managed_chair = Department.objects.filter(
                fk_employee_manager__fk_user_id=uid,
                fk_employee_manager__is_deleted=False,
                is_deleted=False,
            ).exists()
        if (
            'r05' in group_names
            or 'gpms department heads' in group_names
            or 'مجموعة رؤساء الأقسام' in group_names
            or is_managed_chair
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

        # مبدأ المنع الافتراضي (Deny-by-Default)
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
        return getattr(user, 'is_superuser', False) or cls.is_central_actor(user)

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
        """استرجاع الأقسام الأكاديمية التي يرأسها المستخدم (R05)."""
        emp = cls.get_employee_for_user(user)
        if emp:
            return cls.get_employee_headed_section_ids(emp)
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
                members = team.members.filter(
                    status=MemberStatusChoices.ACTIVE,
                    is_deleted=False,
                ).select_related(
                    'fk_student_batch__fk_batch__fk_specialization',
                    'fk_student__fk_coordinations_specialization',
                )
                candidate_sections = set()
                for m in members:
                    spec = (
                        getattr(getattr(getattr(m, 'fk_student_batch', None), 'fk_batch', None), 'fk_specialization', None)
                        or getattr(getattr(m, 'fk_student', None), 'fk_coordinations_specialization', None)
                    )
                    if spec and spec.fk_section_id:
                        candidate_sections.add(spec.fk_section_id)
                if candidate_sections and set(headed_sections).intersection(candidate_sections):
                    return
                raise PermissionDenied('لا تملك صلاحية على أي من الأقسام المرشحة لهذا الفريق.')
            raise PermissionDenied('لم يتم تحديد القسم الأكاديمي المسؤول عن هذا الفريق بعد.')

        if int(section_id) not in headed_sections:
            raise PermissionDenied(f'لا تملك صلاحية رئاسة القسم الأكاديمي رقم #{section_id}.')

    @classmethod
    def require_assigned_supervisor(cls, user, team: ProjectTeam) -> int:
        """التحقق من أن المستخدم المتصل هو المشرف الأكاديمي المعين فعلياً على الفريق."""
        roles = cls.get_user_roles(user)
        if GPMSRoleChoices.R06_SUPERVISOR not in roles and GPMSRoleChoices.R05_DEPT_HEAD not in roles:
            raise PermissionDenied('هذه العملية محصورة بالمشرف الأكاديمي فقط.')

        emp = cls.get_employee_for_user(user)
        if not emp:
            raise PermissionDenied('لم يتم العثور على سجل وظيفي للمشرف في نظام الجامعات.')

        if not team.fk_supervisor_employee_id or team.fk_supervisor_employee_id != emp.id:
            raise PermissionDenied('لا يمكنك مراجعة خطة المشروع هذه لأنك لست المشرف الأكاديمي المعين على هذا الفريق.')

        return emp.id

    @classmethod
    def require_team_representative(cls, user, team: ProjectTeam) -> int:
        """التحقق من أن المستخدم المتصل هو الطالب ممثل الفريق النشط."""
        student = cls.get_student_for_user(user)
        if not student:
            raise PermissionDenied('هذه العملية متاحة فقط للطالب ممثل الفريق.')

        is_rep = TeamMember.objects.filter(
            fk_team=team,
            fk_student_id=student.id,
            status=MemberStatusChoices.ACTIVE,
            is_representative=True,
            is_deleted=False,
        ).exists()
        if not is_rep:
            raise PermissionDenied('هذه العملية محصورة بممثل الفريق النشط فقط.')

        return student.id
