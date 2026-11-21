"""gpms/apps.py"""
from django.apps import AppConfig


class GpmsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gpms'
    verbose_name = 'نظام إدارة المشاريع البحثية'

