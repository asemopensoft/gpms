"""
gpms/services/notification_service.py
خدمة الإشعارات الداخلية الفعلية لنظام GPMS (P2)
جميع عمليات الإرسال محمية بـ try/except حتى لا تعطل المعاملات الأكاديمية الأساسية أبداً.
"""
import logging
from typing import Iterable, List, Optional, Union
from django.utils import timezone
from OpenSoftCoreV41.usermanager.models.User import User
from gpms.models import GPMSNotification
from gpms.choices import (
    MemberStatusChoices,
    NotificationCategoryChoices,
    NotificationSeverityChoices,
)

logger = logging.getLogger(__name__)


class NotificationService:
    """الخدمة المركزية لإنشاء وإدارة الإشعارات الداخلية الفعلية"""

    @classmethod
    def _resolve_recipient_ids(cls, recipients) -> List[int]:
        if recipients is None:
            return []
        if isinstance(recipients, (int, User)):
            recipients = [recipients]
        ids = set()
        for item in recipients:
            if item is None:
                continue
            if isinstance(item, int):
                ids.add(item)
            elif hasattr(item, 'id') and getattr(item, 'id', None):
                ids.add(int(item.id))
        if not ids:
            return []
        return list(User.objects.filter(id__in=ids, is_active=True).values_list('id', flat=True))

    @classmethod
    def notify(
        cls,
        recipients: Union[User, int, Iterable[Union[User, int]]],
        title_ar: str,
        title_en: str,
        body_ar: str,
        body_en: str = '',
        category: str = NotificationCategoryChoices.SYSTEM,
        severity: str = NotificationSeverityChoices.INFO,
        action_route: str = '',
        entity_type: str = '',
        entity_id: Optional[int] = None,
    ) -> List[GPMSNotification]:
        """إنشاء إشعارات آمنة لمستلم واحد أو مجموعة مستلمين دون التأثير على المعاملة الجارية."""
        try:
            recipient_ids = cls._resolve_recipient_ids(recipients)
            if not recipient_ids:
                return []
            objs = [
                GPMSNotification(
                    fk_recipient_id=uid,
                    title_ar=(title_ar or '')[:255],
                    title_en=(title_en or '')[:255],
                    body_ar=body_ar or '',
                    body_en=body_en or '',
                    category=category or NotificationCategoryChoices.SYSTEM,
                    severity=severity or NotificationSeverityChoices.INFO,
                    action_route=(action_route or '')[:120],
                    entity_type=(entity_type or '')[:80],
                    entity_id=int(entity_id) if entity_id is not None else None,
                    is_read=False,
                )
                for uid in recipient_ids
            ]
            return GPMSNotification.objects.bulk_create(objs)
        except Exception as exc:
            logger.warning("GPMS NotificationService.notify failed safely: %s", exc)
            return []

    @classmethod
    def get_student_user_id(cls, student_id: Optional[int]) -> Optional[int]:
        if not student_id:
            return None
        try:
            from .ums_bridge import UMSIntegrationBridge
            dto = UMSIntegrationBridge.get_student_by_id(int(student_id))
            if dto and dto.user_id:
                return int(dto.user_id)
        except Exception:
            pass
        return None

    @classmethod
    def get_employee_user_id(cls, employee_id: Optional[int]) -> Optional[int]:
        if not employee_id:
            return None
        try:
            from .ums_bridge import UMSIntegrationBridge
            dto = UMSIntegrationBridge.get_employee_by_id(int(employee_id))
            if dto and dto.user_id:
                return int(dto.user_id)
        except Exception:
            pass
        return None

    @classmethod
    def get_team_member_user_ids(cls, team, include_completed: bool = False) -> List[int]:
        if not team:
            return []
        try:
            statuses = [MemberStatusChoices.ACTIVE]
            if include_completed:
                statuses.append(MemberStatusChoices.COMPLETED)
            student_ids = list(
                team.members.filter(
                    status__in=statuses,
                    is_deleted=False,
                ).values_list('fk_student_id', flat=True)
            )
            from .ums_bridge import UMSIntegrationBridge
            s_map = UMSIntegrationBridge.get_students_map(student_ids)
            return [int(dto.user_id) for dto in s_map.values() if dto and dto.user_id]
        except Exception:
            return []

    @classmethod
    def get_team_representative_user_id(cls, team) -> Optional[int]:
        if not team:
            return None
        try:
            rep = team.members.filter(
                status=MemberStatusChoices.ACTIVE,
                is_representative=True,
                is_deleted=False,
            ).first()
            if rep:
                return cls.get_student_user_id(rep.fk_student_id)
        except Exception:
            return None
        return None

    @classmethod
    def get_branch_chairs_and_admins_user_ids(
        cls,
        branch_id: Optional[int] = None,
        section_id: Optional[int] = None,
    ) -> List[int]:
        """استرجاع معرفات رؤساء الأقسام ومديري الجامعة في الفرع (للتنبيهات الإدارية/التعثر)."""
        try:
            from gpms.permissions import GPMSAccessControl
            from gpms.choices import GPMSRoleChoices
            qs = User.objects.filter(is_active=True).prefetch_related('groups')
            if branch_id:
                qs = qs.filter(fk_organization_id=branch_id)
            out = []
            for u in qs:
                roles = GPMSAccessControl.get_user_roles(u)
                if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
                    out.append(u.id)
                elif GPMSRoleChoices.R05_DEPT_HEAD in roles:
                    if section_id:
                        headed = GPMSAccessControl.get_chair_section_ids(u)
                        if not headed or int(section_id) in headed:
                            out.append(u.id)
                    else:
                        out.append(u.id)
            return out
        except Exception:
            return []

    @classmethod
    def mark_read(cls, notification: GPMSNotification, user) -> GPMSNotification:
        if not notification.is_read:
            notification.is_read = True
            notification.read_at = timezone.now()
            notification.save(update_fields=['is_read', 'read_at'])
        return notification

    @classmethod
    def mark_all_read(cls, user) -> int:
        if not user or not getattr(user, 'is_authenticated', False):
            return 0
        return GPMSNotification.objects.filter(
            fk_recipient=user,
            is_read=False,
            is_deleted=False,
        ).update(is_read=True, read_at=timezone.now())

    @classmethod
    def unread_count(cls, user) -> int:
        if not user or not getattr(user, 'is_authenticated', False):
            return 0
        return GPMSNotification.objects.filter(
            fk_recipient=user,
            is_read=False,
            is_deleted=False,
        ).count()
