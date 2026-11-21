"""
utils/BasePermissionsClasses.py
نظام صلاحيات GPMS المبني على OpenSoftCoreV41

يُعرِّف PermissionViewSetMixin مخصص لـ GPMS
يستخدم جداول الصلاحيات الخاصة بالمشاريع بدلاً من جداول UMS (College/Specialization)
"""

from django.core.exceptions import ImproperlyConfigured
from django.db.models import Q
from django.utils.translation import gettext_lazy as _
from rest_framework.exceptions import PermissionDenied
from OpenSoftCoreV41.common.models.Branch import Organization


class PermissionViewSetMixin:
    """
    Generic permission mixin لـ GPMS ViewSets.

    يستخدم للتحكم في الوصول بناءً على جداول صلاحيات GPMS.

    Usage:
        class ProjectMVS(PermissionViewSetMixin, AllMVS):
            permission_configs = [
                {
                    "model": SomeGPMSPermissionModel,
                    "permission_field": "fk_project",
                    "fields": ["fk_project", "fk_team__fk_project"],
                    "operator": "OR",
                },
            ]
    """

    permission_configs = None

    def is_manager(self):
        return getattr(self.request.user, 'is_manager', False)

    def get_permission_configs(self):
        if self.permission_configs is None:
            raise ImproperlyConfigured(
                f"{type(self).__name__} must define 'permission_configs'.\n"
                f"Use [] for no restrictions, or a list of config dicts."
            )
        return list(self.permission_configs)

    def _validate_permission_configs(self):
        configs = self.get_permission_configs()
        for i, config in enumerate(configs):
            if not isinstance(config, dict):
                raise ImproperlyConfigured(f"permission_configs[{i}] must be a dict.")
            if 'model' not in config:
                raise ImproperlyConfigured(f"permission_configs[{i}] missing 'model' key.")
            if 'fields' not in config:
                raise ImproperlyConfigured(f"permission_configs[{i}] missing 'fields' key.")
            if not isinstance(config['fields'], (list, tuple)) or not config['fields']:
                raise ImproperlyConfigured(f"permission_configs[{i}]['fields'] must be a non-empty list.")

    def get_permission_field(self, config):
        return config.get('permission_field', 'id')

    def get_permission_subquery(self, config):
        model = config['model']
        permission_field = self.get_permission_field(config)
        return model.objects.filter(
            fk_user=self.request.user
        ).values_list(permission_field, flat=True).distinct()

    def is_valid_field(self, model, field_path):
        current_model = model
        for attr in field_path.split('__'):
            try:
                field = current_model._meta.get_field(attr)
                related = getattr(field, 'related_model', None)
                if related:
                    current_model = related
            except Exception:
                return False
        return True

    def get_valid_fields(self, model, fields):
        return [f for f in fields if self.is_valid_field(model, f)]

    def _apply_permission_filter(self, queryset):
        if self.is_manager():
            return queryset

        configs = self.get_permission_configs()
        if not configs:
            return queryset

        final_q = None
        prev_operator = None

        for config in configs:
            fields = config['fields']
            valid_fields = self.get_valid_fields(queryset.model, fields)

            if not valid_fields:
                group_q = Q(pk__in=[])
            else:
                permission_qs = self.get_permission_subquery(config)
                group_q = None
                for field in valid_fields:
                    q_obj = Q(**{f"{field}__in": permission_qs})
                    group_q = q_obj if group_q is None else group_q | q_obj

            if final_q is None:
                final_q = group_q
            else:
                operator = (prev_operator or config.get('operator', 'AND')).upper()
                if operator == 'OR':
                    final_q |= group_q
                else:
                    final_q &= group_q

            prev_operator = config.get('operator')

        if final_q is None:
            return queryset

        return queryset.filter(final_q)

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        self._validate_permission_configs()

    def get_queryset(self):
        return self._apply_permission_filter(super().get_queryset())

    def resolve_nested_attr(self, obj, path):
        value = obj
        for attr in path.split('__'):
            if isinstance(value, dict):
                value = value.get(attr)
            else:
                value = getattr(value, attr, None)
            if value is None:
                return None
        return getattr(value, 'pk', value)

    def get_object(self):
        obj = super().get_object()
        if self.is_manager():
            return obj

        configs = self.get_permission_configs()
        allowed = False

        for config in configs:
            values = [
                v for field in config['fields']
                if (v := self.resolve_nested_attr(obj, field)) is not None
            ]
            if values:
                model = config['model']
                permission_field = self.get_permission_field(config)
                exists = model.objects.filter(
                    fk_user=self.request.user,
                    **{f"{permission_field}__in": values}
                ).exists()
                if exists:
                    allowed = True
                    break

        if not allowed:
            raise PermissionDenied(_("لا تملك صلاحية الوصول لهذا السجل."))

        return obj

    def perform_create(self, serializer):
        extra_data = {'fk_branch': self.request.user.fk_organization}
        serializer.save(**{
            k: v for k, v in extra_data.items()
            if k in {f.name for f in serializer.Meta.model._meta.get_fields()}
        })

    def perform_update(self, serializer):
        extra_data = {'fk_branch': self.request.user.fk_organization}
        serializer.save(**{
            k: v for k, v in extra_data.items()
            if k in {f.name for f in serializer.Meta.model._meta.get_fields()}
        })


__all__ = ['PermissionViewSetMixin']

