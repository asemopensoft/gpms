"""
gpms/models/base.py
الاستيرادات الأساسية المشتركة لموديلات GPMS
"""
from OpenSoftCoreV41.utils.abstract_models.soft_delete_model import SoftDeleteModel, models
from OpenSoftCoreV41.utils.abstract_models.ex_id_model import ExIdModel
from django.utils.translation import gettext_lazy as _
from django.db.models import Q
