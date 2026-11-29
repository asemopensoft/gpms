"""gpms/serializers/base.py"""
from config.imports.viewmodel_core import DynamicFieldsModelSerializer
from rest_framework import serializers


UMS_EXTERNAL_APP_LABELS = frozenset({
    'student_affairs',
    'employee_affairs',
    'system_management',
    'academic_affairs',
})


def format_user_name(user) -> str:
    """تنسيق الاسم الكامل لمستخدم OpenSoftCoreV41 مع الرجوع لاسم المستخدم."""
    if not user:
        return ''
    fn = (getattr(user, 'first_name', '') or '').strip()
    ln = (getattr(user, 'last_name', '') or '').strip()
    return f'{fn} {ln}'.strip() or getattr(user, 'username', '') or ''


class GPMSBaseSerializer(DynamicFieldsModelSerializer):
    """الـ Serializer الأساسي لجميع موديلات GPMS مع توافق كامل لمفاتيح علاقات UMS المباشرة"""

    @classmethod
    def _get_ums_fk_fields(cls):
        if '_ums_fk_fields_cache' in cls.__dict__:
            return cls.__dict__['_ums_fk_fields_cache']
        model = getattr(getattr(cls, 'Meta', None), 'model', None)
        if not model:
            return ()
        fks = []
        for field in model._meta.concrete_fields:
            if field.is_relation and getattr(field, 'many_to_one', False):
                rel_model = getattr(field, 'related_model', None)
                if rel_model and rel_model._meta.app_label in UMS_EXTERNAL_APP_LABELS:
                    fks.append((field.name, field.attname))
        result = tuple(fks)
        cls._ums_fk_fields_cache = result
        return result

    def to_internal_value(self, data):
        if hasattr(data, 'get'):
            ums_fks = self._get_ums_fk_fields()
            needs_alias = any(attname in data and fname not in data for fname, attname in ums_fks)
            if needs_alias:
                mutable = data.copy() if hasattr(data, 'copy') else dict(data)
                for fname, attname in ums_fks:
                    if attname in mutable and fname not in mutable:
                        mutable[fname] = mutable[attname]
                data = mutable
        return super().to_internal_value(data)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # تنظيف مسارات الملفات
        for field_name, field_obj in self.fields.items():
            if isinstance(field_obj, (serializers.ImageField, serializers.FileField)):
                file_field = getattr(instance, field_name, None)
                if file_field and hasattr(file_field, 'url'):
                    data[field_name] = file_field.url
                else:
                    data[field_name] = None
        # توافق الحقول مع واجهات GPMS: إظهار fk_*_id إلى جانب fk_* لعلاقات UMS المباشرة
        for fname, attname in self._get_ums_fk_fields():
            if fname in data and attname not in data:
                data[attname] = getattr(instance, attname, None)
        return data

