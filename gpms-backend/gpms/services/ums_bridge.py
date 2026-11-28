"""
gpms/services/ums_bridge.py
جسر التكامل الموحد مع نظام الجامعات (UMSIntegrationBridge) — قراءة فقط (Read-Only)
يفصل تماماً بين هوية المستخدم (Core User) وكيانات الطالب (UMS Student) والموظف/المشرف (UMS Employee)
والقسم العلمي (Section) والتخصص (Specialization) والسنة الأكاديمية (AcademicYear).
"""
from dataclasses import dataclass
from typing import Dict, List, Optional, Set
from django.db import connection
from OpenSoftCoreV41.usermanager.models.User import User
from OpenSoftCoreV41.common.models.Branch import Organization
from gpms.models import SystemSetting


# قيم StudentStatusChoice المعتمدة من UMS (نظام الجامعات/system_management/choices/choices.py)
class UMSStudentStatus:
    UNDER_REVIEW          = 2  # تحت التسجيل
    ACTIVE                = 3  # مستمر (منتظم)
    WITHDRAWN             = 4  # موقف قيد
    DROPPED_OUT           = 5  # منسحب
    FROZEN                = 6  # مجمد
    TRANSFER_IN_PROGRESS  = 7  # تحت التحويل
    TRANSFERRED_OUT       = 8  # محول لجامعة أخرى
    DISMISSED             = 9  # مفصول
    INTERRUPTED           = 10 # منقطع
    GRADUATED             = 11 # خريج

    # BR10: منتظم ومؤجل مسموحان؛ موقوف ومنسحب ومفصول ومنقطع وخريج ممنوعون
    ALLOWED_STATUSES = {ACTIVE, UNDER_REVIEW}
    FORBIDDEN_STATUSES = {
        WITHDRAWN, DROPPED_OUT, FROZEN,
        TRANSFER_IN_PROGRESS, TRANSFERRED_OUT,
        DISMISSED, INTERRUPTED, GRADUATED
    }

    LABELS = {
        UNDER_REVIEW: "تحت التسجيل / مؤجل مقبول",
        ACTIVE: "منتظم / مستمر",
        WITHDRAWN: "موقف قيد",
        DROPPED_OUT: "منسحب",
        FROZEN: "مجمد",
        TRANSFER_IN_PROGRESS: "تحت التحويل",
        TRANSFERRED_OUT: "محول لجامعة أخرى",
        DISMISSED: "مفصول",
        INTERRUPTED: "منقطع",
        GRADUATED: "خريج",
    }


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
        return self.student_status in UMSStudentStatus.ALLOWED_STATUSES

    @property
    def status_label(self) -> str:
        return UMSStudentStatus.LABELS.get(self.student_status, "غير معروف")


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


class UMSIntegrationBridge:
    """
    الواجهة المرجعية الوحيدة لقراءة بيانات نظام الجامعات (UMS) و OpenSoftCore.
    تقرأ من جداول UMS الفعلية إن وجدت في قاعدة البيانات المشتركة،
    أو من سجل التكامل الأكاديمي المعتمد في SystemSetting وبيانات المستخدمين.
    """

    SETTING_REGISTRY_KEY = 'UMS_INTEGRATION_REGISTRY'

    @staticmethod
    def format_user_name(user) -> str:
        if not user:
            return ""
        fn = (getattr(user, 'first_name', '') or '').strip()
        ln = (getattr(user, 'last_name', '') or '').strip()
        full = f"{fn} {ln}".strip()
        return full or getattr(user, 'username', '') or ''

    DEFAULT_SECTIONS = {
        101: {"id": 101, "name_ar": "قسم علوم الحاسوب والذكاء الاصطناعي", "code": "CS-AI", "college_id": 1},
        102: {"id": 102, "name_ar": "قسم هندسة البرمجيات ونظم المعلومات", "code": "SE-IS", "college_id": 1},
        103: {"id": 103, "name_ar": "قسم الأمن السيبراني والشبكات", "code": "CYB-NET", "college_id": 1},
    }

    DEFAULT_SPECIALIZATIONS = {
        101: {"id": 101, "name_ar": "علوم الحاسوب", "code": "CS", "section_id": 101},
        102: {"id": 102, "name_ar": "الذكاء الاصطناعي وعلم البيانات", "code": "AI", "section_id": 101},
        103: {"id": 103, "name_ar": "نظم المعلومات وهندسة البرمجيات", "code": "SE", "section_id": 102},
        104: {"id": 104, "name_ar": "الأمن السيبراني والشبكات", "code": "CYB", "section_id": 103},
    }

    DEFAULT_ACADEMIC_YEARS = {
        2024: "2024/2025",
        2025: "2025/2026",
        2026: "2026/2027",
        2027: "2027/2028",
    }

    @classmethod
    def _get_custom_registry(cls) -> dict:
        setting = SystemSetting.objects.filter(key=cls.SETTING_REGISTRY_KEY, is_deleted=False).first()
        if setting and isinstance(setting.value, dict):
            return setting.value
        return {}

    @classmethod
    def _has_table(cls, table_name: str) -> bool:
        try:
            return table_name in connection.introspection.table_names()
        except Exception:
            return False

    @classmethod
    def _table_columns(cls, table_name: str) -> Set[str]:
        try:
            with connection.cursor() as cursor:
                return {col.name for col in connection.introspection.get_table_description(cursor, table_name)}
        except Exception:
            return set()

    # ─────────────────────────────────────────────────────────────────────────
    # 🏛️ الأقسام والتخصصات والسنوات الأكاديمية
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    def get_sections_map(cls, section_ids: Optional[List[int]] = None) -> Dict[int, dict]:
        reg = cls._get_custom_registry()
        real_rows: Dict[int, dict] = {}

        if cls._has_table('system_management_section'):
            try:
                cols = cls._table_columns('system_management_section')
                code_col = 'section_code' if 'section_code' in cols else ("code" if 'code' in cols else "''")
                col_fk = 'fk_college_id' if 'fk_college_id' in cols else 'NULL'
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT id, name_ar, {code_col}, {col_fk} FROM system_management_section WHERE is_deleted = FALSE"
                    )
                    for row in cursor.fetchall():
                        real_rows[row[0]] = {
                            "id": row[0],
                            "name_ar": row[1],
                            "code": row[2] or f"SEC-{row[0]}",
                            "college_id": row[3],
                        }
            except Exception:
                pass
        elif cls._has_table('coordination_acceptance_section'):
            try:
                cols = cls._table_columns('coordination_acceptance_section')
                code_col = 'section_code' if 'section_code' in cols else ("''" if 'code' not in cols else 'code')
                col_fk = 'fk_college_id' if 'fk_college_id' in cols else 'NULL'
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT id, name_ar, {code_col}, {col_fk} FROM coordination_acceptance_section WHERE is_deleted = FALSE"
                    )
                    for row in cursor.fetchall():
                        real_rows[row[0]] = {
                            "id": row[0],
                            "name_ar": row[1],
                            "code": row[2] or f"SEC-{row[0]}",
                            "college_id": row[3],
                        }
            except Exception:
                pass

        result = dict(real_rows) if real_rows else dict(cls.DEFAULT_SECTIONS)
        for k, v in (reg.get('sections') or {}).items():
            try:
                result[int(k)] = v
            except (TypeError, ValueError):
                pass

        if section_ids is not None:
            return {sid: result.get(sid, {"id": sid, "name_ar": f"القسم الأكاديمي #{sid}", "code": f"SEC-{sid}"}) for sid in section_ids if sid}
        return result

    @classmethod
    def get_specializations_map(cls, spec_ids: Optional[List[int]] = None) -> Dict[int, dict]:
        reg = cls._get_custom_registry()
        real_rows: Dict[int, dict] = {}

        if cls._has_table('system_management_specialization'):
            try:
                cols = cls._table_columns('system_management_specialization')
                code_col = 'specialization_code' if 'specialization_code' in cols else ("code" if 'code' in cols else "''")
                college_sel = 'fk_college_id' if 'fk_college_id' in cols else 'NULL'
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT id, name_ar, {code_col}, fk_section_id, {college_sel} "
                        "FROM system_management_specialization WHERE is_deleted = FALSE"
                    )
                    for row in cursor.fetchall():
                        real_rows[row[0]] = {
                            "id": row[0],
                            "name_ar": row[1],
                            "code": row[2] or f"SPEC-{row[0]}",
                            "section_id": row[3],
                            "college_id": row[4],
                        }
            except Exception:
                pass
        elif cls._has_table('coordination_acceptance_major'):
            try:
                cols = cls._table_columns('coordination_acceptance_major')
                sec_col = 'fk_section_id' if 'fk_section_id' in cols else 'NULL'
                col_fk = 'fk_college_id' if 'fk_college_id' in cols else 'NULL'
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT id, name_ar, {sec_col}, {col_fk} FROM coordination_acceptance_major WHERE is_deleted = FALSE"
                    )
                    for row in cursor.fetchall():
                        real_rows[row[0]] = {
                            "id": row[0],
                            "name_ar": row[1],
                            "code": f"SP-{row[0]}",
                            "section_id": row[2],
                            "college_id": row[3],
                        }
            except Exception:
                pass

        result = dict(real_rows) if real_rows else dict(cls.DEFAULT_SPECIALIZATIONS)
        for k, v in (reg.get('specializations') or {}).items():
            try:
                result[int(k)] = v
            except (TypeError, ValueError):
                pass

        if spec_ids is not None:
            return {sid: result.get(sid, {"id": sid, "name_ar": f"تخصص #{sid}", "code": f"SP-{sid}", "section_id": 101}) for sid in spec_ids if sid}
        return result

    @classmethod
    def get_academic_years_map(cls, year_ids: Optional[List[int]] = None) -> Dict[int, str]:
        reg = cls._get_custom_registry()
        real_rows: Dict[int, str] = {}

        if cls._has_table('system_management_academicyear'):
            try:
                cols = cls._table_columns('system_management_academicyear')
                order_clause = "ORDER BY is_cournt DESC, id DESC" if 'is_cournt' in cols else "ORDER BY id DESC"
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT id, year_m FROM system_management_academicyear WHERE is_deleted = FALSE {order_clause}"
                    )
                    for row in cursor.fetchall():
                        real_rows[row[0]] = str(row[1])
            except Exception:
                pass
        elif cls._has_table('students_academicyear'):
            try:
                cols = cls._table_columns('students_academicyear')
                label_col = 'year_m' if 'year_m' in cols else ('name_ar' if 'name_ar' in cols else 'id')
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT id, {label_col} FROM students_academicyear WHERE is_deleted = FALSE ORDER BY id DESC"
                    )
                    for row in cursor.fetchall():
                        real_rows[row[0]] = str(row[1])
            except Exception:
                pass

        result = dict(real_rows) if real_rows else dict(cls.DEFAULT_ACADEMIC_YEARS)
        for k, v in (reg.get('academic_years') or {}).items():
            try:
                result[int(k)] = str(v)
            except (TypeError, ValueError):
                pass

        if year_ids is not None:
            out = {}
            for yid in year_ids:
                if not yid:
                    continue
                if yid in result:
                    out[yid] = result[yid]
                elif 2000 <= int(yid) <= 2100:
                    out[yid] = f"{yid}/{int(yid) + 1}"
                else:
                    out[yid] = f"سنة أكاديمية #{yid}"
            return out
        return result

    @classmethod
    def get_current_academic_year_from_ums(cls) -> Optional[int]:
        """استرجاع معرّف السنة الأكاديمية الحالية (is_cournt = TRUE) مباشرة من جدول UMS إن وجد."""
        if not cls._has_table('system_management_academicyear'):
            return None
        try:
            cols = cls._table_columns('system_management_academicyear')
            with connection.cursor() as cursor:
                if 'is_cournt' in cols:
                    cursor.execute(
                        "SELECT id FROM system_management_academicyear "
                        "WHERE is_deleted = FALSE AND is_cournt = TRUE ORDER BY id DESC LIMIT 1"
                    )
                    row = cursor.fetchone()
                    if row:
                        return int(row[0])
                cursor.execute(
                    "SELECT id FROM system_management_academicyear WHERE is_deleted = FALSE ORDER BY id DESC LIMIT 1"
                )
                row = cursor.fetchone()
                return int(row[0]) if row else None
        except Exception:
            return None

    @classmethod
    def get_academic_year_label(cls, year_id: Optional[int]) -> str:
        if not year_id:
            return "غير محدد"
        m = cls.get_academic_years_map([int(year_id)])
        return m.get(int(year_id), f"{year_id}/{int(year_id) + 1}")

    # ─────────────────────────────────────────────────────────────────────────
    # 🎓 بيانات الطلاب والأهلية الأكاديمية (Student & StudentBatch)
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    def _get_user_active_group_names(cls, user) -> Set[str]:
        """استرجاع أسماء مجموعات Core النشطة للمستخدم دون استعلامات زائدة إن كانت محملة مسبقاً."""
        group_names: Set[str] = set()
        if not user:
            return group_names
        try:
            prefetched = getattr(user, '_prefetched_objects_cache', None)
            if isinstance(prefetched, dict) and 'groups' in prefetched:
                for g in prefetched['groups']:
                    if not getattr(g, 'is_active', True):
                        continue
                    g_en = getattr(g, 'name_en', None)
                    g_ar = getattr(g, 'name_ar', None)
                    if g_en:
                        group_names.add(g_en.strip().lower())
                    if g_ar:
                        group_names.add(g_ar.strip().lower())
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
    def _build_student_dto_from_user(
        cls,
        user: User,
        override_meta: Optional[dict] = None,
        *,
        registry: Optional[dict] = None,
        sections_map: Optional[Dict[int, dict]] = None,
        specs_map: Optional[Dict[int, dict]] = None,
        default_year: Optional[int] = None,
    ) -> Optional[StudentProfileDTO]:
        if not user:
            return None
        meta = override_meta or {}
        reg = registry if registry is not None else cls._get_custom_registry()
        student_overrides = (reg.get('students_by_username') or {}).get(user.username, {})
        if not student_overrides:
            student_overrides = (reg.get('students_by_id') or {}).get(str(user.id), {})

        merged = {**student_overrides, **meta}

        # التحقق من أن المستخدم طالب فعلاً عبر Core UserType أو مجموعة الطلاب أو سجل UMS (وليس اسم المستخدم)
        ut_name = getattr(getattr(user, 'fk_user_type', None), 'name_en', '') or ''
        ut_id = getattr(user, 'fk_user_type_id', None)
        group_names = cls._get_user_active_group_names(user)
        is_student_user = (
            ut_id == 2
            or ut_name.lower() == 'student'
            or 'r07' in group_names
            or 'gpms students' in group_names
            or 'مجموعة الطلاب' in group_names
            or bool(merged)
        )
        if not is_student_user:
            return None

        # تحديد التخصص والقسم الافتراضي الواقعي في وضع التطوير المستقل فقط (عند غياب جداول UMS/البوابة)
        default_spec = 101
        default_sec = 101
        default_level = 4
        if not cls._has_table('student_affairs_student') and not cls._has_table('students_student'):
            if 'hind' in user.username:
                default_spec = 102
                default_sec = 101
            elif 'sara' in user.username:
                default_spec = 103
                default_sec = 102

        spec_id = int(merged.get('specialization_id') or default_spec)
        resolved_specs = specs_map if specs_map is not None else cls.get_specializations_map([spec_id])
        spec_info = resolved_specs.get(spec_id, {"name_ar": "علوم الحاسوب", "section_id": default_sec})

        sec_id = int(merged.get('section_id') or spec_info.get('section_id') or default_sec)
        resolved_secs = sections_map if sections_map is not None else cls.get_sections_map([sec_id])
        sec_info = resolved_secs.get(sec_id, {"name_ar": "قسم علوم الحاسوب"})

        branch_id = int(merged.get('branch_id') or getattr(user, 'fk_organization_id', None) or 1)
        branch_name = getattr(getattr(user, 'fk_organization', None), 'name_ar', '') or 'كلية الحاسوب والذكاء الاصطناعي'

        if default_year is None:
            from .settings_service import SettingsService
            default_year = SettingsService.get_current_academic_year_id(branch_id=branch_id)
        student_id = int(merged.get('student_id', user.id))
        batch_id = int(merged.get('student_batch_id', (default_year * 100) + student_id))
        level_number = int(merged.get('level_number', default_level))
        academic_year_id = int(merged.get('academic_year_id', default_year))
        student_status = int(merged.get('student_status', UMSStudentStatus.ACTIVE))
        study_type = int(merged.get('study_type') or 1)
        college_id = int(merged.get('college_id') or spec_info.get('college_id') or sec_info.get('college_id') or 1)

        full_name = merged.get('full_name_ar') or cls.format_user_name(user) or user.username

        return StudentProfileDTO(
            student_id=student_id,
            user_id=user.id,
            username=user.username,
            full_name_ar=full_name,
            academic_no=str(merged.get('academic_no', f"{default_year}{student_id:04d}")),
            student_batch_id=batch_id,
            branch_id=branch_id,
            branch_name=branch_name,
            college_id=college_id,
            section_id=sec_id,
            section_name=sec_info.get('name_ar', ''),
            specialization_id=spec_id,
            specialization_name=spec_info.get('name_ar', ''),
            level_number=level_number,
            academic_year_id=academic_year_id,
            student_status=student_status,
            study_type=study_type,
        )

    @classmethod
    def _query_ums_student_batch(cls, cursor, student_id: int) -> Optional[dict]:
        """قراءة الدفعة الحالية للطالب من student_affairs_studentbatch مع academic_affairs_batch وacademic_affairs_level."""
        if not cls._has_table('student_affairs_studentbatch'):
            return None
        sb_cols = cls._table_columns('student_affairs_studentbatch')
        has_level_tbl = cls._has_table('academic_affairs_level')
        has_batch_tbl = cls._has_table('academic_affairs_batch') and 'fk_batch_id' in sb_cols
        acad_no_sel = 'sb.academic_no' if 'academic_no' in sb_cols else 'NULL'
        level_sel = 'COALESCE(l.level, sb.fk_current_level_id)' if has_level_tbl else 'sb.fk_current_level_id'
        spec_sel = 'b.fk_specialization_id' if has_batch_tbl else 'NULL'
        joins = []
        if has_level_tbl:
            joins.append("LEFT JOIN academic_affairs_level l ON l.id = sb.fk_current_level_id")
        if has_batch_tbl:
            joins.append("LEFT JOIN academic_affairs_batch b ON b.id = sb.fk_batch_id")
        join_sql = "\n".join(joins)
        cursor.execute(
            f"""
            SELECT sb.id, sb.fk_branch_id, sb.fk_academic_year_id, sb.student_status,
                   {level_sel}, {acad_no_sel}, {spec_sel}
            FROM student_affairs_studentbatch sb
            {join_sql}
            WHERE sb.fk_student_id = %s AND sb.is_current = TRUE AND sb.is_deleted = FALSE
            ORDER BY sb.id DESC LIMIT 1
            """,
            [int(student_id)],
        )
        row = cursor.fetchone()
        if not row:
            return None
        return {
            'batch_id': row[0],
            'branch_id': row[1],
            'academic_year_id': row[2],
            'student_status': row[3],
            'level_number': row[4],
            'academic_no': row[5],
            'specialization_id': row[6],
        }

    @classmethod
    def _fetch_portal_student_row(cls, *, user_id: Optional[int] = None, student_id: Optional[int] = None) -> Optional[dict]:
        """قراءة بيانات الطالب من جداول البوابة (students_student + students_studentacademic) عند العمل على قاعدة البوابة."""
        if not cls._has_table('students_student'):
            return None
        try:
            s_cols = cls._table_columns('students_student')
            name_col = 'full_name_ar' if 'full_name_ar' in s_cols else ('name_ar' if 'name_ar' in s_cols else 'id')
            acad_col = 'academic_no' if 'academic_no' in s_cols else ('academice_no' if 'academice_no' in s_cols else 'NULL')
            org_col = 'fk_org_id' if 'fk_org_id' in s_cols else ('fk_organization_id' if 'fk_organization_id' in s_cols else 'NULL')
            where_col = 'id' if student_id is not None else 'fk_user_id'
            where_val = int(student_id) if student_id is not None else int(user_id)
            with connection.cursor() as cursor:
                cursor.execute(
                    f"""
                    SELECT id, fk_user_id, {name_col}, {acad_col}, {org_col}
                    FROM students_student
                    WHERE {where_col} = %s AND is_deleted = FALSE
                    LIMIT 1
                    """,
                    [where_val],
                )
                row = cursor.fetchone()
                if not row:
                    return None
                s_id, fk_u_id, full_name, acad_no, org_id = row
                out = {
                    'student_id': int(s_id),
                    'user_id': int(fk_u_id) if fk_u_id else None,
                    'full_name_ar': str(full_name) if full_name else None,
                    'academic_no': str(acad_no) if acad_no else None,
                    'branch_id': int(org_id) if org_id else None,
                }
                if cls._has_table('students_studentacademic'):
                    sa_cols = cls._table_columns('students_studentacademic')
                    sa_org = 'fk_org_id' if 'fk_org_id' in sa_cols else 'NULL'
                    sa_spec = 'fk_major_id' if 'fk_major_id' in sa_cols else 'NULL'
                    sa_year = 'fk_academic_year_id' if 'fk_academic_year_id' in sa_cols else 'NULL'
                    cursor.execute(
                        f"""
                        SELECT id, {sa_org}, {sa_spec}, {sa_year}
                        FROM students_studentacademic
                        WHERE fk_student_id = %s AND is_deleted = FALSE
                        ORDER BY id DESC LIMIT 1
                        """,
                        [int(s_id)],
                    )
                    sa_row = cursor.fetchone()
                    if sa_row:
                        out['student_batch_id'] = int(sa_row[0])
                        if sa_row[1]:
                            out['branch_id'] = int(sa_row[1])
                        if sa_row[2]:
                            out['specialization_id'] = int(sa_row[2])
                        if sa_row[3]:
                            out['academic_year_id'] = int(sa_row[3])
                return out
        except Exception:
            return None

    @classmethod
    def get_student_by_user(cls, user: User) -> Optional[StudentProfileDTO]:
        if not user or not getattr(user, 'is_authenticated', False):
            return None

        # 1. الفحص في جداول UMS الفعلية إن وجدت (متوافق مع PostgreSQL وSQLite)
        if cls._has_table('student_affairs_student'):
            try:
                s_cols = cls._table_columns('student_affairs_student')
                study_type_sel = 's.study_type' if 'study_type' in s_cols else '1'
                spec_sel = 's.fk_coordinations_specialization_id' if 'fk_coordinations_specialization_id' in s_cols else 'NULL'
                acad_sel = 's.academice_no' if 'academice_no' in s_cols else ('s.academic_no' if 'academic_no' in s_cols else 'NULL')
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"""
                        SELECT s.id, s.full_name_ar, {acad_sel}, {spec_sel}, {study_type_sel}
                        FROM student_affairs_student s
                        WHERE s.fk_user_id = %s AND s.is_deleted = FALSE
                        LIMIT 1
                        """,
                        [user.id]
                    )
                    row = cursor.fetchone()
                    if row:
                        from .settings_service import SettingsService
                        s_id, full_name, s_acad_no, s_spec_id, s_study_type = row
                        branch_id = getattr(user, 'fk_organization_id', None) or 1
                        default_year = SettingsService.get_current_academic_year_id(branch_id=branch_id)
                        b_info = cls._query_ums_student_batch(cursor, s_id) or {}
                        batch_id = b_info.get('batch_id') or default_year
                        branch_id = b_info.get('branch_id') or branch_id
                        acad_year_id = b_info.get('academic_year_id') or default_year
                        s_status = b_info.get('student_status') or UMSStudentStatus.ACTIVE
                        level_no = b_info.get('level_number') or 4
                        acad_no = (b_info.get('academic_no') or '').strip() or s_acad_no or f"{default_year}{s_id:04d}"
                        spec_id = b_info.get('specialization_id') or s_spec_id or 101

                        return cls._build_student_dto_from_user(user, {
                            'student_id': s_id,
                            'full_name_ar': full_name,
                            'academic_no': acad_no,
                            'specialization_id': spec_id,
                            'student_batch_id': batch_id,
                            'branch_id': branch_id,
                            'academic_year_id': acad_year_id,
                            'student_status': s_status,
                            'level_number': level_no,
                            'study_type': s_study_type or 1,
                        })
            except Exception:
                pass

        # 2. الفحص في جداول البوابة (students_student) إن كانت موجودة
        portal_row = cls._fetch_portal_student_row(user_id=user.id)
        if portal_row:
            return cls._build_student_dto_from_user(user, {k: v for k, v in portal_row.items() if v is not None})

        # 3. القراءة من السجل الأكاديمي وحسابات الطلاب المعتمدة (وضع التشغيل المستقل)
        return cls._build_student_dto_from_user(user)

    @classmethod
    def _fetch_ums_student_dto_by_id(cls, student_id: int) -> Optional[StudentProfileDTO]:
        """قراءة سجل طالب حقيقي من student_affairs_student أو جداول البوابة عند العمل داخل UMS/البوابة."""
        if not cls._has_table('student_affairs_student'):
            portal_row = cls._fetch_portal_student_row(student_id=int(student_id))
            if portal_row and portal_row.get('user_id'):
                user = User.objects.select_related('fk_organization', 'fk_user_type').filter(id=portal_row['user_id']).first()
                if user:
                    return cls._build_student_dto_from_user(user, {k: v for k, v in portal_row.items() if v is not None})
            return None
        try:
            s_cols = cls._table_columns('student_affairs_student')
            study_type_sel = 's.study_type' if 'study_type' in s_cols else '1'
            spec_sel = 's.fk_coordinations_specialization_id' if 'fk_coordinations_specialization_id' in s_cols else 'NULL'
            acad_sel = 's.academice_no' if 'academice_no' in s_cols else ('s.academic_no' if 'academic_no' in s_cols else 'NULL')
            with connection.cursor() as cursor:
                cursor.execute(
                    f"""
                    SELECT s.id, s.fk_user_id, s.full_name_ar, {acad_sel}, {spec_sel}, {study_type_sel}
                    FROM student_affairs_student s
                    WHERE s.id = %s AND s.is_deleted = FALSE
                    LIMIT 1
                    """,
                    [int(student_id)],
                )
                row = cursor.fetchone()
                if not row:
                    return None
                s_id, fk_user_id, full_name, s_acad_no, s_spec_id, s_study_type = row
                user = User.objects.select_related('fk_organization', 'fk_user_type').filter(id=fk_user_id).first() if fk_user_id else None
                from .settings_service import SettingsService
                branch_id = getattr(user, 'fk_organization_id', None) or 1
                default_year = SettingsService.get_current_academic_year_id(branch_id=branch_id)
                b_info = cls._query_ums_student_batch(cursor, s_id) or {}
                batch_id = b_info.get('batch_id') or default_year
                branch_id = b_info.get('branch_id') or branch_id
                acad_year_id = b_info.get('academic_year_id') or default_year
                s_status = b_info.get('student_status') or UMSStudentStatus.ACTIVE
                level_no = b_info.get('level_number') or 4
                acad_no = (b_info.get('academic_no') or '').strip() or s_acad_no or f"{default_year}{s_id:04d}"
                spec_id = b_info.get('specialization_id') or s_spec_id or 101

                overrides = {
                    'student_id': s_id,
                    'full_name_ar': full_name,
                    'academic_no': acad_no,
                    'specialization_id': spec_id,
                    'student_batch_id': batch_id,
                    'branch_id': branch_id,
                    'academic_year_id': acad_year_id,
                    'student_status': s_status,
                    'level_number': level_no,
                    'study_type': s_study_type or 1,
                }
                if user:
                    return cls._build_student_dto_from_user(user, overrides)
                specs = cls.get_specializations_map([spec_id])
                spec_info = specs.get(spec_id, {})
                sec_id = spec_info.get('section_id') or 101
                sec_info = cls.get_sections_map([sec_id]).get(sec_id, {})
                college_id = spec_info.get('college_id') or sec_info.get('college_id') or 1
                return StudentProfileDTO(
                    student_id=int(s_id),
                    user_id=fk_user_id,
                    username=f'student_{s_id}',
                    full_name_ar=full_name or f'طالب #{s_id}',
                    academic_no=str(overrides['academic_no']),
                    student_batch_id=int(batch_id),
                    branch_id=int(branch_id),
                    branch_name='الجامعة',
                    college_id=int(college_id),
                    section_id=int(sec_id),
                    section_name=sec_info.get('name_ar', ''),
                    specialization_id=int(spec_id),
                    specialization_name=spec_info.get('name_ar', ''),
                    level_number=int(level_no),
                    academic_year_id=int(acad_year_id),
                    student_status=int(s_status),
                    study_type=int(s_study_type or 1),
                )
        except Exception:
            return None

    @classmethod
    def get_student_by_id(cls, student_id: int) -> Optional[StudentProfileDTO]:
        if not student_id:
            return None

        # 1. أولوية لجداول UMS الحقيقية عند العمل داخل نظام الجامعة (student.id != user.id)
        ums_dto = cls._fetch_ums_student_dto_by_id(int(student_id))
        if ums_dto:
            return ums_dto

        reg = cls._get_custom_registry()
        by_id = (reg.get('students_by_id') or {}).get(str(student_id))
        if by_id:
            user = None
            if by_id.get('user_id'):
                user = User.objects.filter(id=by_id['user_id']).first()
            if user:
                return cls._build_student_dto_from_user(user, by_id)
            from .settings_service import SettingsService
            default_year = SettingsService.get_current_academic_year_id(branch_id=int(by_id.get('branch_id', 1)))
            spec_id = int(by_id.get('specialization_id', 101))
            sec_id = int(by_id.get('section_id', 101))
            return StudentProfileDTO(
                student_id=int(student_id),
                user_id=by_id.get('user_id'),
                username=by_id.get('username', f'student_{student_id}'),
                full_name_ar=by_id.get('full_name_ar', f'طالب أكاديمي #{student_id}'),
                academic_no=str(by_id.get('academic_no', f'{default_year}{int(student_id):04d}')),
                student_batch_id=int(by_id.get('student_batch_id', (default_year * 100) + int(student_id))),
                branch_id=int(by_id.get('branch_id', 1)),
                branch_name=by_id.get('branch_name', 'كلية الحاسوب والذكاء الاصطناعي'),
                college_id=1,
                section_id=sec_id,
                section_name=cls.get_sections_map([sec_id]).get(sec_id, {}).get('name_ar', ''),
                specialization_id=spec_id,
                specialization_name=cls.get_specializations_map([spec_id]).get(spec_id, {}).get('name_ar', ''),
                level_number=int(by_id.get('level_number', 4)),
                academic_year_id=int(by_id.get('academic_year_id', default_year)),
                student_status=int(by_id.get('student_status', UMSStudentStatus.ACTIVE)),
            )

        # Fallback مستقل (عند عدم وجود جدول student_affairs_student فقط)
        if not cls._has_table('student_affairs_student'):
            user = User.objects.select_related('fk_organization', 'fk_user_type').filter(id=student_id).first()
            if user:
                return cls._build_student_dto_from_user(user)
        return None

    @classmethod
    def get_students_map(cls, student_ids: List[int]) -> Dict[int, StudentProfileDTO]:
        clean_ids = list({int(sid) for sid in student_ids if sid})
        if not clean_ids:
            return {}

        result: Dict[int, StudentProfileDTO] = {}
        # في بيئة UMS الحقيقية: قراءة مباشرة من student_affairs_student بدلاً من افتراض student_id == user_id
        if cls._has_table('student_affairs_student'):
            for sid in clean_ids:
                dto = cls.get_student_by_id(sid)
                if dto:
                    result[sid] = dto
            return result

        users = User.objects.select_related('fk_organization', 'fk_user_type').filter(id__in=clean_ids)
        user_map = {u.id: u for u in users}

        for sid in clean_ids:
            if sid in user_map:
                dto = cls._build_student_dto_from_user(user_map[sid])
                if dto:
                    result[sid] = dto
                    continue
            dto = cls.get_student_by_id(sid)
            if dto:
                result[sid] = dto
        return result

    # ─────────────────────────────────────────────────────────────────────────
    # 👨‍🏫 بيانات المشرفين ورؤساء الأقسام (Employees & Supervisors)
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    def _fetch_ums_employee_row(cls, *, user_id: Optional[int] = None, employee_id: Optional[int] = None) -> Optional[dict]:
        """
        قراءة بيانات الموظف/المشرف من:
        1. جدول UMS الحقيقي `employee_affairs_employee` (الأعمدة الفعلية: `name_ar`, `fk_department_id` ← `employee_affairs_department.fk_organization_id`)
           مع توافق خلفي مع الجداول التي تملك `full_name_ar` / `fk_organization_id`.
        2. جدول البوابة `courses_instructor` عند التشغيل داخل قاعدة البوابة.
        """
        if cls._has_table('employee_affairs_employee'):
            try:
                emp_cols = cls._table_columns('employee_affairs_employee')
                name_sel = 'e.name_ar' if 'name_ar' in emp_cols else ('e.full_name_ar' if 'full_name_ar' in emp_cols else "''")
                has_dept_tbl = cls._has_table('employee_affairs_department') and 'fk_department_id' in emp_cols
                has_user_tbl = cls._has_table('usermanager_user')
                if 'fk_organization_id' in emp_cols:
                    org_sel = 'e.fk_organization_id'
                    join_sql = ''
                elif has_dept_tbl and has_user_tbl:
                    org_sel = 'COALESCE(d.fk_organization_id, u.fk_organization_id)'
                    join_sql = (
                        "LEFT JOIN employee_affairs_department d ON d.id = e.fk_department_id\n"
                        "LEFT JOIN usermanager_user u ON u.id = e.fk_user_id"
                    )
                elif has_dept_tbl:
                    org_sel = 'd.fk_organization_id'
                    join_sql = "LEFT JOIN employee_affairs_department d ON d.id = e.fk_department_id"
                elif has_user_tbl:
                    org_sel = 'u.fk_organization_id'
                    join_sql = "LEFT JOIN usermanager_user u ON u.id = e.fk_user_id"
                else:
                    org_sel = 'NULL'
                    join_sql = ''

                if employee_id is not None:
                    where_sql = "e.id = %s"
                    param = int(employee_id)
                elif user_id is not None:
                    where_sql = "e.fk_user_id = %s"
                    param = int(user_id)
                else:
                    return None

                with connection.cursor() as cursor:
                    cursor.execute(
                        f"""
                        SELECT e.id, e.fk_user_id, {name_sel}, {org_sel}
                        FROM employee_affairs_employee e
                        {join_sql}
                        WHERE {where_sql} AND e.is_deleted = FALSE
                        LIMIT 1
                        """,
                        [param],
                    )
                    row = cursor.fetchone()
                    if not row:
                        return None
                    emp_id, fk_u_id, full_name_ar, org_id = row
                    is_dept_mgr = False
                    if cls._has_table('employee_affairs_department'):
                        try:
                            cursor.execute(
                                """
                                SELECT 1 FROM employee_affairs_department
                                WHERE fk_employee_manager_id = %s AND is_deleted = FALSE
                                LIMIT 1
                                """,
                                [int(emp_id)],
                            )
                            is_dept_mgr = cursor.fetchone() is not None
                        except Exception:
                            pass
                    is_faculty = False
                    if cls._has_table('postgraduate_studies_facultymember'):
                        try:
                            cursor.execute(
                                """
                                SELECT 1 FROM postgraduate_studies_facultymember
                                WHERE fk_employee_id = %s AND is_deleted = FALSE
                                LIMIT 1
                                """,
                                [int(emp_id)],
                            )
                            is_faculty = cursor.fetchone() is not None
                        except Exception:
                            pass
                    out = {
                        'employee_id': int(emp_id),
                        'user_id': int(fk_u_id) if fk_u_id else None,
                        'full_name_ar': full_name_ar,
                        'branch_id': int(org_id) if org_id else None,
                        'is_department_head': is_dept_mgr,
                    }
                    if is_faculty:
                        out['is_supervisor_eligible'] = True
                    return out
            except Exception:
                return None

        # دعم قاعدة بيانات البوابة (courses_instructor) عند غياب employee_affairs_employee
        if cls._has_table('courses_instructor'):
            try:
                inst_cols = cls._table_columns('courses_instructor')
                name_sel = 'name_ar' if 'name_ar' in inst_cols else ('full_name_ar' if 'full_name_ar' in inst_cols else "''")
                org_sel = 'fk_org_id' if 'fk_org_id' in inst_cols else ('fk_organization_id' if 'fk_organization_id' in inst_cols else 'NULL')
                if employee_id is not None:
                    where_sql, param = "id = %s", int(employee_id)
                elif user_id is not None:
                    where_sql, param = "fk_user_id = %s", int(user_id)
                else:
                    return None
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT id, fk_user_id, {name_sel}, {org_sel} FROM courses_instructor "
                        f"WHERE {where_sql} AND is_deleted = FALSE LIMIT 1",
                        [param],
                    )
                    row = cursor.fetchone()
                    if not row:
                        return None
                    return {
                        'employee_id': int(row[0]),
                        'user_id': int(row[1]) if row[1] else None,
                        'full_name_ar': row[2],
                        'branch_id': int(row[3]) if row[3] else None,
                        'is_supervisor_eligible': True,
                    }
            except Exception:
                return None
        return None

    @classmethod
    def get_employee_by_user(cls, user: User) -> Optional[EmployeeProfileDTO]:
        if not user or not getattr(user, 'is_authenticated', False):
            return None
        ums_emp = cls._fetch_ums_employee_row(user_id=user.id)
        return cls._build_employee_dto(user, ums_emp=ums_emp)

    @classmethod
    def get_employee_by_id(cls, employee_id: int) -> Optional[EmployeeProfileDTO]:
        if not employee_id:
            return None
        ums_emp = cls._fetch_ums_employee_row(employee_id=int(employee_id))
        if ums_emp and ums_emp.get('user_id'):
            user = User.objects.select_related('fk_organization', 'fk_user_type').filter(id=ums_emp['user_id']).first()
            if user:
                return cls._build_employee_dto(user, ums_emp=ums_emp)
        if not cls._has_table('employee_affairs_employee') and not cls._has_table('courses_instructor'):
            user = User.objects.select_related('fk_organization', 'fk_user_type').filter(id=employee_id).first()
            if user:
                return cls._build_employee_dto(user)
        return None

    @classmethod
    def _build_employee_dto(
        cls,
        user: User,
        *,
        registry: Optional[dict] = None,
        sections_map: Optional[Dict[int, dict]] = None,
        ums_emp: Optional[dict] = None,
    ) -> Optional[EmployeeProfileDTO]:
        reg = registry if registry is not None else cls._get_custom_registry()
        emp_meta = dict((reg.get('employees_by_username') or {}).get(user.username, {}) or {})
        if not emp_meta:
            emp_meta = dict((reg.get('employees_by_id') or {}).get(str(user.id), {}) or {})
        if ums_emp:
            for k, v in ums_emp.items():
                if v is not None and k not in emp_meta:
                    emp_meta[k] = v

        ut_id = getattr(user, 'fk_user_type_id', None)
        ut_name = (getattr(getattr(user, 'fk_user_type', None), 'name_en', '') or '').lower()
        group_names = cls._get_user_active_group_names(user)

        is_student = (
            (
                ut_id == 2
                or ut_name == 'student'
                or 'r07' in group_names
                or 'gpms students' in group_names
                or 'مجموعة الطلاب' in group_names
            )
            and not emp_meta
        )
        if is_student:
            return None

        # تحديد رئاسة القسم حصراً من مجموعة Core أو البيانات الوصفية الصريحة (دون أي مطابقة نصية لاسم المستخدم)
        is_chair_group = (
            'r05' in group_names
            or 'gpms department heads' in group_names
            or 'مجموعة رؤساء الأقسام' in group_names
        )
        is_chair = is_chair_group or bool(emp_meta.get('is_department_head', False))

        # الأهلية للإشراف افتراضياً False ما لم يكن معلماً (ut_id==5) أو ضمن مجموعة المشرفين/المديرين أو مُصرحاً له صراحة
        if 'is_supervisor_eligible' in emp_meta:
            is_supervisor = bool(emp_meta.get('is_supervisor_eligible'))
        else:
            is_supervisor = (
                ut_id == 5
                or ut_name == 'teacher'
                or 'r06' in group_names
                or 'gpms supervisors' in group_names
                or 'مجموعة المشرفين الأكاديميين' in group_names
                or 'r01' in group_names
                or 'gpms administrators' in group_names
                or 'مجموعة مديري gpms' in group_names
            )

        sec_id = int(emp_meta.get('section_id', 101))
        headed_sections = emp_meta.get('headed_section_ids')
        if headed_sections is None:
            headed_sections = [101, 102, 103] if is_chair else []

        resolved_secs = sections_map if sections_map is not None else cls.get_sections_map([sec_id])
        sec_name = resolved_secs.get(sec_id, {}).get('name_ar', 'قسم علوم الحاسوب')

        return EmployeeProfileDTO(
            employee_id=int(emp_meta.get('employee_id', user.id)),
            user_id=user.id,
            username=user.username,
            full_name_ar=emp_meta.get('full_name_ar') or cls.format_user_name(user) or user.username,
            branch_id=emp_meta.get('branch_id') or getattr(user, 'fk_organization_id', None),
            section_id=sec_id,
            section_name=sec_name,
            is_supervisor_eligible=is_supervisor,
            is_department_head=is_chair,
            headed_section_ids=[int(x) for x in headed_sections],
        )

    @classmethod
    def get_employees_map(cls, employee_ids: List[int]) -> Dict[int, EmployeeProfileDTO]:
        clean_ids = list({int(eid) for eid in employee_ids if eid})
        if not clean_ids:
            return {}
        if cls._has_table('employee_affairs_employee') or cls._has_table('courses_instructor'):
            out: Dict[int, EmployeeProfileDTO] = {}
            for eid in clean_ids:
                dto = cls.get_employee_by_id(eid)
                if dto:
                    out[eid] = dto
            return out
        reg = cls._get_custom_registry()
        sections_map = cls.get_sections_map()
        users = (
            User.objects.select_related('fk_organization', 'fk_user_type')
            .prefetch_related('groups')
            .filter(id__in=clean_ids)
        )
        out: Dict[int, EmployeeProfileDTO] = {}
        for u in users:
            dto = cls._build_employee_dto(u, registry=reg, sections_map=sections_map)
            if dto:
                out[u.id] = dto
        return out

    @classmethod
    def get_supervisor_active_team_counts(cls, branch_id: Optional[int] = None) -> Dict[int, int]:
        """إرجاع عدد الفرق النشطة (APPROVED / IN_PROGRESS) المسندة لكل مشرف أكاديمي."""
        from django.db.models import Count
        from gpms.models import ProjectTeam
        from gpms.choices import TeamStatusChoices

        qs = ProjectTeam.objects.filter(
            is_deleted=False,
            fk_supervisor_employee_id__isnull=False,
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
            # السماح إن كانت الكلية تابعة لنفس الجامعة الأم
            org = Organization.objects.filter(id=branch_id).first()
            if org and org.fk_parent_organization_id != emp.branch_id and emp.branch_id != org.id:
                return False
        return True

