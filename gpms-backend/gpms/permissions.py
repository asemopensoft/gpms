"""
gpms/permissions.py
منظومة التحكم بالصلاحيات وعزل النطاق البياني (Authorization & Scope Isolation) لنظام GPMS
تطبق الأدوار المعتمدة R01–R08 والقاعدتين BR33 و BR34 بمبدأ المنع الافتراضي (Deny-by-Default).
"""
from typing import Set, List, Optional
from django.db.models import Q
from rest_framework.permissions import BasePermission
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from gpms.choices import GPMSRoleChoices, MemberStatusChoices, PublicationStatusChoices
from gpms.models import TeamMember, ProjectTeam


class GPMSAccessControl:
    """المحلل المركزي لأدوار المستخدم ونطاق صلاحياته الأكاديمية والمؤسسية"""

    @classmethod
    def get_user_roles(cls, user) -> Set[str]:
        if not user or not getattr(user, 'is_authenticated', False):
            return {GPMSRoleChoices.R08_VISITOR}

        uname = (getattr(user, 'username', '') or '').lower()
        ut_id = getattr(user, 'fk_user_type_id', None)
        ut_name = (getattr(getattr(user, 'fk_user_type', None), 'name_en', '') or '').lower()

        # فحص المجموعات المسندة في Core إن وجدت (CustomGroup يستخدم name_en / name_ar)
        group_names = set()
        try:
            for g_en, g_ar in user.groups.filter(is_active=True).values_list('name_en', 'name_ar'):
                if g_en:
                    group_names.add(g_en.strip().lower())
                if g_ar:
                    group_names.add(g_ar.strip().lower())
        except Exception:
            pass

        # 1. الطالب (R07): لا يرث إطلاقاً أي صلاحية إدارية حتى لو وُجد خطأ في بيانات قديمة
        if (
            ut_id == 2
            or ut_name == 'student'
            or uname.startswith('student')
            or 'r07' in group_names
            or 'gpms students' in group_names
            or 'مجموعة الطلاب' in group_names
        ):
            return {GPMSRoleChoices.R07_STUDENT}

        roles: Set[str] = set()

        # 2. مدخل البيانات (R03)
        if (
            'data_entry' in uname
            or 'dataentry' in uname
            or 'r03' in group_names
            or 'gpms data entry' in group_names
            or 'مدخل بيانات' in group_names
            or 'مجموعة مدخلي البيانات' in group_names
        ):
            roles.add(GPMSRoleChoices.R03_DATA_ENTRY)

        # 3. مسؤول الجامعة (R04)
        if (
            'uni_admin' in uname
            or 'university_admin' in uname
            or 'r04' in group_names
            or 'gpms university admins' in group_names
            or 'مسؤول جامعة' in group_names
            or 'مجموعة مديري الجامعات' in group_names
        ):
            roles.add(GPMSRoleChoices.R04_UNIVERSITY_ADMIN)

        # 4. رئيس القسم (R05)
        from gpms.services.ums_bridge import UMSIntegrationBridge
        emp_dto = UMSIntegrationBridge.get_employee_by_user(user)
        if (
            'chair' in uname
            or 'head' in uname
            or 'r05' in group_names
            or 'gpms department heads' in group_names
            or 'مجموعة رؤساء الأقسام' in group_names
            or (emp_dto and emp_dto.is_department_head)
        ):
            roles.add(GPMSRoleChoices.R05_DEPT_HEAD)

        # 5. المشرف الأكاديمي (R06)
        if (
            ut_id == 5
            or ut_name == 'teacher'
            or 'supervisor' in uname
            or 'r06' in group_names
            or 'gpms supervisors' in group_names
            or 'مجموعة المشرفين الأكاديميين' in group_names
        ):
            roles.add(GPMSRoleChoices.R06_SUPERVISOR)

        # 6. مسؤول الوزارة / الإدارة المركزية (R02)
        if 'ministry' in uname or 'coordinator' in uname or 'central' in uname or 'r02' in group_names:
            roles.add(GPMSRoleChoices.R02_MINISTRY)

        # 7. المدير العام للنظام (R01) — استثناء uni_admin لمنع تصعيد الصلاحية
        is_exact_admin_uname = uname in ('admin', 'superadmin', 'sysadmin') or (
            'admin' in uname and 'uni_admin' not in uname and 'university_admin' not in uname
        )
        if (
            is_exact_admin_uname
            or 'r01' in group_names
            or 'gpms administrators' in group_names
            or 'مجموعة مديري gpms' in group_names
            or (getattr(user, 'is_manager', False) and not roles)
            or (getattr(user, 'is_superuser', False) and not roles)
        ):
            roles.add(GPMSRoleChoices.R01_ADMIN)

        # في حال كان موظفاً عاماً لم يُصنف بعد
        if not roles and (ut_id == 3 or ut_name == 'employee'):
            if getattr(user, 'is_manager', False) or getattr(user, 'is_superuser', False):
                roles.add(GPMSRoleChoices.R01_ADMIN)
            else:
                roles.add(GPMSRoleChoices.R03_DATA_ENTRY)

        return roles or {GPMSRoleChoices.R08_VISITOR}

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
        """استرجاع معرفات الفروع/الجامعات التابعة لنطاق المستخدم"""
        if not user or not getattr(user, 'is_authenticated', False):
            return []
        branch_ids = set()
        org_id = getattr(user, 'fk_organization_id', None)
        if org_id:
            branch_ids.add(org_id)
            try:
                from OpenSoftCoreV41.common.models.Branch import Organization
                org = Organization.objects.filter(id=org_id).first()
                if org:
                    if org.fk_parent_organization_id:
                        branch_ids.add(org.fk_parent_organization_id)
                    children = Organization.objects.filter(fk_parent_organization_id=org_id).values_list('id', flat=True)
                    branch_ids.update(children)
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
    def require_department_head_for_section(cls, user, section_id: Optional[int], branch_id: Optional[int] = None):
        """التحقق من أن المستخدم هو رئيس القسم الأكاديمي المختص بهذا القسم والفرع"""
        roles = cls.get_user_roles(user)
        if GPMSRoleChoices.R05_DEPT_HEAD not in roles:
            raise PermissionDenied('هذه العملية محصورة برئيس القسم الأكاديمي المختص فقط.')

        if branch_id:
            allowed_branches = cls.get_user_branch_ids(user)
            if allowed_branches and branch_id not in allowed_branches:
                raise PermissionDenied('لا يمكنك اتخاذ قرار على فريق خارج نطاق جامعتك/كليتك.')

        headed_sections = cls.get_chair_section_ids(user)
        if section_id and headed_sections and section_id not in headed_sections:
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
            raise PermissionDenied('لا يمكنك مراجعة هذا البروبوزل لأنك لست المشرف الأكاديمي المعين على هذا الفريق.')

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


class GPMSRolePermission(BasePermission):
    """
    صلاحية DRF تتحقق من المصادقة وأدوار GPMS وتمنع الطلاب والزوار من تعديل البيانات الإدارية.
    تعمل جنباً إلى جنب مع CorePermission دون تعديل OpenSoftCoreV41.
    """

    def has_permission(self, request, view):
        action = getattr(view, 'action', None)
        public_actions = getattr(view, 'public_actions', set())
        if action in public_actions:
            return True

        if not request.user or not request.user.is_authenticated:
            return False

        roles = GPMSAccessControl.get_user_roles(request.user)

        # إذا حدد الـ ViewSet قائمة أدوار مسموحة لكل عملية
        action_roles_map = getattr(view, 'action_roles_map', {})
        if action in action_roles_map:
            allowed = set(action_roles_map[action])
            if not roles.intersection(allowed):
                raise PermissionDenied('لا تملك الصلاحية الوظيفية لتنفيذ هذا الإجراء.')
            return True

        # القواعد الافتراضية لعمليات الكتابة القياسية (create/update/partial_update/destroy)
        if request.method not in ('GET', 'HEAD', 'OPTIONS'):
            write_roles = getattr(view, 'write_roles', None)
            if write_roles is not None:
                if not roles.intersection(set(write_roles)):
                    raise PermissionDenied('لا تملك صلاحية الإضافة أو التعديل على هذا المورد.')
        return True
