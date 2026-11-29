"""
gpms/services/settings_service.py
الخدمة المركزية لإدارة وقراءة إعدادات النظام (SystemSetting)

P2 — منطق الأولوية (Branch-first with Global fallback):
  1. إعداد خاص بالكلية (fk_branch=branch_id)   ← أعلى أولوية
  2. إعداد عام (fk_branch=None)                   ← Fallback
  3. القيمة الافتراضية في DEFAULTS               ← آخر ملجأ
"""
from decimal import Decimal, InvalidOperation
from typing import Any, Dict, Optional
from django.utils import timezone
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException
from gpms.models import SystemSetting
from .audit_service import AuditService


class SettingsService:
    """إدارة السياسات القابلة للتهيئة في GPMS"""

    KEY_MAX_PDF_MB                  = 'PROPOSAL_MAX_FILE_SIZE_MB'
    KEY_WITHDRAWAL_DAYS             = 'WITHDRAWAL_WINDOW_DAYS'
    KEY_WITHDRAWAL_LOCK_PHASE       = 'WITHDRAWAL_LOCK_PHASE_ORDER'
    KEY_CURRENT_ACADEMIC_YEAR       = 'CURRENT_ACADEMIC_YEAR_ID'
    KEY_CURRENT_ACADEMIC_YEAR_OBJ   = 'CURRENT_ACADEMIC_YEAR'
    KEY_ALLOW_CHAIR_REOPEN_REJECTED = 'ALLOW_CHAIR_REOPEN_REJECTED_PROPOSAL'
    KEY_PROPOSAL_SUBMISSION_OPEN    = 'PROPOSAL_SUBMISSION_OPEN'
    KEY_ALLOW_CROSS_SPECIALIZATION  = 'ALLOW_CROSS_SPECIALIZATION'
    KEY_REQUIRE_SUPERVISOR_APPROVAL = 'REQUIRE_SUPERVISOR_APPROVAL'
    KEY_EVALUATION_PASSING_SCORE    = 'EVALUATION_PASSING_SCORE'
    KEY_MIN_TEAM_MEMBERS_LIMIT      = 'MIN_TEAM_MEMBERS_LIMIT'
    KEY_MAX_TEAM_MEMBERS_LIMIT      = 'MAX_TEAM_MEMBERS_LIMIT'
    KEY_MAX_TEAM_CAPACITY_DEFAULT   = 'MAX_TEAM_CAPACITY_DEFAULT'
    KEY_MAX_TEAMS_PER_SUPERVISOR    = 'MAX_TEAMS_PER_SUPERVISOR'
    KEY_REQUIRE_TEAM_INVITATION     = 'REQUIRE_TEAM_INVITATION'

    DEFAULTS = {
        KEY_MAX_PDF_MB: 10,
        KEY_WITHDRAWAL_DAYS: 14,
        KEY_WITHDRAWAL_LOCK_PHASE: 2,
        KEY_ALLOW_CHAIR_REOPEN_REJECTED: True,
        KEY_PROPOSAL_SUBMISSION_OPEN: True,
        KEY_ALLOW_CROSS_SPECIALIZATION: True,
        KEY_REQUIRE_SUPERVISOR_APPROVAL: True,
        KEY_EVALUATION_PASSING_SCORE: 60.0,
        KEY_MIN_TEAM_MEMBERS_LIMIT: 1,
        KEY_MAX_TEAM_MEMBERS_LIMIT: 15,
        KEY_MAX_TEAM_CAPACITY_DEFAULT: 5,
        KEY_MAX_TEAMS_PER_SUPERVISOR: 5,
        KEY_REQUIRE_TEAM_INVITATION: False,
        # مفاتيح التوافق مع بيانات البذور القديمة
        'max_proposal_file_size_mb': 10,
        'withdrawal_deadline_days': 14,
        'withdrawal_lock_phase': 2,
    }

    # ══════════════════════════════════════════════════════════════════════
    # P2: get_value مع branch-first fallback
    # ══════════════════════════════════════════════════════════════════════

    @classmethod
    def _extract_raw(cls, setting: SystemSetting) -> Any:
        """استخراج القيمة الخام من كائن الإعداد"""
        val = setting.value
        if isinstance(val, dict) and 'value' in val and len(val) == 1:
            return val['value']
        return val

    @classmethod
    def get_value(cls, key: str, default: Any = None, branch_id: Optional[int] = None) -> Any:
        """
        قراءة إعداد مع منطق الأولوية:
          1. إعداد الكلية (branch_id محدد) — إن وُجد
          2. إعداد عام (fk_branch=None)
          3. default أو DEFAULTS

        Args:
            key: مفتاح الإعداد
            default: قيمة افتراضية مخصصة (تتغلب على DEFAULTS)
            branch_id: معرف الكلية/الفرع للبحث عن إعداد خاص أولاً
        """
        qs = SystemSetting.objects.filter(key=key, is_deleted=False)

        # 1. ابحث عن إعداد خاص بالكلية
        if branch_id:
            branch_setting = qs.filter(fk_branch_id=branch_id).first()
            if branch_setting is not None and branch_setting.value is not None:
                return cls._extract_raw(branch_setting)

        # 2. الإعداد العام (fk_branch=None)
        global_setting = qs.filter(fk_branch__isnull=True).first()
        if global_setting is not None and global_setting.value is not None:
            return cls._extract_raw(global_setting)

        # 3. الافتراضي
        if default is not None:
            return default
        return cls.DEFAULTS.get(key)

    # ══════════════════════════════════════════════════════════════════════
    # Typed getters — تقبل branch_id اختيارياً
    # ══════════════════════════════════════════════════════════════════════

    @classmethod
    def get_proposal_max_file_size_mb(cls, branch_id: Optional[int] = None) -> int:
        val = cls.get_value(cls.KEY_MAX_PDF_MB, None, branch_id=branch_id)
        if val is None:
            val = cls.get_value('max_proposal_file_size_mb', 10, branch_id=branch_id)
        try:
            return max(1, min(int(float(val)), 100))
        except (TypeError, ValueError):
            return 10

    @classmethod
    def get_withdrawal_window_days(cls, branch_id: Optional[int] = None) -> int:
        val = cls.get_value(cls.KEY_WITHDRAWAL_DAYS, None, branch_id=branch_id)
        if val is None:
            val = cls.get_value('withdrawal_deadline_days', 14, branch_id=branch_id)
        try:
            return max(0, min(int(val), 365))
        except (TypeError, ValueError):
            return 14

    @classmethod
    def get_withdrawal_lock_phase_order(cls, branch_id: Optional[int] = None) -> int:
        val = cls.get_value(cls.KEY_WITHDRAWAL_LOCK_PHASE, None, branch_id=branch_id)
        if val is None:
            val = cls.get_value('withdrawal_lock_phase', 2, branch_id=branch_id)
        try:
            return max(1, min(int(val), 20))
        except (TypeError, ValueError):
            return 2

    @classmethod
    def _to_bool(cls, val: Any, default: bool = True) -> bool:
        if val is None:
            return default
        if isinstance(val, bool):
            return val
        return str(val).strip().lower() in ('true', '1', 'yes', 'on')

    @classmethod
    def get_current_academic_year_id(cls, branch_id: Optional[int] = None) -> Optional[int]:
        from system_management.models.AcademicYear import AcademicYear

        val = cls.get_value(cls.KEY_CURRENT_ACADEMIC_YEAR, None, branch_id=branch_id)
        if val is None:
            val = cls.get_value('current_academic_year_id', None, branch_id=branch_id)
        if val is not None:
            try:
                year_pk = int(val)
                if AcademicYear.objects.filter(id=year_pk, is_deleted=False).exists():
                    return year_pk
            except (TypeError, ValueError):
                pass
        current = AcademicYear.objects.filter(is_cournt=True, is_deleted=False).order_by('-order', '-id').first()
        if not current:
            current = AcademicYear.objects.filter(is_deleted=False).order_by('-order', '-id').first()
        return current.id if current else None

    @classmethod
    def get_current_academic_year_info(cls, branch_id: Optional[int] = None) -> Dict[str, Any]:
        from system_management.models.AcademicYear import AcademicYear

        year_id = cls.get_current_academic_year_id(branch_id=branch_id)
        ums_label = (
            AcademicYear.objects.filter(id=year_id, is_deleted=False)
            .values_list('year_m', flat=True)
            .first()
            or ''
        ) if year_id else ''
        val = cls.get_value(cls.KEY_CURRENT_ACADEMIC_YEAR_OBJ, None, branch_id=branch_id)
        if isinstance(val, dict):
            return {
                'id': year_id,
                'year': ums_label or val.get('year') or val.get('label') or '',
                'semester': int(val.get('semester') or 1),
                'is_active': val.get('is_active', True) is not False,
            }
        return {'id': year_id, 'year': ums_label, 'semester': 1, 'is_active': True}

    @classmethod
    def allow_chair_reopen_rejected(cls, branch_id: Optional[int] = None) -> bool:
        return cls._to_bool(cls.get_value(cls.KEY_ALLOW_CHAIR_REOPEN_REJECTED, True, branch_id=branch_id), True)

    @classmethod
    def is_proposal_submission_open(cls, branch_id: Optional[int] = None) -> bool:
        return cls._to_bool(cls.get_value(cls.KEY_PROPOSAL_SUBMISSION_OPEN, True, branch_id=branch_id), True)

    @classmethod
    def allow_cross_specialization(cls, branch_id: Optional[int] = None) -> bool:
        return cls._to_bool(cls.get_value(cls.KEY_ALLOW_CROSS_SPECIALIZATION, True, branch_id=branch_id), True)

    @classmethod
    def require_supervisor_approval(cls, branch_id: Optional[int] = None) -> bool:
        return cls._to_bool(cls.get_value(cls.KEY_REQUIRE_SUPERVISOR_APPROVAL, True, branch_id=branch_id), True)

    @classmethod
    def get_evaluation_passing_score(cls, branch_id: Optional[int] = None) -> Decimal:
        val = cls.get_value(cls.KEY_EVALUATION_PASSING_SCORE, Decimal('60.0'), branch_id=branch_id)
        try:
            score = Decimal(str(val))
            return max(Decimal('0'), min(score, Decimal('100')))
        except (InvalidOperation, TypeError, ValueError):
            return Decimal('60.0')

    @classmethod
    def get_min_team_members_limit(cls, branch_id: Optional[int] = None) -> int:
        val = cls.get_value(cls.KEY_MIN_TEAM_MEMBERS_LIMIT, 1, branch_id=branch_id)
        try:
            return max(1, min(int(val), 10))
        except (TypeError, ValueError):
            return 1

    @classmethod
    def get_max_team_members_limit(cls, branch_id: Optional[int] = None) -> int:
        val = cls.get_value(cls.KEY_MAX_TEAM_MEMBERS_LIMIT, 15, branch_id=branch_id)
        try:
            return max(1, min(int(val), 15))
        except (TypeError, ValueError):
            return 15

    @classmethod
    def get_max_team_capacity_default(cls, branch_id: Optional[int] = None) -> int:
        val = cls.get_value(cls.KEY_MAX_TEAM_CAPACITY_DEFAULT, 5, branch_id=branch_id)
        try:
            return max(1, min(int(val), 15))
        except (TypeError, ValueError):
            return 5

    @classmethod
    def get_max_teams_per_supervisor(cls, branch_id: Optional[int] = None) -> int:
        val = cls.get_value(cls.KEY_MAX_TEAMS_PER_SUPERVISOR, 5, branch_id=branch_id)
        try:
            return max(1, min(int(val), 50))
        except (TypeError, ValueError):
            return 5

    @classmethod
    def get_bool(cls, key: str, branch_id: Optional[int] = None, default: bool = False) -> bool:
        return cls._to_bool(cls.get_value(key, default, branch_id=branch_id), default)

    @classmethod
    def require_team_invitation(cls, branch_id: Optional[int] = None) -> bool:
        return cls.get_bool(cls.KEY_REQUIRE_TEAM_INVITATION, branch_id=branch_id, default=False)

    # ══════════════════════════════════════════════════════════════════════
    # Validation & Update
    # ══════════════════════════════════════════════════════════════════════

    @classmethod
    def validate_setting_value(cls, key: str, value: Any):
        k = (key or '').strip()
        raw = value.get('value') if isinstance(value, dict) and 'value' in value else value

        if k in (cls.KEY_MAX_PDF_MB, 'max_proposal_file_size_mb'):
            try:
                num = float(raw)
            except (TypeError, ValueError):
                raise ValidationException('حجم ملف خطة المشروع الأقصى يجب أن يكون رقماً بالميجابايت.')
            if num < 1 or num > 100:
                raise ValidationException('حجم الملف يجب أن يكون بين 1 و 100 ميجابايت.')

        elif k in (cls.KEY_WITHDRAWAL_DAYS, 'withdrawal_deadline_days'):
            try:
                num = int(raw)
            except (TypeError, ValueError):
                raise ValidationException('مهلة الانسحاب بالأيام يجب أن تكون عدداً صحيحاً.')
            if num < 0 or num > 365:
                raise ValidationException('مهلة الانسحاب يجب أن تكون بين 0 و 365 يوماً.')

        elif k in (cls.KEY_WITHDRAWAL_LOCK_PHASE, 'withdrawal_lock_phase'):
            try:
                num = int(raw)
            except (TypeError, ValueError):
                raise ValidationException('رقم مرحلة قفل الانسحاب يجب أن يكون عدداً صحيحاً.')
            if num < 1 or num > 20:
                raise ValidationException('رقم مرحلة قفل الانسحاب يجب أن يكون بين 1 و 20.')

        elif k == cls.KEY_EVALUATION_PASSING_SCORE:
            try:
                num = Decimal(str(raw))
            except (InvalidOperation, TypeError, ValueError):
                raise ValidationException('درجة النجاح الدنيا يجب أن تكون رقماً صالحاً.')
            if num < Decimal('0') or num > Decimal('100'):
                raise ValidationException('درجة النجاح الدنيا يجب أن تكون بين 0 و 100.')

        elif k in (cls.KEY_MIN_TEAM_MEMBERS_LIMIT, cls.KEY_MAX_TEAM_MEMBERS_LIMIT, cls.KEY_MAX_TEAM_CAPACITY_DEFAULT):
            try:
                num = int(raw)
            except (TypeError, ValueError):
                raise ValidationException('حدود عدد أعضاء الفريق يجب أن تكون عدداً صحيحاً.')
            max_allowed = 10 if k == cls.KEY_MIN_TEAM_MEMBERS_LIMIT else 15
            if num < 1 or num > max_allowed:
                raise ValidationException(f'قيمة {k} يجب أن تكون بين 1 و {max_allowed}.')

        elif k == cls.KEY_MAX_TEAMS_PER_SUPERVISOR:
            try:
                num = int(raw)
            except (TypeError, ValueError):
                raise ValidationException('الحد الأقصى للفرق لكل مشرف يجب أن يكون عدداً صحيحاً.')
            if num < 1 or num > 50:
                raise ValidationException('الحد الأقصى للفرق لكل مشرف يجب أن يكون بين 1 و 50.')

        elif k in (cls.KEY_CURRENT_ACADEMIC_YEAR, 'current_academic_year_id'):
            try:
                num = int(raw)
            except (TypeError, ValueError):
                raise ValidationException('معرف السنة الأكاديمية يجب أن يكون عدداً صحيحاً.')
            if num < 1 or num > 999999:
                raise ValidationException('معرف السنة الأكاديمية يجب أن يكون عدداً صحيحاً موجباً.')

        elif k == cls.KEY_CURRENT_ACADEMIC_YEAR_OBJ:
            if not isinstance(raw, dict) or not str(raw.get('year') or raw.get('label') or '').strip():
                raise ValidationException('يجب تمرير كائن السنة الأكاديمية متضمناً اسم السنة (year).')

        elif k in (
            cls.KEY_PROPOSAL_SUBMISSION_OPEN,
            cls.KEY_ALLOW_CROSS_SPECIALIZATION,
            cls.KEY_REQUIRE_SUPERVISOR_APPROVAL,
            cls.KEY_ALLOW_CHAIR_REOPEN_REJECTED,
            cls.KEY_REQUIRE_TEAM_INVITATION,
        ):
            if not isinstance(raw, bool) and str(raw).strip().lower() not in ('true', 'false', '1', '0', 'yes', 'no'):
                raise ValidationException(f'قيمة الإعداد {k} يجب أن تكون منطقية (true/false).')

    @classmethod
    def update_setting(
        cls, setting: SystemSetting, new_value: Any,
        actor_user, description: str = None, request=None
    ) -> SystemSetting:
        cls.validate_setting_value(setting.key, new_value)
        old_val = setting.value
        setting.value = new_value
        if description is not None:
            setting.description = description
        if actor_user and getattr(actor_user, 'is_authenticated', False):
            setting.updated_by_user_id = actor_user.id
            setting.fk_updated_by = actor_user
        setting.save()

        AuditService.log(
            actor_user=actor_user,
            action='UPDATE_SETTING',
            entity_type='SystemSetting',
            entity_id=setting.key,
            old_values={'value': old_val},
            new_values={'value': new_value},
            reason=f'تحديث إعداد النظام {setting.key} [فرع: {setting.fk_branch_id or "عام"}]',
            request=request,
        )
        return setting

    @classmethod
    def get_or_create_branch_setting(
        cls, key: str, branch_id: int, initial_value: Any = None, description: str = ''
    ) -> SystemSetting:
        """
        P2: الحصول على إعداد خاص بكلية أو إنشاؤه.
        إذا لم يوجد إعداد خاص، يُنشئ واحداً مستنسخاً من الإعداد العام أو الافتراضي.
        """
        setting, created = SystemSetting.objects.get_or_create(
            key=key,
            fk_branch_id=branch_id,
            is_deleted=False,
            defaults={
                'value': initial_value if initial_value is not None else cls.get_value(key),
                'description': description or f'إعداد خاص بالفرع {branch_id}',
            }
        )
        return setting
