"""
gpms/views/choices_api.py
نقطة استعلام موحدة للخيارات (Choices) مع قائمة بيضاء صارمة لـ models.Choices فقط.
تمنع الوصول لأي رموز اعتباطية في globals() مثل APIView أو ResponseHandler.
"""
import inspect
from django.db import models
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from OpenSoftCoreV41.screens import choices as core_screen_choices
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from config import levels as config_levels_module
from gpms import choices as gpms_choices_module
from gpms.choices.choices import BaseIntergerChoices, BaseTextChoices


_BASE_EXCLUDED = {
    models.Choices,
    models.IntegerChoices,
    models.TextChoices,
    BaseIntergerChoices,
    BaseTextChoices,
    config_levels_module.BaseIntergerChoices,
}


def _build_choices_whitelist():
    whitelist = {}
    for mod in (core_screen_choices, config_levels_module, gpms_choices_module):
        for name, obj in inspect.getmembers(mod, inspect.isclass):
            if issubclass(obj, models.Choices) and obj not in _BASE_EXCLUDED:
                whitelist[name] = obj
    return whitelist


ALLOWED_CHOICES_MAP = _build_choices_whitelist()


def get_choices_to_list(choices):
    data_list = []
    for choice in choices:
        data_list.append({
            'id': choice,
            'name': choice.label,
            'key': choice.name,
        })
    return data_list


class GetChoicesAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, choices):
        choice_cls = ALLOWED_CHOICES_MAP.get(choices)
        if choice_cls is None:
            return ResponseHandler.not_found(message=f"الخيار {choices} غير موجود")

        if not getattr(request.user, 'is_superuser', False) and choices == 'CompanyLevelChoices':
            user_org = getattr(getattr(request.user, 'fk_organization', None), 'company_level', None)
            all_list = get_choices_to_list(choice_cls)
            filtered = (
                [c for c in all_list if 'id' in c and c['id'] > user_org]
                if user_org is not None
                else all_list
            )
            return ResponseHandler.success(data=filtered)

        return ResponseHandler.success(data=get_choices_to_list(choice_cls))
