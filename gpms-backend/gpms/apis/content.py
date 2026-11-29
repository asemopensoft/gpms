"""
gpms/apis/content.py
APIs للمحتوى، الإعدادات، استفسارات التواصل، وسجل التدقيق
تطبق القواعد: BR35–BR37 والمسار: WF27.
"""
from django.db.models import Q
from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.exceptions import NotFound, PermissionDenied
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.utils.helpers.exceptions.exceptions import ValidationException

from .base import GPMSScopedMVS
from gpms.choices import GPMSRoleChoices
from gpms.permissions import GPMSAccessControl
from gpms.services import SettingsService, AuditService, EligibilityService
from gpms.serializers.base import format_user_name
from gpms.models import (
    FAQCategory,
    FAQ,
    ContentPage,
    Announcement,
    EcosystemNode,
    SystemSetting,
    ContactInquiry,
    AuditLog,
)
from gpms.serializers import (
    FAQCategorySerializer,
    FAQSerializer,
    ContentPageSerializer,
    AnnouncementSerializer,
    SystemSettingSerializer,
    ContactInquirySerializer,
    AuditLogSerializer,
    EcosystemNodeSerializer,
)

class FAQCategoryMVS(GPMSScopedMVS):
    queryset = FAQCategory.objects.filter(is_deleted=False).order_by('order', 'id')
    serializer_class = FAQCategorySerializer

class FAQMVS(GPMSScopedMVS):
    queryset = FAQ.objects.filter(is_deleted=False).select_related('fk_category').order_by('order', 'id')
    serializer_class = FAQSerializer

    @action(detail=False, methods=['get'], url_path='public', permission_classes=[AllowAny])
    def public(self, request):
        """الأسئلة الشائعة المنشورة - متاحة للزوار والطلاب بدون مصادقة (P07)"""
        faqs = FAQ.objects.filter(
            is_deleted=False, is_published=True
        ).select_related('fk_category').order_by('fk_category__order', 'order')
        return ResponseHandler.success(
            data=FAQSerializer(faqs, many=True).data
        )

class ContentPageMVS(GPMSScopedMVS):
    queryset = ContentPage.objects.filter(is_deleted=False).order_by('id')
    serializer_class = ContentPageSerializer

    @action(detail=False, methods=['get'], url_path='by-slug/(?P<slug>[^/.]+)', permission_classes=[AllowAny])
    def by_slug(self, request, slug=None):
        """جلب صفحة محتوى منشورة بالـ slug مع إرجاع 404 منظم بدلاً من 500"""
        page = ContentPage.objects.filter(slug=slug, is_deleted=False, is_published=True).first()
        if not page:
            raise NotFound(detail=f'صفحة المحتوى المطلوبة ({slug}) غير موجودة أو غير منشورة.')
        return ResponseHandler.success(data=ContentPageSerializer(page).data)

class AnnouncementMVS(GPMSScopedMVS):
    queryset = Announcement.objects.filter(is_deleted=False).order_by('-published_at', '-id')
    serializer_class = AnnouncementSerializer
    branch_lookup_field = 'target_branch_id'
    branch_allow_null = True

class SystemSettingMVS(GPMSScopedMVS):
    queryset = SystemSetting.objects.filter(is_deleted=False).select_related('fk_updated_by', 'fk_branch').order_by('key')
    serializer_class = SystemSettingSerializer
    branch_lookup_field = 'fk_branch_id'
    branch_allow_null = True
    enable_actions = ['list', 'retrieve', 'create', 'update', 'partial_update', 'filter']

    def get_queryset(self):
        """P2: فلترة الإعدادات بالكلية/الفرع"""
        qs = super().get_queryset()
        params = self.request.query_params
        branch_id = params.get('branch_id') or params.get('branch')
        is_global = params.get('is_global')

        if branch_id:
            # إعدادات الفرع + الإعدادات العامة (fallback)
            from django.db.models import Q
            qs = qs.filter(Q(fk_branch_id=branch_id) | Q(fk_branch__isnull=True))
        elif is_global == 'true':
            qs = qs.filter(fk_branch__isnull=True)

        return qs

    def _assert_setting_write_permission(self, user, target_branch_id):
        GPMSAccessControl.require_roles(
            user,
            [
                GPMSRoleChoices.R01_ADMIN,
                GPMSRoleChoices.R02_MINISTRY,
                GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
            ],
            'تعديل إعدادات المنظومة محصور بالإدارة المركزية أو إدارة الجامعة فقط.',
        )
        if not GPMSAccessControl.is_central_actor(user):
            if target_branch_id is None:
                raise PermissionDenied('لا يُسمح لغير الإدارة المركزية بإنشاء أو تعديل الإعدادات العامة للنظام.')
            allowed_branches = GPMSAccessControl.get_user_branch_ids(user)
            if not allowed_branches or int(target_branch_id) not in allowed_branches:
                raise PermissionDenied('لا يمكنك تعديل إعدادات فرع/جامعة خارج نطاق صلاحيتك.')

    def perform_create(self, serializer):
        """QA-012: السماح بحفظ إعداد عام أو فرعي عبر SettingsService مع التحقق من الصلاحية والنطاق"""
        key = serializer.validated_data.get('key')
        value = serializer.validated_data.get('value')
        description = serializer.validated_data.get('description', '')
        branch = serializer.validated_data.get('fk_branch')
        branch_id = getattr(branch, 'id', None)

        self._assert_setting_write_permission(self.request.user, branch_id)

        if not key or not str(key).strip():
            raise ValidationException('يجب تحديد مفتاح الإعداد.')

        SettingsService.validate_setting_value(key, value)
        existing = SystemSetting.objects.filter(
            key=key,
            fk_branch=branch,
            is_deleted=False,
        ).first()
        if existing:
            updated = SettingsService.update_setting(
                setting=existing,
                new_value=value,
                actor_user=self.request.user,
                description=description or existing.description,
                request=self.request,
            )
            serializer.instance = updated
            return updated

        setting = SystemSetting.objects.create(
            key=key,
            fk_branch=branch,
            value=value,
            description=description,
            fk_updated_by=self.request.user,
            updated_by_user_id=getattr(self.request.user, 'id', None),
        )
        AuditService.log(
            actor_user=self.request.user,
            action='CREATE_SYSTEM_SETTING',
            entity_type='SystemSetting',
            entity_id=setting.id,
            new_values={'key': setting.key, 'value': setting.value, 'branch_id': branch_id},
            reason=description or 'إنشاء إعداد منظومة',
            branch_id=branch_id,
            request=self.request,
        )
        serializer.instance = setting
        return setting

    def perform_update(self, serializer):
        setting = self.get_object()
        self._assert_setting_write_permission(self.request.user, setting.fk_branch_id)
        new_branch = serializer.validated_data.get('fk_branch', setting.fk_branch)
        if getattr(new_branch, 'id', None) != setting.fk_branch_id:
            self._assert_setting_write_permission(self.request.user, getattr(new_branch, 'id', None))
        new_value = serializer.validated_data.get('value', setting.value)
        description = serializer.validated_data.get('description', setting.description)
        updated = SettingsService.update_setting(
            setting=setting,
            new_value=new_value,
            actor_user=self.request.user,
            description=description,
            request=self.request,
        )
        serializer.instance = updated
        return updated

    @action(detail=False, methods=['post'], url_path='branch-override')
    def branch_override(self, request):
        """
        P2: إنشاء أو تحديث إعداد خاص بفرع/كلية (يتجاوز الإعداد العام لذلك الفرع فقط).
        Body: { key, value, branch_id, description }
        """
        key = request.data.get('key')
        value = request.data.get('value')
        branch_id = request.data.get('branch_id')
        description = request.data.get('description', '')

        if not key or branch_id is None:
            raise ValidationException('يجب تحديد المفتاح والفرع لإنشاء إعداد خاص بالكلية.')

        self._assert_setting_write_permission(request.user, int(branch_id))

        SettingsService.validate_setting_value(key, value)
        setting = SettingsService.get_or_create_branch_setting(
            key=key,
            branch_id=int(branch_id),
            initial_value=value,
            description=description,
        )
        setting = SettingsService.update_setting(
            setting=setting,
            new_value=value,
            actor_user=request.user,
            description=description or setting.description,
            request=request,
        )
        return ResponseHandler.success(
            data=SystemSettingSerializer(setting).data,
            message='تم حفظ الإعداد الخاص بالكلية بنجاح'
        )

class ContactInquiryMVS(GPMSScopedMVS):
    queryset = ContactInquiry.objects.filter(is_deleted=False).select_related('fk_replied_by').order_by('-created_at')
    serializer_class = ContactInquirySerializer

    def get_permissions(self):
        if getattr(self, 'action', None) == 'create':
            return [AllowAny()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if not user or not getattr(user, 'is_authenticated', False):
            return qs.none()

        if GPMSAccessControl.is_privileged_user(user):
            return qs

        if GPMSAccessControl.is_student_user(user):
            student = GPMSAccessControl.get_student_for_user(user)
            q = Q(email__iexact=user.email) if getattr(user, 'email', None) else Q(pk__in=[])
            if student:
                q |= Q(fk_student_id=student.id)
            return qs.filter(q)

        roles = GPMSAccessControl.get_user_roles(user)
        if GPMSRoleChoices.R04_UNIVERSITY_ADMIN in roles:
            allowed_branches = GPMSAccessControl.get_user_branch_ids(user)
            if not allowed_branches:
                return qs.none()
            from OpenSoftCoreV41.common.models.Branch import Organization
            org_names = list(
                Organization.objects.filter(id__in=allowed_branches).values_list('name_ar', flat=True)
            )
            q = (
                Q(
                    fk_student__student_batch__is_current=True,
                    fk_student__student_batch__is_deleted=False,
                    fk_student__student_batch__fk_branch_id__in=allowed_branches,
                )
                | Q(fk_student__fk_user__fk_organization_id__in=allowed_branches)
            )
            for oname in org_names:
                if oname:
                    q |= Q(university__icontains=oname)
            return qs.filter(q).distinct()

        return qs.none()

    def perform_create(self, serializer):
        user = getattr(self.request, 'user', None)
        extra = {}
        if user and getattr(user, 'is_authenticated', False):
            if GPMSAccessControl.is_student_user(user):
                sb = EligibilityService.get_current_student_batch(user)
                if sb and sb.fk_student_id:
                    extra['fk_student_id'] = sb.fk_student_id
                    if not (serializer.validated_data.get('name') or '').strip() and sb.fk_student:
                        extra['name'] = sb.fk_student.full_name_ar or format_user_name(user)
                    if not (serializer.validated_data.get('university') or '').strip():
                        extra['university'] = getattr(sb.fk_branch, 'name_ar', '') or ''
            if not (serializer.validated_data.get('email') or '').strip() and getattr(user, 'email', ''):
                extra['email'] = user.email
            if not (serializer.validated_data.get('name') or '').strip() and 'name' not in extra:
                extra['name'] = format_user_name(user) or user.username

        instance = serializer.save(**extra)
        AuditService.log(
            actor_user=user if (user and getattr(user, 'is_authenticated', False)) else None,
            action='CREATE_CONTACT_INQUIRY',
            entity_type='ContactInquiry',
            entity_id=instance.id,
            new_values={'id': instance.id, 'email': instance.email, 'fk_student_id': instance.fk_student_id},
            request=self.request,
        )
        return instance

    @action(detail=True, methods=['patch', 'post'], url_path='reply')
    def reply(self, request, pk=None):
        GPMSAccessControl.require_roles(
            request.user,
            [
                GPMSRoleChoices.R01_ADMIN,
                GPMSRoleChoices.R02_MINISTRY,
                GPMSRoleChoices.R04_UNIVERSITY_ADMIN,
            ],
            'الرد على استفسارات التواصل محصور بالإدارة المركزية أو إدارة الجامعة.',
        )
        inquiry = self.get_object()
        reply_text = request.data.get('reply', '')
        if not reply_text or not str(reply_text).strip():
            raise ValidationException('يجب كتابة نص الرد على الاستفسار.')

        inquiry.reply = reply_text
        inquiry.replied_by_user_id = request.user.id
        inquiry.fk_replied_by = request.user
        inquiry.replied_at = timezone.now()
        inquiry.status = 'replied'
        inquiry.save()

        AuditService.log(
            actor_user=request.user,
            action='REPLY_CONTACT_INQUIRY',
            entity_type='ContactInquiry',
            entity_id=inquiry.id,
            new_values={'status': 'replied', 'reply': reply_text[:100]},
            reason='الرد على استفسار تواصل',
            request=request,
        )
        return ResponseHandler.success(
            data=ContactInquirySerializer(inquiry).data,
            message='تم إرسال الرد بنجاح'
        )

class AuditLogMVS(GPMSScopedMVS):
    queryset = AuditLog.objects.filter(is_deleted=False).select_related('fk_actor').order_by('-created_at')
    serializer_class = AuditLogSerializer
    branch_lookup_field = 'fk_branch_id'
    branch_allow_null = True
    enable_actions = ['list', 'retrieve', 'filter', 'filter_paginate']

    def get_queryset(self):
        """WF27 / QA-016: دعم البحث والتصفية الخادمية في سجل التدقيق"""
        from django.db.models import Q
        qs = super().get_queryset()
        params = self.request.query_params

        action_cat = (params.get('action_category') or '').strip().upper()
        if action_cat and action_cat != 'ALL':
            cat_map = {
                'CREATE': Q(action__icontains='CREATE') | Q(action__icontains='SUBMIT') | Q(action__icontains='JOIN'),
                'UPDATE': Q(action__icontains='UPDATE') | Q(action__icontains='ASSIGN') | Q(action__icontains='EDIT'),
                'PUBLISH': Q(action__icontains='PUBLISH') | Q(action__icontains='APPROVE') | Q(action__icontains='COMPLETE'),
                'REVIEW': Q(action__icontains='REVIEW') | Q(action__icontains='DECISION'),
                'DELETE': Q(action__icontains='DELETE') | Q(action__icontains='REJECT') | Q(action__icontains='WITHDRAW') | Q(action__icontains='UNPUBLISH'),
            }
            if action_cat in cat_map:
                qs = qs.filter(cat_map[action_cat])

        entity_type = (params.get('entity_type') or '').strip()
        if entity_type:
            qs = qs.filter(entity_type__iexact=entity_type)

        search = (params.get('search') or '').strip()
        if search:
            qs = qs.filter(
                Q(action__icontains=search)
                | Q(entity_type__icontains=search)
                | Q(entity_id__icontains=search)
                | Q(reason__icontains=search)
                | Q(fk_actor__username__icontains=search)
                | Q(fk_actor__first_name__icontains=search)
                | Q(fk_actor__last_name__icontains=search)
            )

        date_from = (params.get('date_from') or '').strip()
        if date_from:
            qs = qs.filter(created_at__date__gte=date_from)
        date_to = (params.get('date_to') or '').strip()
        if date_to:
            qs = qs.filter(created_at__date__lte=date_to)

        return qs

class EcosystemNodeMVS(GPMSScopedMVS):
    queryset = EcosystemNode.objects.filter(is_deleted=False).order_by('order', 'id')
    serializer_class = EcosystemNodeSerializer

