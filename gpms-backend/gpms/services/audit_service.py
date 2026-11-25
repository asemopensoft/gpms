"""
gpms/services/audit_service.py
خدمة التدقيق المركزية (AuditService) — تطبيق القاعدة BR35 و WF27
"""
import ipaddress
from typing import Any, Dict, Optional
from gpms.models import AuditLog


def _parse_valid_ip(raw_value: Optional[str]) -> Optional[str]:
    """QA-018: التحقق من صحة عنوان IP قبل حفظه في سجل التدقيق لمنع التلاعب بترويسة X-Forwarded-For."""
    if not raw_value:
        return None
    candidate = str(raw_value).split(',')[0].strip()
    if not candidate:
        return None
    try:
        return str(ipaddress.ip_address(candidate))
    except ValueError:
        return None

SENSITIVE_KEYS = {
    'password', 'token', 'access', 'refresh', 'secret',
    'secret_key', 'client_secret', 'authorization', 'cookie',
}


def _sanitize_payload(payload: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not isinstance(payload, dict):
        return {}
    cleaned = {}
    for k, v in payload.items():
        if str(k).lower() in SENSITIVE_KEYS:
            continue
        if isinstance(v, dict):
            cleaned[k] = _sanitize_payload(v)
        elif isinstance(v, (str, int, float, bool, list)) or v is None:
            cleaned[k] = v
        else:
            cleaned[k] = str(v)
    return cleaned


class AuditService:
    """الخدمة المركزية الموحدة لتوثيق العمليات والقرارات الحساسة في GPMS"""

    @staticmethod
    def log(
        *,
        actor_user=None,
        actor_user_id: Optional[int] = None,
        action: str,
        entity_type: str,
        entity_id: Any,
        old_values: Optional[Dict[str, Any]] = None,
        new_values: Optional[Dict[str, Any]] = None,
        reason: str = '',
        branch_id: Optional[int] = None,
        request=None,
    ) -> AuditLog:
        resolved_user_id = actor_user_id
        resolved_user = actor_user

        if resolved_user is not None and getattr(resolved_user, 'is_authenticated', False):
            resolved_user_id = resolved_user.id
            if branch_id is None:
                branch_id = getattr(resolved_user, 'fk_organization_id', None)
        elif resolved_user_id is None:
            resolved_user_id = 0
            resolved_user = None

        ip_address = None
        request_id = ''
        if request is not None:
            from django.conf import settings as django_settings
            if getattr(django_settings, 'USE_PROXY_SSL', False):
                ip_address = (
                    _parse_valid_ip(request.META.get('HTTP_X_FORWARDED_FOR'))
                    or _parse_valid_ip(request.META.get('REMOTE_ADDR'))
                )
            else:
                ip_address = _parse_valid_ip(request.META.get('REMOTE_ADDR'))
            request_id = request.META.get('HTTP_X_REQUEST_ID', '') or ''

        return AuditLog.objects.create(
            fk_actor=resolved_user if (resolved_user and getattr(resolved_user, 'pk', None)) else None,
            fk_actor_user_id=resolved_user_id or 0,
            fk_branch_id=branch_id,
            action=str(action).upper()[:50],
            entity_type=str(entity_type)[:100],
            entity_id=str(entity_id)[:50],
            old_values=_sanitize_payload(old_values),
            new_values=_sanitize_payload(new_values),
            reason=reason or '',
            request_id=request_id[:100],
            ip_address=ip_address,
        )

