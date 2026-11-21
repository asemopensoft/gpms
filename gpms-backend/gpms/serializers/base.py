"""gpms/serializers/base.py"""
from config.imports.viewmodel_core import DynamicFieldsModelSerializer
from rest_framework import serializers


class GPMSBaseSerializer(DynamicFieldsModelSerializer):
    """الـ Serializer الأساسي لجميع موديلات GPMS"""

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
        return data

