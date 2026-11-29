"""
gpms/dev_ums/urls.py
مسارات التشغيل المحلي لنظام الجامعات (UMS) مع GPMS.
- يضمّن جميع أنظمة UMS العاملة (`system_management`, `academic_affairs`, `student_affairs`,
  `employee_affairs`, `coordinations`, `control`, `exam`, `graduates_affairs`, `d_services`...).
- يتجاوز فقط الوحدتين الناقصتين في النسخة المحلية من UMS (`postgraduate_studies.config` و`migration_engine.urls`)
  دون أي تعديل على ملفاتهما، ويوفر بديلاً محلياً لـ `choices/<str:choices>/` لتشغيل شاشات UMS بسلاسة.
"""
import importlib
import logging
from django.contrib import admin
from django.urls import include, path
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from system_management.apis.GetCurrentYear import GetCurrentYearAPIView
from config.imports.viewmodel_core import urlpatterns_core

logger = logging.getLogger(__name__)


def _build_dev_choices_registry():
    registry = {}
    choice_modules = [
        'gpms.choices',
        'system_management.choices.choices',
        'OpenSoftCoreV41.screens.choices',
        'employee_affairs.choices.choices',
        'employee_affairs.integrations.choices',
        'coordinations.common.choices',
        'd_services.choices.choices',
    ]
    for mod_path in choice_modules:
        try:
            mod = importlib.import_module(mod_path)
            for name in dir(mod):
                if name.startswith('_'):
                    continue
                obj = getattr(mod, name)
                if isinstance(obj, type) and hasattr(obj, 'choices'):
                    registry[name] = obj
        except Exception as exc:
            logger.debug('Skipping optional choices module %s: %s', mod_path, exc)
    return registry


_DEV_CHOICES_REGISTRY = _build_dev_choices_registry()


class DevUMSChoicesAPIView(APIView):
    """بديل محلي لـ system_management.choices.choices_apis.getChoices عند غياب postgraduate_studies.config."""
    permission_classes = [IsAuthenticated]

    def get(self, request, choices):
        cls = _DEV_CHOICES_REGISTRY.get(choices)
        if cls is None:
            return ResponseHandler.not_found(message=f'Unknown choices enum: {choices}')
        data_list = [
            {'id': choice.value if hasattr(choice, 'value') else choice, 'name': str(choice.label), 'key': choice.name}
            for choice in cls
        ]
        if not getattr(request.user, 'is_superuser', False) and choices == 'CompanyLevelChoices':
            user_org = getattr(getattr(request.user, 'fk_organization', None), 'company_level', None)
            if user_org is not None:
                data_list = [c for c in data_list if c['id'] > user_org]
        return ResponseHandler.success(data=data_list)


def _optional_include(prefix: str, module_path: str):
    try:
        importlib.import_module(module_path)
        return path(prefix, include(module_path))
    except Exception as exc:
        logger.warning('Skipping broken local UMS URL module %s: %s', module_path, exc)
        return None


_CANDIDATE_ROUTES = [
    ('choices/', 'system_management.choices.urls'),
    ('system-management/', 'system_management.urls'),
    ('academic-affairs/', 'academic_affairs.urls'),
    ('student-affairs/', 'student_affairs.urls'),
    ('employee-affairs/', 'employee_affairs.urls'),
    ('coordination/', 'coordinations.urls'),
    ('control/', 'control.urls'),
    ('exam/', 'exam.urls'),
    ('graduates-affairs/', 'graduates_affairs.urls'),
    ('d-services/', 'd_services.urls'),
    ('postgraduate-studies/', 'postgraduate_studies.urls'),
    ('integration/', 'middleware_system.urls'),
    ('financial-integration/', 'financial_integration.urls'),
    ('migration-engine/', 'migration_engine.urls'),
    ('gpms/', 'gpms.urls'),
]

urlpatterns = [
    path('admin/', admin.site.urls),
    path('get-header/', GetCurrentYearAPIView.as_view(), name='get-current-year'),
    path('common/get-header/', GetCurrentYearAPIView.as_view(), name='common-get-current-year'),
]

_choices_loaded = False
for _prefix, _mod in _CANDIDATE_ROUTES:
    _entry = _optional_include(_prefix, _mod)
    if _entry is not None:
        urlpatterns.append(_entry)
        if _prefix == 'choices/':
            _choices_loaded = True

if not _choices_loaded:
    urlpatterns.append(path('choices/<str:choices>/', DevUMSChoicesAPIView.as_view(), name='dev-ums-choices'))

urlpatterns += urlpatterns_core
