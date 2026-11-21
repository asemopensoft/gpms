"""
gpms/services/settings_service.py
الخدمة المركزية لإدارة وقراءة إعدادات النظام (SystemSetting)

P2 — منطق الأولوية (Branch-first with Global fallback):
  1. إعداد خاص بالكلية (fk_branch=branch_id)   ← أعلى أولوية
  2. إعداد عام (fk_branch=None)                   ← Fallback
  3. القيمة الافتراضية في DEFAULTS               ← آخر ملجأ
"""
from typing import Any, Optional
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException
from gpms.models import SystemSetting
from .audit_service import AuditService


class SettingsService:
    """إدارة السياسات القابلة للتهيئة في GPMS"""

    KEY_MAX_PDF_MB               = 'PROPOSAL_MAX_FILE_SIZE_MB'
    KEY_WITHDRAWAL_DAYS          = 'WITHDRAWAL_WINDOW_DAYS'
    KEY_WITHDRAWAL_LOCK_PHASE    = 'WITHDRAWAL_LOCK_PHASE_ORDER'
    KEY_CURRENT_ACADEMIC_YEAR    = 'CURRENT_ACADEMIC_YEAR_ID'
    KEY_ALLOW_CHAIR_REOPEN_REJECTED = 'ALLOW_CHAIR_REOPEN_REJECTED_PROPOSAL'

    DEFAULTS = {
        KEY_MAX_PDF_MB: 10,
        KEY_WITHDRAWAL_DAYS: 14,
        KEY_WITHDRAWAL_LOCK_PHASE: 2,
        KEY_CURRENT_ACADEMIC_YEAR: 2026,
        KEY_ALLOW_CHAIR_REOPEN_REJECTED: True,
        # مفاتيح التوافق مع بيانات البذور القديمة
        'max_proposal_file_size_mb': 10,
        'withdrawal_deadline_days': 14,
        'withdrawal_lock_phase': 2,
        'current_academic_year_id': 2026,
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
    def get_current_academic_year_id(cls, branch_id: Optional[int] = None) -> int:
        val = cls.get_value(cls.KEY_CURRENT_ACADEMIC_YEAR, None, branch_id=branch_id)
        if val is None:
            val = cls.get_value('current_academic_year_id', 2026, branch_id=branch_id)
        try:
            return int(val)
        except (TypeError, ValueError):
            return 2026

    @classmethod
    def allow_chair_reopen_rejected(cls, branch_id: Optional[int] = None) -> bool:
        val = cls.get_value(cls.KEY_ALLOW_CHAIR_REOPEN_REJECTED, True, branch_id=branch_id)
        if isinstance(val, bool):
            return val
        return str(val).lower() in ('true', '1', 'yes')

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
                raise ValidationException('حجم ملف البروبوزل الأقصى يجب أن يكون رقماً بالميجابايت.')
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
