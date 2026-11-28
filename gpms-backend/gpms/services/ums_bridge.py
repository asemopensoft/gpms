"""
gpms/services/ums_bridge.py
جسر التكامل الموحد مع نظام الجامعات (UMSIntegrationBridge) — قراءة فقط (Read-Only)
يفصل تماماً بين هوية المستخدم (Core User) وكيانات الطالب (UMS Student) والموظف/المشرف (UMS Employee)
والقسم العلمي (Section) والتخصص (Specialization) والمستوى الدراسي (Level) والسنة الأكاديمية (AcademicYear).

مبدأ التشغيل الصارم:
- عند وجود جداول نظام الجامعات (UMS) أو البوابة في قاعدة البيانات: يقرأ منها مباشرةً باستعلامات
  مُجمّعة (Bulk SQL متوافق مع PostgreSQL وSQLite) دون حقن بيانات افتراضية ثابتة تخفي غياب البيانات.
- في وضع التطوير/الاختبار المستقل فقط (عند عدم وجود جداول UMS إطلاقاً): يستخدم السجل الافتراضي المحلي.
"""
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Set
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

    # BR10: منتظم ومؤجل/تحت التسجيل مسموحان؛ موقوف ومنسحب ومفصول ومنقطع وخريج ممنوعون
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


# تسميات المستويات الدراسية الرسمية المطابقة لـ LevelChoice في UMS
UMS_LEVEL_LABELS_AR = {
    1: "المستوى الأول",
    2: "المستوى الثاني",
    3: "المستوى الثالث",
    4: "المستوى الرابع",
    5: "المستوى الخامس",
    6: "المستوى السادس",
    7: "المستوى السابع",
    8: "المستوى الثامن",
}

UMS_LEVEL_LABELS_EN = {
    1: "Level 1",
    2: "Level 2",
    3: "Level 3",
    4: "Level 4",
    5: "Level 5",
    6: "Level 6",
    7: "Level 7",
    8: "Level 8",
}

_ACADEMIC_JOB_KEYWORDS = (
    'أستاذ', 'استاذ', 'دكتور', 'محاضر', 'معيد', 'عضو هيئة تدريس', 'هيئة تدريس',
    'مشرف أكاديمي', 'مشرف اكاديمي', 'مدرس', 'رئيس قسم', 'عميد',
    'professor', 'lecturer', 'faculty', 'instructor', 'supervisor', 'teacher', 'dean', 'chair',
)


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
    تقرأ مباشرة من جداول UMS الفعلية (أو البوابة) عند وجودها، دون حقن بيانات ثابتة.
    """

    SETTING_REGISTRY_KEY = 'UMS_INTEGRATION_REGISTRY'
    LEVEL_LABELS_AR = UMS_LEVEL_LABELS_AR
    LEVEL_LABELS_EN = UMS_LEVEL_LABELS_EN

    @staticmethod
    def format_user_name(user) -> str:
        if not user:
            return ""
        fn = (getattr(user, 'first_name', '') or '').strip()
        ln = (getattr(user, 'last_name', '') or '').strip()
        full = f"{fn} {ln}".strip()
        return full or getattr(user, 'username', '') or ''

    # تُستخدم حصراً في وضع التطوير/الاختبار المستقل عندما لا توجد جداول UMS في قاعدة البيانات إطلاقاً
    DEFAULT_SECTIONS = {
        101: {"id": 101, "name_ar": "قسم علوم الحاسوب والذكاء الاصطناعي", "name_en": "Computer Science & AI", "code": "CS-AI", "college_id": 1, "branch_id": None},
        102: {"id": 102, "name_ar": "قسم هندسة البرمجيات ونظم المعلومات", "name_en": "Software Engineering & IS", "code": "SE-IS", "college_id": 1, "branch_id": None},
        103: {"id": 103, "name_ar": "قسم الأمن السيبراني والشبكات", "name_en": "Cybersecurity & Networks", "code": "CYB-NET", "college_id": 1, "branch_id": None},
    }

    DEFAULT_SPECIALIZATIONS = {
        101: {"id": 101, "name_ar": "علوم الحاسوب", "name_en": "Computer Science", "code": "CS", "section_id": 101, "college_id": 1, "branch_id": None, "number_of_levels": 4, "start_from_level": 1},
        102: {"id": 102, "name_ar": "الذكاء الاصطناعي وعلم البيانات", "name_en": "AI & Data Science", "code": "AI", "section_id": 101, "college_id": 1, "branch_id": None, "number_of_levels": 4, "start_from_level": 1},
        103: {"id": 103, "name_ar": "نظم المعلومات وهندسة البرمجيات", "name_en": "Software Engineering & IS", "code": "SE", "section_id": 102, "college_id": 1, "branch_id": None, "number_of_levels": 4, "start_from_level": 1},
        104: {"id": 104, "name_ar": "الأمن السيبراني والشبكات", "name_en": "Cybersecurity & Networks", "code": "CYB", "section_id": 103, "college_id": 1, "branch_id": None, "number_of_levels": 4, "start_from_level": 1},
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
    def _normalize_ar_text(text: Optional[str]) -> str:
        if not text:
            return ''
        s = str(text).strip().lower()
        for src, dst in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ة', 'ه'), ('ى', 'ي')):
            s = s.replace(src, dst)
        return ' '.join(s.split())

    @classmethod
    def _is_academic_role_label(cls, text: Optional[str]) -> bool:
        norm = cls._normalize_ar_text(text)
        if not norm:
            return False
        for kw in _ACADEMIC_JOB_KEYWORDS:
            if cls._normalize_ar_text(kw) in norm:
                return True
        return False

    # ─────────────────────────────────────────────────────────────────────────
    # 🏛️ الأقسام والتخصصات والمستويات والسنوات الأكاديمية
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    def get_sections_map(
        cls,
        section_ids: Optional[List[int]] = None,
        branch_ids: Optional[Iterable[int]] = None,
    ) -> Dict[int, dict]:
        reg = cls._get_custom_registry()
        real_rows: Dict[int, dict] = {}
        clean_branches = cls._clean_int_list(branch_ids)
        has_ums_tbl = cls._has_table('system_management_section')
        has_portal_tbl = cls._has_table('coordination_acceptance_section')

        if has_ums_tbl:
            try:
                cols = cls._table_columns('system_management_section')
                code_col = 's.section_code' if 'section_code' in cols else ('s.code' if 'code' in cols else "''")
                name_en_col = 's.name_en' if 'name_en' in cols else "''"
                col_fk = 's.fk_college_id' if 'fk_college_id' in cols else 'NULL'
                has_college_tbl = cls._has_table('system_management_college') and 'fk_college_id' in cols
                join_sql = ''
                branch_sel = 'NULL'
                college_name_sel = "''"
                where_parts = ['s.is_deleted = FALSE']
                params: list = []

                if has_college_tbl:
                    c_cols = cls._table_columns('system_management_college')
                    join_sql = 'LEFT JOIN system_management_college c ON c.id = s.fk_college_id AND c.is_deleted = FALSE'
                    if 'fk_branch_id' in c_cols:
                        branch_sel = 'c.fk_branch_id'
                        if clean_branches:
                            placeholders = ', '.join(['%s'] * len(clean_branches))
                            where_parts.append(f'(c.fk_branch_id IN ({placeholders}) OR c.fk_branch_id IS NULL)')
                            params.extend(clean_branches)
                    if 'name_ar' in c_cols:
                        college_name_sel = 'c.name_ar'

                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT s.id, s.name_ar, {name_en_col}, {code_col}, {col_fk}, {branch_sel}, {college_name_sel} "
                        f"FROM system_management_section s {join_sql} "
                        f"WHERE {' AND '.join(where_parts)} ORDER BY s.id ASC",
                        params,
                    )
                    for row in cursor.fetchall():
                        real_rows[int(row[0])] = {
                            "id": int(row[0]),
                            "name_ar": row[1] or f"قسم #{row[0]}",
                            "name_en": row[2] or "",
                            "code": row[3] or f"SEC-{row[0]}",
                            "college_id": row[4],
                            "branch_id": row[5],
                            "college_name": row[6] or "",
                        }
            except Exception:
                pass
        elif has_portal_tbl:
            try:
                cols = cls._table_columns('coordination_acceptance_section')
                code_col = 'section_code' if 'section_code' in cols else ('code' if 'code' in cols else "''")
                name_en_col = 'name_en' if 'name_en' in cols else "''"
                col_fk = 'fk_college_id' if 'fk_college_id' in cols else 'NULL'
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT id, name_ar, {name_en_col}, {code_col}, {col_fk} "
                        f"FROM coordination_acceptance_section WHERE is_deleted = FALSE ORDER BY id ASC"
                    )
                    for row in cursor.fetchall():
                        real_rows[int(row[0])] = {
                            "id": int(row[0]),
                            "name_ar": row[1] or f"قسم #{row[0]}",
                            "name_en": row[2] or "",
                            "code": row[3] or f"SEC-{row[0]}",
                            "college_id": row[4],
                            "branch_id": None,
                        }
            except Exception:
                pass

        # في بيئة UMS أو البوابة الحقيقية: لا نحقن أقساماً افتراضية ثابتة أبداً
        if has_ums_tbl or has_portal_tbl:
            result = dict(real_rows)
        else:
            result = dict(cls.DEFAULT_SECTIONS)

        for k, v in (reg.get('sections') or {}).items():
            try:
                result[int(k)] = v
            except (TypeError, ValueError):
                pass

        if section_ids is not None:
            return {
                int(sid): result.get(int(sid), {"id": int(sid), "name_ar": f"القسم الأكاديمي #{sid}", "code": f"SEC-{sid}"})
                for sid in section_ids if sid
            }
        return result

    @classmethod
    def get_specializations_map(
        cls,
        spec_ids: Optional[List[int]] = None,
        branch_ids: Optional[Iterable[int]] = None,
    ) -> Dict[int, dict]:
        reg = cls._get_custom_registry()
        real_rows: Dict[int, dict] = {}
        clean_branches = cls._clean_int_list(branch_ids)
        has_ums_tbl = cls._has_table('system_management_specialization')
        has_portal_tbl = cls._has_table('coordination_acceptance_major')

        if has_ums_tbl:
            try:
                cols = cls._table_columns('system_management_specialization')
                code_col = 'sp.specialization_code' if 'specialization_code' in cols else ('sp.code' if 'code' in cols else "''")
                name_en_col = 'sp.name_en' if 'name_en' in cols else "''"
                sec_col = 'sp.fk_section_id' if 'fk_section_id' in cols else 'NULL'
                college_sel = 'sp.fk_college_id' if 'fk_college_id' in cols else 'NULL'
                num_levels_sel = 'sp.number_of_levels' if 'number_of_levels' in cols else '4'
                start_level_sel = 'sp.start_from_level' if 'start_from_level' in cols else '1'

                has_college_tbl = cls._has_table('system_management_college') and 'fk_college_id' in cols
                join_sql = ''
                branch_sel = 'NULL'
                college_name_sel = "''"
                where_parts = ['sp.is_deleted = FALSE']
                params: list = []

                if has_college_tbl:
                    c_cols = cls._table_columns('system_management_college')
                    join_sql = 'LEFT JOIN system_management_college c ON c.id = sp.fk_college_id AND c.is_deleted = FALSE'
                    if 'fk_branch_id' in c_cols:
                        branch_sel = 'c.fk_branch_id'
                        if clean_branches:
                            placeholders = ', '.join(['%s'] * len(clean_branches))
                            where_parts.append(f'(c.fk_branch_id IN ({placeholders}) OR c.fk_branch_id IS NULL)')
                            params.extend(clean_branches)
                    if 'name_ar' in c_cols:
                        college_name_sel = 'c.name_ar'

                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT sp.id, sp.name_ar, {name_en_col}, {code_col}, {sec_col}, {college_sel}, "
                        f"{branch_sel}, {college_name_sel}, {num_levels_sel}, {start_level_sel} "
                        f"FROM system_management_specialization sp {join_sql} "
                        f"WHERE {' AND '.join(where_parts)} ORDER BY sp.id ASC",
                        params,
                    )
                    for row in cursor.fetchall():
                        real_rows[int(row[0])] = {
                            "id": int(row[0]),
                            "name_ar": row[1] or f"تخصص #{row[0]}",
                            "name_en": row[2] or "",
                            "code": row[3] or f"SPEC-{row[0]}",
                            "section_id": row[4],
                            "college_id": row[5],
                            "branch_id": row[6],
                            "college_name": row[7] or "",
                            "number_of_levels": int(row[8]) if row[8] else 4,
                            "start_from_level": int(row[9]) if row[9] else 1,
                        }
            except Exception:
                pass
        elif has_portal_tbl:
            try:
                cols = cls._table_columns('coordination_acceptance_major')
                name_en_col = 'name_en' if 'name_en' in cols else "''"
                sec_col = 'fk_section_id' if 'fk_section_id' in cols else 'NULL'
                col_fk = 'fk_college_id' if 'fk_college_id' in cols else 'NULL'
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT id, name_ar, {name_en_col}, {sec_col}, {col_fk} "
                        f"FROM coordination_acceptance_major WHERE is_deleted = FALSE ORDER BY id ASC"
                    )
                    for row in cursor.fetchall():
                        real_rows[int(row[0])] = {
                            "id": int(row[0]),
                            "name_ar": row[1] or f"تخصص #{row[0]}",
                            "name_en": row[2] or "",
                            "code": f"SP-{row[0]}",
                            "section_id": row[3],
                            "college_id": row[4],
                            "branch_id": None,
                            "number_of_levels": 4,
                            "start_from_level": 1,
                        }
            except Exception:
                pass

        if has_ums_tbl or has_portal_tbl:
            result = dict(real_rows)
        else:
            result = dict(cls.DEFAULT_SPECIALIZATIONS)

        for k, v in (reg.get('specializations') or {}).items():
            try:
                result[int(k)] = v
            except (TypeError, ValueError):
                pass

        if spec_ids is not None:
            return {
                int(sid): result.get(
                    int(sid),
                    {"id": int(sid), "name_ar": f"تخصص #{sid}", "code": f"SP-{sid}", "section_id": None, "number_of_levels": 4, "start_from_level": 1},
                )
                for sid in spec_ids if sid
            }
        return result

    @classmethod
    def get_levels_list(
        cls,
        branch_ids: Optional[Iterable[int]] = None,
        specialization_ids: Optional[Iterable[int]] = None,
    ) -> List[dict]:
        """
        استرجاع المستويات الدراسية الفعلية من جداول UMS:
        - يجمع بين المستويات النشطة في `academic_affairs_level` ونطاق مستويات التخصصات في
          `system_management_specialization` (`start_from_level..number_of_levels`).
        - يطابق `LevelChoice` في UMS (1..7) دون أي مصفوفات ثابتة من الواجهة.
        """
        level_numbers: Set[int] = set()
        clean_specs = cls._clean_int_list(specialization_ids)
        clean_branches = cls._clean_int_list(branch_ids)

        specs_map = cls.get_specializations_map(
            spec_ids=clean_specs if clean_specs else None,
            branch_ids=clean_branches if clean_branches else None,
        )
        for sp in specs_map.values():
            start_l = max(1, int(sp.get('start_from_level') or 1))
            max_l = min(8, int(sp.get('number_of_levels') or 4))
            for n in range(start_l, max_l + 1):
                level_numbers.add(n)

        if cls._has_table('academic_affairs_level'):
            try:
                l_cols = cls._table_columns('academic_affairs_level')
                if 'level' in l_cols:
                    joins: List[str] = []
                    where_parts = ['l.is_deleted = FALSE', 'l.level IS NOT NULL']
                    params: list = []
                    if cls._has_table('academic_affairs_batch') and 'fk_batch_id' in l_cols:
                        joins.append('LEFT JOIN academic_affairs_batch b ON b.id = l.fk_batch_id AND b.is_deleted = FALSE')
                        if clean_specs:
                            ph = ', '.join(['%s'] * len(clean_specs))
                            where_parts.append(f'b.fk_specialization_id IN ({ph})')
                            params.extend(clean_specs)
                        if clean_branches and cls._has_table('system_management_specialization') and cls._has_table('system_management_college'):
                            joins.append('LEFT JOIN system_management_specialization sp ON sp.id = b.fk_specialization_id AND sp.is_deleted = FALSE')
                            joins.append('LEFT JOIN system_management_college c ON c.id = sp.fk_college_id AND c.is_deleted = FALSE')
                            ph = ', '.join(['%s'] * len(clean_branches))
                            where_parts.append(f'(c.fk_branch_id IN ({ph}) OR c.fk_branch_id IS NULL)')
                            params.extend(clean_branches)
                    with connection.cursor() as cursor:
                        cursor.execute(
                            f"SELECT DISTINCT l.level FROM academic_affairs_level l "
                            f"{' '.join(joins)} WHERE {' AND '.join(where_parts)} ORDER BY l.level ASC",
                            params,
                        )
                        for (lvl,) in cursor.fetchall():
                            if lvl and 1 <= int(lvl) <= 8:
                                level_numbers.add(int(lvl))
            except Exception:
                pass

        if not level_numbers:
            # نطاق LevelChoice القياسي في UMS (1..7) فقط إذا لم تُعرّف تخصصات أو مستويات بعد
            level_numbers = {1, 2, 3, 4, 5, 6, 7}

        return [
            {
                'level_number': n,
                'name_ar': cls.LEVEL_LABELS_AR.get(n, f"المستوى {n}"),
                'name_en': cls.LEVEL_LABELS_EN.get(n, f"Level {n}"),
            }
            for n in sorted(level_numbers)
        ]

    @classmethod
    def get_academic_years_map(cls, year_ids: Optional[List[int]] = None) -> Dict[int, str]:
        reg = cls._get_custom_registry()
        real_rows: Dict[int, str] = {}
        has_ums_tbl = cls._has_table('system_management_academicyear')
        has_portal_tbl = cls._has_table('students_academicyear')

        if has_ums_tbl:
            try:
                cols = cls._table_columns('system_management_academicyear')
                order_clause = "ORDER BY is_cournt DESC, id DESC" if 'is_cournt' in cols else "ORDER BY id DESC"
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT id, year_m FROM system_management_academicyear WHERE is_deleted = FALSE {order_clause}"
                    )
                    for row in cursor.fetchall():
                        real_rows[int(row[0])] = str(row[1])
            except Exception:
                pass
        elif has_portal_tbl:
            try:
                cols = cls._table_columns('students_academicyear')
                label_col = 'year_m' if 'year_m' in cols else ('name_ar' if 'name_ar' in cols else 'id')
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT id, {label_col} FROM students_academicyear WHERE is_deleted = FALSE ORDER BY id DESC"
                    )
                    for row in cursor.fetchall():
                        real_rows[int(row[0])] = str(row[1])
            except Exception:
                pass

        if has_ums_tbl or has_portal_tbl:
            result = dict(real_rows)
        else:
            result = dict(cls.DEFAULT_ACADEMIC_YEARS)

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
                iyid = int(yid)
                if iyid in result:
                    out[iyid] = result[iyid]
                elif 2000 <= iyid <= 2100:
                    out[iyid] = f"{iyid}/{iyid + 1}"
                else:
                    out[iyid] = f"سنة أكاديمية #{iyid}"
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

        standalone_mode = not cls._has_table('student_affairs_student') and not cls._has_table('students_student')
        default_spec = 101 if standalone_mode else 0
        default_sec = 101 if standalone_mode else 0
        default_level = 4
        if standalone_mode:
            if 'hind' in user.username:
                default_spec = 102
                default_sec = 101
            elif 'sara' in user.username:
                default_spec = 103
                default_sec = 102

        spec_id = int(merged.get('specialization_id') or default_spec or 0)
        resolved_specs = specs_map if specs_map is not None else (cls.get_specializations_map([spec_id]) if spec_id else {})
        spec_info = resolved_specs.get(spec_id, {})

        sec_id = int(merged.get('section_id') or spec_info.get('section_id') or default_sec or 0)
        resolved_secs = sections_map if sections_map is not None else (cls.get_sections_map([sec_id]) if sec_id else {})
        sec_info = resolved_secs.get(sec_id, {})

        branch_id = int(merged.get('branch_id') or spec_info.get('branch_id') or getattr(user, 'fk_organization_id', None) or 1)
        branch_name = merged.get('branch_name') or getattr(getattr(user, 'fk_organization', None), 'name_ar', '') or ''

        if default_year is None:
            from .settings_service import SettingsService
            default_year = SettingsService.get_current_academic_year_id(branch_id=branch_id)
        student_id = int(merged.get('student_id', user.id))
        batch_id = int(merged.get('student_batch_id', (default_year * 100) + student_id))
        level_number = int(merged.get('level_number') or default_level)
        academic_year_id = int(merged.get('academic_year_id') or default_year)
        student_status = int(merged.get('student_status') or UMSStudentStatus.ACTIVE)
        study_type = int(merged.get('study_type') or 1)
        college_id = merged.get('college_id') or spec_info.get('college_id') or sec_info.get('college_id')
        college_id = int(college_id) if college_id else None

        full_name = merged.get('full_name_ar') or cls.format_user_name(user) or user.username

        return StudentProfileDTO(
            student_id=student_id,
            user_id=user.id,
            username=user.username,
            full_name_ar=full_name,
            academic_no=str(merged.get('academic_no') or f"{default_year}{student_id:04d}"),
            student_batch_id=batch_id,
            branch_id=branch_id,
            branch_name=branch_name,
            college_id=college_id,
            section_id=sec_id,
            section_name=merged.get('section_name') or sec_info.get('name_ar', ''),
            specialization_id=spec_id,
            specialization_name=merged.get('specialization_name') or spec_info.get('name_ar', ''),
            level_number=level_number,
            academic_year_id=academic_year_id,
            student_status=student_status,
            study_type=study_type,
        )

    @classmethod
    def _query_ums_students_bulk(
        cls,
        *,
        student_ids: Optional[List[int]] = None,
        user_ids: Optional[List[int]] = None,
        branch_ids: Optional[List[int]] = None,
        section_id: Optional[int] = None,
        specialization_id: Optional[int] = None,
        level_number: Optional[int] = None,
        eligible_only: bool = False,
        search: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> List[StudentProfileDTO]:
        """استعلام مُجمّع واحد (Zero N+1) يقرأ الطلاب مع الدفعة والمستوى والتخصص والقسم والكلية من UMS."""
        if not cls._has_table('student_affairs_student'):
            return []

        try:
            s_cols = cls._table_columns('student_affairs_student')
            has_sb = cls._has_table('student_affairs_studentbatch')
            sb_cols = cls._table_columns('student_affairs_studentbatch') if has_sb else set()
            has_batch = has_sb and cls._has_table('academic_affairs_batch') and 'fk_batch_id' in sb_cols
            has_level = has_sb and cls._has_table('academic_affairs_level') and 'fk_current_level_id' in sb_cols
            has_spec = cls._has_table('system_management_specialization')
            has_sec = cls._has_table('system_management_section')
            has_col = cls._has_table('system_management_college')
            has_org = cls._has_table('common_organization')
            has_usr = cls._has_table('usermanager_user')

            s_acad_col = 's.academice_no' if 'academice_no' in s_cols else ('s.academic_no' if 'academic_no' in s_cols else 'NULL')
            s_spec_col = 's.fk_coordinations_specialization_id' if 'fk_coordinations_specialization_id' in s_cols else 'NULL'
            s_study_col = 's.study_type' if 'study_type' in s_cols else '1'
            s_user_col = 's.fk_user_id' if 'fk_user_id' in s_cols else 'NULL'

            joins: List[str] = []
            if has_sb:
                # اختيار أحدث دفعة حالية (is_current=TRUE) لكل طالب لمنع تكرار الصفوف
                joins.append(
                    "LEFT JOIN student_affairs_studentbatch sb ON sb.id = ("
                    "  SELECT sb2.id FROM student_affairs_studentbatch sb2 "
                    "  WHERE sb2.fk_student_id = s.id AND sb2.is_current = TRUE AND sb2.is_deleted = FALSE "
                    "  ORDER BY sb2.id DESC LIMIT 1"
                    ")"
                )
            if has_batch:
                joins.append("LEFT JOIN academic_affairs_batch b ON b.id = sb.fk_batch_id AND b.is_deleted = FALSE")
            if has_level:
                joins.append("LEFT JOIN academic_affairs_level l ON l.id = sb.fk_current_level_id AND l.is_deleted = FALSE")

            if has_batch and s_spec_col != 'NULL':
                spec_id_expr = f"COALESCE(b.fk_specialization_id, {s_spec_col})"
            elif has_batch:
                spec_id_expr = "b.fk_specialization_id"
            else:
                spec_id_expr = s_spec_col

            if has_spec:
                joins.append(f"LEFT JOIN system_management_specialization sp ON sp.id = {spec_id_expr} AND sp.is_deleted = FALSE")
            if has_sec and has_spec:
                joins.append("LEFT JOIN system_management_section sec ON sec.id = sp.fk_section_id AND sec.is_deleted = FALSE")
            if has_col and has_spec:
                col_expr = "COALESCE(sp.fk_college_id, sec.fk_college_id)" if has_sec else "sp.fk_college_id"
                joins.append(f"LEFT JOIN system_management_college col ON col.id = {col_expr} AND col.is_deleted = FALSE")
            if has_usr and s_user_col != 'NULL':
                joins.append(f"LEFT JOIN usermanager_user u ON u.id = {s_user_col}")

            branch_parts: List[str] = []
            if has_sb and 'fk_branch_id' in sb_cols:
                branch_parts.append('sb.fk_branch_id')
            if has_col and has_spec:
                branch_parts.append('col.fk_branch_id')
            if has_usr and s_user_col != 'NULL':
                branch_parts.append('u.fk_organization_id')
            branch_expr = f"COALESCE({', '.join(branch_parts)})" if branch_parts else 'NULL'

            if has_org and branch_expr != 'NULL':
                joins.append(f"LEFT JOIN common_organization org ON org.id = {branch_expr}")

            sb_id_sel = 'sb.id' if has_sb else 'NULL'
            sb_year_sel = 'sb.fk_academic_year_id' if (has_sb and 'fk_academic_year_id' in sb_cols) else 'NULL'
            sb_status_sel = 'sb.student_status' if (has_sb and 'student_status' in sb_cols) else str(UMSStudentStatus.ACTIVE)
            sb_acad_sel = 'sb.academic_no' if (has_sb and 'academic_no' in sb_cols) else 'NULL'
            level_expr = (
                'COALESCE(l.level, sb.fk_current_level_id)'
                if has_level
                else ('sb.fk_current_level_id' if (has_sb and 'fk_current_level_id' in sb_cols) else 'NULL')
            )
            sec_id_sel = 'sp.fk_section_id' if has_spec else 'NULL'
            sec_name_sel = 'sec.name_ar' if (has_sec and has_spec) else "''"
            spec_name_sel = 'sp.name_ar' if has_spec else "''"
            col_id_sel = 'col.id' if (has_col and has_spec) else ('sp.fk_college_id' if has_spec else 'NULL')
            org_name_sel = 'org.name_ar' if (has_org and branch_expr != 'NULL') else "''"
            username_sel = 'u.username' if (has_usr and s_user_col != 'NULL') else "''"

            where_parts = ['s.is_deleted = FALSE']
            params: list = []

            if student_ids:
                ph = ', '.join(['%s'] * len(student_ids))
                where_parts.append(f's.id IN ({ph})')
                params.extend(student_ids)
            if user_ids and s_user_col != 'NULL':
                ph = ', '.join(['%s'] * len(user_ids))
                where_parts.append(f'{s_user_col} IN ({ph})')
                params.extend(user_ids)
            if branch_ids and branch_expr != 'NULL':
                ph = ', '.join(['%s'] * len(branch_ids))
                where_parts.append(f'{branch_expr} IN ({ph})')
                params.extend(branch_ids)
            if section_id and sec_id_sel != 'NULL':
                where_parts.append(f'{sec_id_sel} = %s')
                params.append(int(section_id))
            if specialization_id and spec_id_expr != 'NULL':
                where_parts.append(f'{spec_id_expr} = %s')
                params.append(int(specialization_id))
            if level_number and level_expr != 'NULL':
                where_parts.append(f'{level_expr} = %s')
                params.append(int(level_number))
            if eligible_only and has_sb and 'student_status' in sb_cols:
                allowed = sorted(UMSStudentStatus.ALLOWED_STATUSES)
                ph = ', '.join(['%s'] * len(allowed))
                where_parts.append(f'COALESCE(sb.student_status, {UMSStudentStatus.ACTIVE}) IN ({ph})')
                params.extend(allowed)
            if search and search.strip():
                like_val = f"%{search.strip()}%"
                search_cols = ['LOWER(COALESCE(s.full_name_ar, \'\')) LIKE LOWER(%s)']
                params.append(like_val)
                if s_acad_col != 'NULL':
                    search_cols.append(f"LOWER(COALESCE({s_acad_col}, '')) LIKE LOWER(%s)")
                    params.append(like_val)
                if sb_acad_sel != 'NULL':
                    search_cols.append(f"LOWER(COALESCE({sb_acad_sel}, '')) LIKE LOWER(%s)")
                    params.append(like_val)
                if username_sel != "''":
                    search_cols.append(f"LOWER(COALESCE({username_sel}, '')) LIKE LOWER(%s)")
                    params.append(like_val)
                where_parts.append(f"({' OR '.join(search_cols)})")

            limit_sql = f" LIMIT {int(limit)}" if limit else ""
            sql = f"""
                SELECT
                    s.id, {s_user_col}, {username_sel}, s.full_name_ar,
                    {sb_acad_sel}, {s_acad_col}, {sb_id_sel},
                    {branch_expr}, {org_name_sel}, {col_id_sel},
                    {sec_id_sel}, {sec_name_sel},
                    {spec_id_expr}, {spec_name_sel},
                    {level_expr}, {sb_year_sel}, {sb_status_sel}, {s_study_col}
                FROM student_affairs_student s
                {' '.join(joins)}
                WHERE {' AND '.join(where_parts)}
                ORDER BY s.id ASC{limit_sql}
            """

            from .settings_service import SettingsService
            default_year = SettingsService.get_current_academic_year_id()

            out: List[StudentProfileDTO] = []
            with connection.cursor() as cursor:
                cursor.execute(sql, params)
                for row in cursor.fetchall():
                    (
                        s_id, fk_uid, uname, full_name,
                        sb_acad, s_acad, sb_id,
                        br_id, org_name, col_id,
                        sec_id, sec_name,
                        spec_id, spec_name,
                        lvl_no, yr_id, st_status, st_type,
                    ) = row
                    acad_no = (sb_acad or '').strip() or (s_acad or '').strip() or f"{default_year}{int(s_id):04d}"
                    out.append(
                        StudentProfileDTO(
                            student_id=int(s_id),
                            user_id=int(fk_uid) if fk_uid else None,
                            username=str(uname or f"student_{s_id}"),
                            full_name_ar=str(full_name or uname or f"طالب #{s_id}"),
                            academic_no=str(acad_no),
                            student_batch_id=int(sb_id) if sb_id else int(default_year),
                            branch_id=int(br_id) if br_id else 0,
                            branch_name=str(org_name or ''),
                            college_id=int(col_id) if col_id else None,
                            section_id=int(sec_id) if sec_id else 0,
                            section_name=str(sec_name or ''),
                            specialization_id=int(spec_id) if spec_id else 0,
                            specialization_name=str(spec_name or ''),
                            level_number=int(lvl_no) if lvl_no else 0,
                            academic_year_id=int(yr_id) if yr_id else int(default_year),
                            student_status=int(st_status) if st_status is not None else UMSStudentStatus.ACTIVE,
                            study_type=int(st_type) if st_type else 1,
                        )
                    )
            return out
        except Exception:
            return []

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

        # 1. جداول UMS الفعلية
        if cls._has_table('student_affairs_student'):
            rows = cls._query_ums_students_bulk(user_ids=[int(user.id)], limit=1)
            if rows:
                return rows[0]
            # إذا كانت جداول UMS موجودة ولا يوجد سجل طالب لهذا المستخدم، لا نصنع طالباً وهمياً
            return None

        # 2. جداول البوابة (students_student)
        portal_row = cls._fetch_portal_student_row(user_id=user.id)
        if portal_row:
            return cls._build_student_dto_from_user(user, {k: v for k, v in portal_row.items() if v is not None})

        # 3. وضع التشغيل المستقل فقط
        return cls._build_student_dto_from_user(user)

    @classmethod
    def get_student_by_id(cls, student_id: int) -> Optional[StudentProfileDTO]:
        if not student_id:
            return None
        sid = int(student_id)

        # 1. أولوية مطلقة لجداول UMS الحقيقية (student.id != user.id)
        if cls._has_table('student_affairs_student'):
            rows = cls._query_ums_students_bulk(student_ids=[sid], limit=1)
            if rows:
                return rows[0]
            return None

        # 2. جداول البوابة
        if cls._has_table('students_student'):
            portal_row = cls._fetch_portal_student_row(student_id=sid)
            if portal_row and portal_row.get('user_id'):
                user = User.objects.select_related('fk_organization', 'fk_user_type').filter(id=portal_row['user_id']).first()
                if user:
                    return cls._build_student_dto_from_user(user, {k: v for k, v in portal_row.items() if v is not None})
            return None

        # 3. سجل التخصيص / وضع التشغيل المستقل
        reg = cls._get_custom_registry()
        by_id = (reg.get('students_by_id') or {}).get(str(sid))
        if by_id:
            user = User.objects.filter(id=by_id['user_id']).first() if by_id.get('user_id') else None
            if user:
                return cls._build_student_dto_from_user(user, by_id)
            from .settings_service import SettingsService
            default_year = SettingsService.get_current_academic_year_id(branch_id=int(by_id.get('branch_id', 1)))
            spec_id = int(by_id.get('specialization_id', 101))
            sec_id = int(by_id.get('section_id', 101))
            return StudentProfileDTO(
                student_id=sid,
                user_id=by_id.get('user_id'),
                username=by_id.get('username', f'student_{sid}'),
                full_name_ar=by_id.get('full_name_ar', f'طالب أكاديمي #{sid}'),
                academic_no=str(by_id.get('academic_no', f'{default_year}{sid:04d}')),
                student_batch_id=int(by_id.get('student_batch_id', (default_year * 100) + sid)),
                branch_id=int(by_id.get('branch_id', 1)),
                branch_name=by_id.get('branch_name', ''),
                college_id=1,
                section_id=sec_id,
                section_name=cls.get_sections_map([sec_id]).get(sec_id, {}).get('name_ar', ''),
                specialization_id=spec_id,
                specialization_name=cls.get_specializations_map([spec_id]).get(spec_id, {}).get('name_ar', ''),
                level_number=int(by_id.get('level_number', 4)),
                academic_year_id=int(by_id.get('academic_year_id', default_year)),
                student_status=int(by_id.get('student_status', UMSStudentStatus.ACTIVE)),
            )

        user = User.objects.select_related('fk_organization', 'fk_user_type').filter(id=sid).first()
        if user:
            return cls._build_student_dto_from_user(user)
        return None

    @classmethod
    def get_students_map(cls, student_ids: List[int]) -> Dict[int, StudentProfileDTO]:
        clean_ids = cls._clean_int_list(student_ids)
        if not clean_ids:
            return {}

        if cls._has_table('student_affairs_student'):
            rows = cls._query_ums_students_bulk(student_ids=clean_ids)
            return {dto.student_id: dto for dto in rows}

        if cls._has_table('students_student'):
            result: Dict[int, StudentProfileDTO] = {}
            for sid in clean_ids:
                dto = cls.get_student_by_id(sid)
                if dto:
                    result[sid] = dto
            return result

        users = User.objects.select_related('fk_organization', 'fk_user_type').prefetch_related('groups').filter(id__in=clean_ids)
        user_map = {u.id: u for u in users}
        reg = cls._get_custom_registry()
        sections_map = cls.get_sections_map()
        specs_map = cls.get_specializations_map()
        result: Dict[int, StudentProfileDTO] = {}
        for sid in clean_ids:
            if sid in user_map:
                dto = cls._build_student_dto_from_user(
                    user_map[sid], registry=reg, sections_map=sections_map, specs_map=specs_map
                )
                if dto:
                    result[sid] = dto
                    continue
            dto = cls.get_student_by_id(sid)
            if dto:
                result[sid] = dto
        return result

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
        """استرجاع قائمة الطلاب مباشرة من جداول UMS (دون سقف User[:500] ودون N+1)."""
        clean_branches = cls._clean_int_list(branch_ids)

        if cls._has_table('student_affairs_student'):
            return cls._query_ums_students_bulk(
                branch_ids=clean_branches if branch_ids is not None else None,
                section_id=section_id,
                specialization_id=specialization_id,
                level_number=level_number,
                eligible_only=eligible_only,
                search=search,
                limit=limit,
            )

        # Fallback لوضع البوابة أو التشغيل المستقل
        reg = cls._get_custom_registry()
        sections_map = cls.get_sections_map()
        specs_map = cls.get_specializations_map()
        from .settings_service import SettingsService
        default_year = SettingsService.get_current_academic_year_id()

        users_qs = (
            User.objects.filter(is_active=True)
            .select_related('fk_organization', 'fk_user_type')
            .prefetch_related('groups')
            .order_by('id')
        )
        if branch_ids is not None:
            users_qs = users_qs.filter(fk_organization_id__in=clean_branches) if clean_branches else users_qs.none()

        out: List[StudentProfileDTO] = []
        q_norm = (search or '').strip().lower()
        for u in users_qs:
            u_groups = cls._get_user_active_group_names(u)
            u_is_student = (
                getattr(u, 'fk_user_type_id', None) == 2
                or (getattr(getattr(u, 'fk_user_type', None), 'name_en', '') or '').lower() == 'student'
                or 'gpms students' in u_groups
                or 'مجموعة الطلاب' in u_groups
            )
            if not u_is_student:
                continue
            dto = (
                cls.get_student_by_user(u)
                if cls._has_table('students_student')
                else cls._build_student_dto_from_user(
                    u, registry=reg, sections_map=sections_map, specs_map=specs_map, default_year=default_year
                )
            )
            if not dto:
                continue
            if section_id and dto.section_id != int(section_id):
                continue
            if specialization_id and dto.specialization_id != int(specialization_id):
                continue
            if level_number and dto.level_number != int(level_number):
                continue
            if eligible_only and not dto.is_eligible_status:
                continue
            if q_norm and q_norm not in f"{dto.full_name_ar} {dto.academic_no} {dto.username}".lower():
                continue
            out.append(dto)
            if limit and len(out) >= limit:
                break
        return out

    # ─────────────────────────────────────────────────────────────────────────
    # 👨‍🏫 بيانات المشرفين ورؤساء الأقسام (Employees & Supervisors)
    # ─────────────────────────────────────────────────────────────────────────

    @classmethod
    def _match_section_for_department(
        cls,
        dept_name: Optional[str],
        branch_id: Optional[int],
        sections_map: Dict[int, dict],
    ) -> Optional[int]:
        """ربط قسم الموظف الإداري (employee_affairs_department) بالقسم الأكاديمي المطابق (system_management_section)."""
        if not sections_map:
            return None
        norm_dept = cls._normalize_ar_text(dept_name)
        branch_sections = [
            s for s in sections_map.values()
            if not branch_id or not s.get('branch_id') or int(s['branch_id']) == int(branch_id)
        ] or list(sections_map.values())

        if norm_dept:
            for s in branch_sections:
                norm_sec = cls._normalize_ar_text(s.get('name_ar'))
                if norm_sec and (norm_sec == norm_dept or norm_sec in norm_dept or norm_dept in norm_sec):
                    return int(s['id'])
        return int(branch_sections[0]['id']) if branch_sections else None

    @classmethod
    def _query_ums_employees_bulk(
        cls,
        *,
        employee_ids: Optional[List[int]] = None,
        user_ids: Optional[List[int]] = None,
        branch_ids: Optional[List[int]] = None,
        search: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> List[EmployeeProfileDTO]:
        """استعلام مُجمّع واحد (Zero N+1) يقرأ الموظفين/المشرفين ورؤساء الأقسام من UMS."""
        if not cls._has_table('employee_affairs_employee'):
            return []
        try:
            emp_cols = cls._table_columns('employee_affairs_employee')
            name_sel = 'e.name_ar' if 'name_ar' in emp_cols else ('e.full_name_ar' if 'full_name_ar' in emp_cols else "''")
            has_dept = cls._has_table('employee_affairs_department') and 'fk_department_id' in emp_cols
            dept_cols = cls._table_columns('employee_affairs_department') if has_dept else set()
            has_systype = cls._has_table('employee_affairs_systype')
            systype_cols = cls._table_columns('employee_affairs_systype') if has_systype else set()
            has_job = has_systype and 'fk_job_type_id' in emp_cols and 'name_ar' in systype_cols
            has_rank = has_systype and 'fk_rank_type_id' in emp_cols and 'name_ar' in systype_cols
            has_usr = cls._has_table('usermanager_user') and 'fk_user_id' in emp_cols

            joins: List[str] = []
            if has_dept:
                joins.append("LEFT JOIN employee_affairs_department d ON d.id = e.fk_department_id AND d.is_deleted = FALSE")
            if has_job:
                joins.append("LEFT JOIN employee_affairs_systype jt ON jt.id = e.fk_job_type_id AND jt.is_deleted = FALSE")
            if has_rank:
                joins.append("LEFT JOIN employee_affairs_systype rt ON rt.id = e.fk_rank_type_id AND rt.is_deleted = FALSE")
            if has_usr:
                joins.append("LEFT JOIN usermanager_user u ON u.id = e.fk_user_id")

            if 'fk_organization_id' in emp_cols:
                org_expr = 'e.fk_organization_id'
            elif has_dept and 'fk_organization_id' in dept_cols and has_usr:
                org_expr = 'COALESCE(d.fk_organization_id, u.fk_organization_id)'
            elif has_dept and 'fk_organization_id' in dept_cols:
                org_expr = 'd.fk_organization_id'
            elif has_usr:
                org_expr = 'u.fk_organization_id'
            else:
                org_expr = 'NULL'

            dept_name_sel = 'd.name_ar' if (has_dept and 'name_ar' in dept_cols) else "''"
            job_name_sel = 'jt.name_ar' if has_job else "''"
            rank_name_sel = 'rt.name_ar' if has_rank else "''"
            username_sel = 'u.username' if has_usr else "''"
            fk_user_sel = 'e.fk_user_id' if 'fk_user_id' in emp_cols else 'NULL'

            where_parts = ['e.is_deleted = FALSE']
            params: list = []

            if employee_ids:
                ph = ', '.join(['%s'] * len(employee_ids))
                where_parts.append(f'e.id IN ({ph})')
                params.extend(employee_ids)
            if user_ids and fk_user_sel != 'NULL':
                ph = ', '.join(['%s'] * len(user_ids))
                where_parts.append(f'e.fk_user_id IN ({ph})')
                params.extend(user_ids)
            if branch_ids and org_expr != 'NULL':
                ph = ', '.join(['%s'] * len(branch_ids))
                where_parts.append(f'({org_expr} IN ({ph}) OR {org_expr} IS NULL)')
                params.extend(branch_ids)
            if search and search.strip():
                like_val = f"%{search.strip()}%"
                search_cols = [f"LOWER(COALESCE({name_sel}, '')) LIKE LOWER(%s)"]
                params.append(like_val)
                if username_sel != "''":
                    search_cols.append(f"LOWER(COALESCE({username_sel}, '')) LIKE LOWER(%s)")
                    params.append(like_val)
                where_parts.append(f"({' OR '.join(search_cols)})")

            limit_sql = f" LIMIT {int(limit)}" if limit else ""
            sql = f"""
                SELECT e.id, {fk_user_sel}, {username_sel}, {name_sel}, {org_expr},
                       {dept_name_sel}, {job_name_sel}, {rank_name_sel}
                FROM employee_affairs_employee e
                {' '.join(joins)}
                WHERE {' AND '.join(where_parts)}
                ORDER BY e.id ASC{limit_sql}
            """

            with connection.cursor() as cursor:
                cursor.execute(sql, params)
                raw_rows = cursor.fetchall()

            if not raw_rows:
                return []

            emp_ids_found = [int(r[0]) for r in raw_rows]
            user_ids_found = [int(r[1]) for r in raw_rows if r[1]]

            # خريطة الأقسام التي يديرها كل موظف (employee_affairs_department.fk_employee_manager_id)
            managed_depts_by_emp: Dict[int, List[tuple]] = {}
            if has_dept and 'fk_employee_manager_id' in dept_cols:
                try:
                    m_name_sel = 'name_ar' if 'name_ar' in dept_cols else "''"
                    m_org_sel = 'fk_organization_id' if 'fk_organization_id' in dept_cols else 'NULL'
                    ph = ', '.join(['%s'] * len(emp_ids_found))
                    with connection.cursor() as cursor:
                        cursor.execute(
                            f"SELECT fk_employee_manager_id, {m_name_sel}, {m_org_sel} "
                            f"FROM employee_affairs_department "
                            f"WHERE fk_employee_manager_id IN ({ph}) AND is_deleted = FALSE",
                            emp_ids_found,
                        )
                        for mgr_id, d_name, d_org in cursor.fetchall():
                            managed_depts_by_emp.setdefault(int(mgr_id), []).append((d_name, d_org))
                except Exception:
                    pass

            # أعضاء هيئة التدريس من الدراسات العليا إن وُجد الجدول
            faculty_emp_ids: Set[int] = set()
            if cls._has_table('postgraduate_studies_facultymember'):
                try:
                    ph = ', '.join(['%s'] * len(emp_ids_found))
                    with connection.cursor() as cursor:
                        cursor.execute(
                            f"SELECT fk_employee_id FROM postgraduate_studies_facultymember "
                            f"WHERE fk_employee_id IN ({ph}) AND is_deleted = FALSE",
                            emp_ids_found,
                        )
                        faculty_emp_ids = {int(r[0]) for r in cursor.fetchall() if r[0]}
                except Exception:
                    pass

            users_map: Dict[int, User] = {}
            if user_ids_found:
                users_qs = (
                    User.objects.filter(id__in=user_ids_found)
                    .select_related('fk_organization', 'fk_user_type')
                    .prefetch_related('groups')
                )
                users_map = {u.id: u for u in users_qs}

            reg = cls._get_custom_registry()
            sections_map = cls.get_sections_map()

            out: List[EmployeeProfileDTO] = []
            for row in raw_rows:
                emp_id, fk_u_id, uname, full_name, org_id, dept_name, job_name, rank_name = row
                emp_id = int(emp_id)
                br_id = int(org_id) if org_id else None
                u = users_map.get(int(fk_u_id)) if fk_u_id else None
                managed = managed_depts_by_emp.get(emp_id, [])
                is_dept_mgr = len(managed) > 0
                is_academic_job = (
                    emp_id in faculty_emp_ids
                    or cls._is_academic_role_label(job_name)
                    or cls._is_academic_role_label(rank_name)
                )

                sec_id = cls._match_section_for_department(dept_name, br_id, sections_map)
                headed_sec_ids: List[int] = []
                for m_name, m_org in managed:
                    ms = cls._match_section_for_department(m_name, m_org or br_id, sections_map)
                    if ms and ms not in headed_sec_ids:
                        headed_sec_ids.append(ms)

                ums_emp = {
                    'employee_id': emp_id,
                    'user_id': int(fk_u_id) if fk_u_id else None,
                    'full_name_ar': full_name,
                    'branch_id': br_id,
                    'section_id': sec_id,
                    'is_department_head': is_dept_mgr,
                }
                if headed_sec_ids:
                    ums_emp['headed_section_ids'] = headed_sec_ids
                if is_academic_job:
                    ums_emp['is_supervisor_eligible'] = True

                if u:
                    dto = cls._build_employee_dto(u, registry=reg, sections_map=sections_map, ums_emp=ums_emp)
                    if dto:
                        out.append(dto)
                else:
                    sec_name = sections_map.get(sec_id, {}).get('name_ar', '') if sec_id else (dept_name or '')
                    out.append(
                        EmployeeProfileDTO(
                            employee_id=emp_id,
                            user_id=None,
                            username=str(uname or f'emp_{emp_id}'),
                            full_name_ar=str(full_name or f'موظف #{emp_id}'),
                            branch_id=br_id,
                            section_id=sec_id,
                            section_name=sec_name,
                            is_supervisor_eligible=is_academic_job,
                            is_department_head=is_dept_mgr,
                            headed_section_ids=headed_sec_ids,
                        )
                    )
            return out
        except Exception:
            return []

    @classmethod
    def _fetch_ums_employee_row(cls, *, user_id: Optional[int] = None, employee_id: Optional[int] = None) -> Optional[dict]:
        """قراءة صف موظف واحد من جداول UMS أو البوابة (courses_instructor) للتوافق الخلفي."""
        if cls._has_table('employee_affairs_employee'):
            rows = cls._query_ums_employees_bulk(
                employee_ids=[int(employee_id)] if employee_id is not None else None,
                user_ids=[int(user_id)] if user_id is not None else None,
                limit=1,
            )
            if not rows:
                return None
            dto = rows[0]
            return {
                'employee_id': dto.employee_id,
                'user_id': dto.user_id,
                'full_name_ar': dto.full_name_ar,
                'branch_id': dto.branch_id,
                'section_id': dto.section_id,
                'is_department_head': dto.is_department_head,
                'is_supervisor_eligible': dto.is_supervisor_eligible,
                'headed_section_ids': dto.headed_section_ids,
            }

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
        if cls._has_table('employee_affairs_employee'):
            rows = cls._query_ums_employees_bulk(user_ids=[int(user.id)], limit=1)
            if rows:
                return rows[0]
            # السماح للـ superuser / الحسابات الإدارية بدون سجل موظف في UMS بالعمل مع الصلاحيات المركزية فقط
            if getattr(user, 'is_superuser', False):
                return cls._build_employee_dto(user)
            return None
        ums_emp = cls._fetch_ums_employee_row(user_id=user.id)
        return cls._build_employee_dto(user, ums_emp=ums_emp)

    @classmethod
    def get_employee_by_id(cls, employee_id: int) -> Optional[EmployeeProfileDTO]:
        if not employee_id:
            return None
        eid = int(employee_id)
        if cls._has_table('employee_affairs_employee'):
            rows = cls._query_ums_employees_bulk(employee_ids=[eid], limit=1)
            return rows[0] if rows else None

        ums_emp = cls._fetch_ums_employee_row(employee_id=eid)
        if ums_emp and ums_emp.get('user_id'):
            user = User.objects.select_related('fk_organization', 'fk_user_type').filter(id=ums_emp['user_id']).first()
            if user:
                return cls._build_employee_dto(user, ums_emp=ums_emp)
        if not cls._has_table('courses_instructor'):
            user = User.objects.select_related('fk_organization', 'fk_user_type').filter(id=eid).first()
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

        is_chair_group = (
            'r05' in group_names
            or 'gpms department heads' in group_names
            or 'مجموعة رؤساء الأقسام' in group_names
        )
        is_chair = is_chair_group or bool(emp_meta.get('is_department_head', False))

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

        branch_id = emp_meta.get('branch_id') or getattr(user, 'fk_organization_id', None)
        resolved_secs = sections_map if sections_map is not None else cls.get_sections_map()
        has_ums_sec_tbl = cls._has_table('system_management_section')

        raw_sec_id = emp_meta.get('section_id')
        if raw_sec_id:
            sec_id: Optional[int] = int(raw_sec_id)
        elif has_ums_sec_tbl:
            branch_secs = [
                int(s['id']) for s in resolved_secs.values()
                if not branch_id or not s.get('branch_id') or int(s['branch_id']) == int(branch_id)
            ]
            sec_id = branch_secs[0] if branch_secs else (next(iter(resolved_secs.keys()), None))
        else:
            sec_id = 101

        headed_sections = emp_meta.get('headed_section_ids')
        if headed_sections is None:
            if is_chair:
                if has_ums_sec_tbl:
                    headed_sections = [
                        int(s['id']) for s in resolved_secs.values()
                        if not branch_id or not s.get('branch_id') or int(s['branch_id']) == int(branch_id)
                    ] or ([sec_id] if sec_id else [])
                else:
                    headed_sections = [101, 102, 103]
            else:
                headed_sections = []

        sec_name = resolved_secs.get(sec_id, {}).get('name_ar', '') if sec_id else ''

        return EmployeeProfileDTO(
            employee_id=int(emp_meta.get('employee_id', user.id)),
            user_id=user.id,
            username=user.username,
            full_name_ar=emp_meta.get('full_name_ar') or cls.format_user_name(user) or user.username,
            branch_id=branch_id,
            section_id=sec_id,
            section_name=sec_name,
            is_supervisor_eligible=is_supervisor,
            is_department_head=is_chair,
            headed_section_ids=[int(x) for x in headed_sections if x],
        )

    @classmethod
    def get_employees_map(cls, employee_ids: List[int]) -> Dict[int, EmployeeProfileDTO]:
        clean_ids = cls._clean_int_list(employee_ids)
        if not clean_ids:
            return {}
        if cls._has_table('employee_affairs_employee'):
            rows = cls._query_ums_employees_bulk(employee_ids=clean_ids)
            return {dto.employee_id: dto for dto in rows}
        if cls._has_table('courses_instructor'):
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
    def list_supervisors(
        cls,
        *,
        branch_ids: Optional[Iterable[int]] = None,
        section_id: Optional[int] = None,
        search: Optional[str] = None,
        limit: Optional[int] = 500,
    ) -> List[EmployeeProfileDTO]:
        """استرجاع قائمة المشرفين الأكاديميين مباشرة من جداول UMS دون N+1 أو سقف 500 مستخدم."""
        clean_branches = cls._clean_int_list(branch_ids)

        if cls._has_table('employee_affairs_employee'):
            rows = cls._query_ums_employees_bulk(
                branch_ids=clean_branches if branch_ids is not None else None,
                search=search,
                limit=None,
            )
            out: List[EmployeeProfileDTO] = []
            for emp in rows:
                if not emp.is_supervisor_eligible:
                    continue
                if section_id and emp.section_id != int(section_id):
                    continue
                out.append(emp)
                if limit and len(out) >= limit:
                    break
            return out

        reg = cls._get_custom_registry()
        sections_map = cls.get_sections_map()
        users_qs = (
            User.objects.filter(is_active=True)
            .select_related('fk_organization', 'fk_user_type')
            .prefetch_related('groups')
            .order_by('id')
        )
        if branch_ids is not None:
            users_qs = users_qs.filter(fk_organization_id__in=clean_branches) if clean_branches else users_qs.none()

        out: List[EmployeeProfileDTO] = []
        q_norm = (search or '').strip().lower()
        for u in users_qs:
            if getattr(u, 'fk_user_type_id', None) == 2:
                continue
            emp = (
                cls.get_employee_by_user(u)
                if cls._has_table('courses_instructor')
                else cls._build_employee_dto(u, registry=reg, sections_map=sections_map)
            )
            if not emp or not emp.is_supervisor_eligible:
                continue
            if section_id and emp.section_id != int(section_id):
                continue
            if q_norm and q_norm not in f"{emp.full_name_ar} {emp.username}".lower():
                continue
            out.append(emp)
            if limit and len(out) >= limit:
                break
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
            org = Organization.objects.filter(id=branch_id).first()
            if org and org.fk_parent_organization_id != emp.branch_id and emp.branch_id != org.id:
                return False
        return True
