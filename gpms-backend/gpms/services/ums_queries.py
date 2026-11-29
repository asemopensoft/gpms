"""
gpms/services/ums_queries.py
استعلامات Django ORM مباشرة على جداول نظام الجامعات (UMS) — بدون أي Raw SQL أو بيانات ثابتة.

تستورد موديلات نظام الجامعات مباشرةً بنفس أسلوب بقية أنظمة الجامعة
(`graduates_affairs`, `d_services`, `exam`, `control`):
- `system_management`: AcademicYear, College, Section, Specialization, StudentStatusChoice, LevelChoice
- `academic_affairs`: Batch, Level
- `student_affairs`: Student, StudentBatch
- `employee_affairs`: Employee, Department
"""
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Set
from django.db.models import Count, Q

from OpenSoftCoreV41.common.models.Branch import Organization
from OpenSoftCoreV41.usermanager.models.User import User

from system_management.models.AcademicYear import AcademicYear
from system_management.models.Section import Section
from system_management.models.Specialization import Specialization
from system_management.choices.choices import LevelChoice, StudentStatusChoice
from academic_affairs.models.Level import Level
from student_affairs.models.Student import Student
from student_affairs.models.StudentBatch import StudentBatch
from employee_affairs.models.Department import Department
from employee_affairs.models.Employee import Employee


ALLOWED_STUDENT_STATUSES = {
    StudentStatusChoice.ACTIVE,
    StudentStatusChoice.UNDER_REVIEW,
}

_ACADEMIC_JOB_KEYWORDS = (
    'أستاذ', 'استاذ', 'دكتور', 'محاضر', 'معيد', 'عضو هيئة تدريس', 'هيئة تدريس',
    'مشرف أكاديمي', 'مشرف اكاديمي', 'مدرس', 'رئيس قسم', 'عميد',
    'professor', 'lecturer', 'faculty', 'instructor', 'supervisor', 'teacher', 'dean', 'chair',
)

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


@dataclass
class StudentProfileDTO:
    student_id: int
    user_id: Optional[int]
    username: str
    full_name_ar: str
    academic_no: str
    student_batch_id: int
    branch_id: int
    branch_name: str
    college_id: Optional[int]
    section_id: int
    section_name: str
    specialization_id: int
    specialization_name: str
    level_number: int
    academic_year_id: int
    student_status: int
    study_type: int = 1

    @property
    def is_eligible_status(self) -> bool:
        return self.student_status in ALLOWED_STUDENT_STATUSES

    @property
    def status_label(self) -> str:
        try:
            return str(StudentStatusChoice(self.student_status).label)
        except ValueError:
            return "غير معروف"


@dataclass
class EmployeeProfileDTO:
    employee_id: int
    user_id: Optional[int]
    username: str
    full_name_ar: str
    branch_id: Optional[int]
    section_id: Optional[int]
    section_name: str
    is_supervisor_eligible: bool
    is_department_head: bool
    headed_section_ids: List[int]


class UMSDataService:
    """طبقة استعلامات Django ORM مباشرة على موديلات نظام الجامعات (قراءة فقط)."""

    @staticmethod
    def format_user_name(user) -> str:
        if not user:
            return ""
        fn = (getattr(user, 'first_name', '') or '').strip()
        ln = (getattr(user, 'last_name', '') or '').strip()
        full = f"{fn} {ln}".strip()
        return full or getattr(user, 'username', '') or ''

    @staticmethod
    def _clean_int_list(values: Optional[Iterable]) -> List[int]:
        if not values:
            return []
        out: List[int] = []
        seen: Set[int] = set()
        for v in values:
            try:
                iv = int(v)
            except (TypeError, ValueError):
                continue
            if iv not in seen:
                seen.add(iv)
                out.append(iv)
        return out

    @staticmethod
    def _normalize_ar(text: Optional[str]) -> str:
        if not text:
            return ''
        s = str(text).strip().lower()
        for src, dst in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ة', 'ه'), ('ى', 'ي')):
            s = s.replace(src, dst)
        return ' '.join(s.split())

    @classmethod
    def _is_academic_label(cls, text: Optional[str]) -> bool:
        norm = cls._normalize_ar(text)
        if not norm:
            return False
        return any(cls._normalize_ar(kw) in norm for kw in _ACADEMIC_JOB_KEYWORDS)

    @staticmethod
    def _get_user_group_names(user) -> Set[str]:
        names: Set[str] = set()
        if not user:
            return names
        prefetched = getattr(user, '_prefetched_objects_cache', None)
        if isinstance(prefetched, dict) and 'groups' in prefetched:
            for g in prefetched['groups']:
                if not getattr(g, 'is_active', True):
                    continue
                if getattr(g, 'name_en', None):
                    names.add(g.name_en.strip().lower())
                if getattr(g, 'name_ar', None):
                    names.add(g.name_ar.strip().lower())
            return names
        for g_en, g_ar in user.groups.filter(is_active=True).values_list('name_en', 'name_ar'):
            if g_en:
                names.add(g_en.strip().lower())
            if g_ar:
                names.add(g_ar.strip().lower())
        return names

    # ─────────────────────────────────────────────────────────────────────────
    # 🏛️ الأقسام والتخصصات والمستويات والسنوات الأكاديمية (ORM مباشر)
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    def get_sections_map(
        cls,
        section_ids: Optional[List[int]] = None,
        branch_ids: Optional[Iterable[int]] = None,
    ) -> Dict[int, dict]:
        qs = Section.objects.filter(is_deleted=False).select_related('fk_college').order_by('id')
        clean_branches = cls._clean_int_list(branch_ids)
        if clean_branches:
            qs = qs.filter(Q(fk_college__fk_branch_id__in=clean_branches) | Q(fk_college__fk_branch_id__isnull=True))
        if section_ids is not None:
            clean_ids = cls._clean_int_list(section_ids)
            if not clean_ids:
                return {}
            qs = qs.filter(id__in=clean_ids)

        result: Dict[int, dict] = {}
        for s in qs:
            col = getattr(s, 'fk_college', None)
            result[s.id] = {
                'id': s.id,
                'name_ar': s.name_ar,
                'name_en': s.name_en or '',
                'code': s.section_code or f'SEC-{s.id}',
                'college_id': s.fk_college_id,
                'branch_id': col.fk_branch_id if col else None,
                'college_name': col.name_ar if col else '',
            }
        return result

    @classmethod
    def get_specializations_map(
        cls,
        spec_ids: Optional[List[int]] = None,
        branch_ids: Optional[Iterable[int]] = None,
    ) -> Dict[int, dict]:
        qs = Specialization.objects.filter(is_deleted=False).select_related('fk_college', 'fk_section').order_by('id')
        clean_branches = cls._clean_int_list(branch_ids)
        if clean_branches:
            qs = qs.filter(Q(fk_college__fk_branch_id__in=clean_branches) | Q(fk_college__fk_branch_id__isnull=True))
        if spec_ids is not None:
            clean_ids = cls._clean_int_list(spec_ids)
            if not clean_ids:
                return {}
            qs = qs.filter(id__in=clean_ids)

        result: Dict[int, dict] = {}
        for sp in qs:
            col = getattr(sp, 'fk_college', None)
            result[sp.id] = {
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
            }
        return result

    @classmethod
    def get_levels_list(
        cls,
        branch_ids: Optional[Iterable[int]] = None,
        specialization_ids: Optional[Iterable[int]] = None,
    ) -> List[dict]:
        clean_branches = cls._clean_int_list(branch_ids)
        clean_specs = cls._clean_int_list(specialization_ids)
        level_numbers: Set[int] = set()

        specs_map = cls.get_specializations_map(
            spec_ids=clean_specs if clean_specs else None,
            branch_ids=clean_branches if clean_branches else None,
        )
        for sp in specs_map.values():
            start_l = max(1, int(sp.get('start_from_level') or 1))
            max_l = min(8, int(sp.get('number_of_levels') or 4))
            for n in range(start_l, max_l + 1):
                level_numbers.add(n)

        lvl_qs = Level.objects.filter(is_deleted=False)
        if clean_specs:
            lvl_qs = lvl_qs.filter(fk_batch__fk_specialization_id__in=clean_specs)
        if clean_branches:
            lvl_qs = lvl_qs.filter(
                Q(fk_batch__fk_specialization__fk_college__fk_branch_id__in=clean_branches)
                | Q(fk_batch__fk_specialization__fk_college__fk_branch_id__isnull=True)
            )
        for lvl_no in lvl_qs.values_list('level', flat=True).distinct():
            if lvl_no and 1 <= int(lvl_no) <= 8:
                level_numbers.add(int(lvl_no))

        if not level_numbers:
            level_numbers = {int(c.value) for c in LevelChoice}

        return [
            {
                'level_number': n,
                'name_ar': _LEVEL_LABELS_AR.get(n, f'المستوى {n}'),
                'name_en': _LEVEL_LABELS_EN.get(n, f'Level {n}'),
            }
            for n in sorted(level_numbers)
        ]

    @classmethod
    def get_academic_years_map(cls, year_ids: Optional[List[int]] = None) -> Dict[int, str]:
        qs = AcademicYear.objects.filter(is_deleted=False).order_by('-is_cournt', '-id')
        if year_ids is not None:
            clean_ids = cls._clean_int_list(year_ids)
            if not clean_ids:
                return {}
            qs = qs.filter(id__in=clean_ids)
        return {ay.id: str(ay.year_m) for ay in qs}

    @classmethod
    def get_current_academic_year_id(cls) -> Optional[int]:
        cur = AcademicYear.objects.filter(is_deleted=False, is_cournt=True).order_by('-id').first()
        if cur:
            return cur.id
        latest = AcademicYear.objects.filter(is_deleted=False).order_by('-id').first()
        return latest.id if latest else None

    @classmethod
    def get_academic_year_label(cls, year_id: Optional[int]) -> str:
        if not year_id:
            return "غير محدد"
        ay = AcademicYear.objects.filter(id=int(year_id), is_deleted=False).first()
        return str(ay.year_m) if ay else f"سنة أكاديمية #{year_id}"

    # ─────────────────────────────────────────────────────────────────────────
    # 🎓 بيانات الطلاب والأهلية الأكاديمية (Student & StudentBatch ORM)
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    def _student_to_dto(cls, stu: Student, sb: Optional[StudentBatch], default_year: int) -> StudentProfileDTO:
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
        branch_id = branch_obj.id if branch_obj else 0
        branch_name = branch_obj.name_ar if branch_obj else ''

        lvl_obj = sb.fk_current_level if sb and sb.fk_current_level_id else None
        level_number = int(lvl_obj.level) if lvl_obj and lvl_obj.level else 0

        acad_no = (
            ((sb.academic_no or '').strip() if sb else '')
            or (stu.academice_no or '').strip()
            or f"{default_year}{stu.id:04d}"
        )

        return StudentProfileDTO(
            student_id=stu.id,
            user_id=stu.fk_user_id,
            username=user.username if user else f'student_{stu.id}',
            full_name_ar=stu.full_name_ar or (user.username if user else f'طالب #{stu.id}'),
            academic_no=acad_no,
            student_batch_id=sb.id if sb else 0,
            branch_id=branch_id,
            branch_name=branch_name,
            college_id=col.id if col else None,
            section_id=sec.id if sec else 0,
            section_name=sec.name_ar if sec else '',
            specialization_id=spec.id if spec else 0,
            specialization_name=spec.name_ar if spec else '',
            level_number=level_number,
            academic_year_id=sb.fk_academic_year_id if (sb and sb.fk_academic_year_id) else default_year,
            student_status=int(sb.student_status) if sb else StudentStatusChoice.ACTIVE,
            study_type=int(stu.study_type) if stu.study_type else 1,
        )

    @classmethod
    def _students_qs_to_dtos(cls, students_qs) -> List[StudentProfileDTO]:
        students = list(
            students_qs.select_related(
                'fk_user__fk_organization',
                'fk_coordinations_specialization__fk_section',
                'fk_coordinations_specialization__fk_college__fk_branch',
            )
        )
        if not students:
            return []

        student_ids = [s.id for s in students]
        batches = (
            StudentBatch.objects.filter(
                fk_student_id__in=student_ids,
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
        )
        sb_by_stu: Dict[int, StudentBatch] = {}
        for sb in batches:
            sb_by_stu.setdefault(sb.fk_student_id, sb)

        default_year = cls.get_current_academic_year_id() or 1
        return [cls._student_to_dto(stu, sb_by_stu.get(stu.id), default_year) for stu in students]

    @classmethod
    def get_student_by_user(cls, user: User) -> Optional[StudentProfileDTO]:
        if not user or not getattr(user, 'is_authenticated', False):
            return None
        dtos = cls._students_qs_to_dtos(Student.objects.filter(fk_user_id=user.id, is_deleted=False)[:1])
        return dtos[0] if dtos else None

    @classmethod
    def get_student_by_id(cls, student_id: int) -> Optional[StudentProfileDTO]:
        if not student_id:
            return None
        dtos = cls._students_qs_to_dtos(Student.objects.filter(id=int(student_id), is_deleted=False)[:1])
        return dtos[0] if dtos else None

    @classmethod
    def get_students_map(cls, student_ids: List[int]) -> Dict[int, StudentProfileDTO]:
        clean_ids = cls._clean_int_list(student_ids)
        if not clean_ids:
            return {}
        dtos = cls._students_qs_to_dtos(Student.objects.filter(id__in=clean_ids, is_deleted=False))
        return {dto.student_id: dto for dto in dtos}

    @classmethod
    def list_students(
        cls,
        *,
        branch_ids: Optional[Iterable[int]] = None,
        section_id: Optional[int] = None,
        specialization_id: Optional[int] = None,
        level_number: Optional[int] = None,
        eligible_only: bool = False,
        search: Optional[str] = None,
        limit: Optional[int] = 500,
    ) -> List[StudentProfileDTO]:
        qs = Student.objects.filter(is_deleted=False).order_by('id')
        clean_branches = cls._clean_int_list(branch_ids)
        if branch_ids is not None:
            if not clean_branches:
                return []
            qs = qs.filter(
                Q(student_batch__is_current=True, student_batch__is_deleted=False, student_batch__fk_branch_id__in=clean_branches)
                | Q(fk_user__fk_organization_id__in=clean_branches)
            ).distinct()
        if search and search.strip():
            q = search.strip()
            qs = qs.filter(
                Q(full_name_ar__icontains=q)
                | Q(academice_no__icontains=q)
                | Q(fk_user__username__icontains=q)
                | Q(student_batch__academic_no__icontains=q)
            ).distinct()

        dtos = cls._students_qs_to_dtos(qs)
        out: List[StudentProfileDTO] = []
        for dto in dtos:
            if branch_ids is not None and dto.branch_id not in clean_branches:
                continue
            if section_id and dto.section_id != int(section_id):
                continue
            if specialization_id and dto.specialization_id != int(specialization_id):
                continue
            if level_number and dto.level_number != int(level_number):
                continue
            if eligible_only and not dto.is_eligible_status:
                continue
            out.append(dto)
            if limit and len(out) >= limit:
                break
        return out

    # ─────────────────────────────────────────────────────────────────────────
    # 👨‍🏫 بيانات المشرفين ورؤساء الأقسام (Employee & Department ORM)
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    def _match_section_for_dept(
        cls,
        dept_name: Optional[str],
        branch_id: Optional[int],
        sections_map: Dict[int, dict],
    ) -> Optional[int]:
        if not sections_map:
            return None
        norm_dept = cls._normalize_ar(dept_name)
        branch_secs = [
            s for s in sections_map.values()
            if not branch_id or not s.get('branch_id') or int(s['branch_id']) == int(branch_id)
        ] or list(sections_map.values())
        if norm_dept:
            for s in branch_secs:
                norm_sec = cls._normalize_ar(s.get('name_ar'))
                if norm_sec and (norm_sec == norm_dept or norm_sec in norm_dept or norm_dept in norm_sec):
                    return int(s['id'])
        return int(branch_secs[0]['id']) if branch_secs else None

    @classmethod
    def _employees_qs_to_dtos(cls, emps_qs) -> List[EmployeeProfileDTO]:
        emps = list(
            emps_qs.select_related(
                'fk_user__fk_organization',
                'fk_user__fk_user_type',
                'fk_department',
                'fk_job_type',
                'fk_rank_type',
            ).prefetch_related('fk_user__groups')
        )
        if not emps:
            return []

        emp_ids = [e.id for e in emps]
        managed_depts: Dict[int, List[Department]] = {}
        for d in Department.objects.filter(fk_employee_manager_id__in=emp_ids, is_deleted=False):
            managed_depts.setdefault(d.fk_employee_manager_id, []).append(d)

        sections_map = cls.get_sections_map()
        out: List[EmployeeProfileDTO] = []

        for e in emps:
            u = getattr(e, 'fk_user', None)
            dept = getattr(e, 'fk_department', None)
            br_id = (
                (dept.fk_organization_id if dept and dept.fk_organization_id else None)
                or (u.fk_organization_id if u and u.fk_organization_id else None)
            )

            group_names = cls._get_user_group_names(u)
            ut_id = getattr(u, 'fk_user_type_id', None) if u else None
            ut_name = (getattr(getattr(u, 'fk_user_type', None), 'name_en', '') or '').lower() if u else ''

            managed = managed_depts.get(e.id, [])
            is_chair = (
                len(managed) > 0
                or 'r05' in group_names
                or 'gpms department heads' in group_names
                or 'مجموعة رؤساء الأقسام' in group_names
            )

            job_name = getattr(getattr(e, 'fk_job_type', None), 'name_ar', '') or ''
            rank_name = getattr(getattr(e, 'fk_rank_type', None), 'name_ar', '') or ''
            is_academic = cls._is_academic_label(job_name) or cls._is_academic_label(rank_name)
            is_supervisor = (
                is_academic
                or ut_id == 5
                or ut_name == 'teacher'
                or 'r06' in group_names
                or 'gpms supervisors' in group_names
                or 'مجموعة المشرفين الأكاديميين' in group_names
                or 'r01' in group_names
                or 'gpms administrators' in group_names
                or 'مجموعة مديري gpms' in group_names
            )

            sec_id = cls._match_section_for_dept(dept.name_ar if dept else None, br_id, sections_map)
            headed_ids: List[int] = []
            for md in managed:
                ms = cls._match_section_for_dept(md.name_ar, md.fk_organization_id or br_id, sections_map)
                if ms and ms not in headed_ids:
                    headed_ids.append(ms)
            if is_chair and not headed_ids:
                headed_ids = [
                    int(s['id']) for s in sections_map.values()
                    if not br_id or not s.get('branch_id') or int(s['branch_id']) == int(br_id)
                ] or ([sec_id] if sec_id else [])

            out.append(
                EmployeeProfileDTO(
                    employee_id=e.id,
                    user_id=e.fk_user_id,
                    username=u.username if u else f'emp_{e.id}',
                    full_name_ar=e.name_ar or cls.format_user_name(u),
                    branch_id=br_id,
                    section_id=sec_id,
                    section_name=sections_map.get(sec_id, {}).get('name_ar', '') if sec_id else '',
                    is_supervisor_eligible=is_supervisor,
                    is_department_head=is_chair,
                    headed_section_ids=headed_ids,
                )
            )
        return out

    @classmethod
    def get_employee_by_user(cls, user: User) -> Optional[EmployeeProfileDTO]:
        if not user or not getattr(user, 'is_authenticated', False):
            return None
        dtos = cls._employees_qs_to_dtos(Employee.objects.filter(fk_user_id=user.id, is_deleted=False)[:1])
        return dtos[0] if dtos else None

    @classmethod
    def get_employee_by_id(cls, employee_id: int) -> Optional[EmployeeProfileDTO]:
        if not employee_id:
            return None
        dtos = cls._employees_qs_to_dtos(Employee.objects.filter(id=int(employee_id), is_deleted=False)[:1])
        return dtos[0] if dtos else None

    @classmethod
    def get_employees_map(cls, employee_ids: List[int]) -> Dict[int, EmployeeProfileDTO]:
        clean_ids = cls._clean_int_list(employee_ids)
        if not clean_ids:
            return {}
        dtos = cls._employees_qs_to_dtos(Employee.objects.filter(id__in=clean_ids, is_deleted=False))
        return {dto.employee_id: dto for dto in dtos}

    @classmethod
    def list_supervisors(
        cls,
        *,
        branch_ids: Optional[Iterable[int]] = None,
        section_id: Optional[int] = None,
        search: Optional[str] = None,
        limit: Optional[int] = 500,
    ) -> List[EmployeeProfileDTO]:
        qs = Employee.objects.filter(is_deleted=False).order_by('id')
        clean_branches = cls._clean_int_list(branch_ids)
        if branch_ids is not None:
            if not clean_branches:
                return []
            qs = qs.filter(
                Q(fk_department__fk_organization_id__in=clean_branches)
                | Q(fk_department__fk_organization_id__isnull=True, fk_user__fk_organization_id__in=clean_branches)
            )
        if search and search.strip():
            q = search.strip()
            qs = qs.filter(Q(name_ar__icontains=q) | Q(name_en__icontains=q) | Q(fk_user__username__icontains=q))

        dtos = cls._employees_qs_to_dtos(qs)
        out: List[EmployeeProfileDTO] = []
        for emp in dtos:
            if not emp.is_supervisor_eligible:
                continue
            if section_id and emp.section_id != int(section_id):
                continue
            out.append(emp)
            if limit and len(out) >= limit:
                break
        return out

    @classmethod
    def get_supervisor_active_team_counts(cls, branch_id: Optional[int] = None) -> Dict[int, int]:
        from gpms.models import ProjectTeam
        from gpms.choices import TeamStatusChoices

        qs = ProjectTeam.objects.filter(
            is_deleted=False,
            fk_supervisor_employee__isnull=False,
            status__in=[TeamStatusChoices.APPROVED, TeamStatusChoices.IN_PROGRESS],
        )
        if branch_id is not None:
            qs = qs.filter(fk_branch_id=branch_id)
        rows = qs.values('fk_supervisor_employee_id').annotate(active_count=Count('id'))
        return {int(row['fk_supervisor_employee_id']): int(row['active_count']) for row in rows}

    @classmethod
    def is_valid_supervisor(cls, employee_id: int, branch_id: Optional[int] = None) -> bool:
        emp = cls.get_employee_by_id(employee_id)
        if not emp or not emp.is_supervisor_eligible:
            return False
        if branch_id and emp.branch_id and emp.branch_id != branch_id:
            org = Organization.objects.filter(id=branch_id).first()
            if org and org.fk_parent_organization_id != emp.branch_id and emp.branch_id != org.id:
                return False
        return True
