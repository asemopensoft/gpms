"""
gpms/apis/base.py
الكلاس الأساسي الموحد لجميع ViewSets في نظام GPMS (GPMSScopedMVS)
يوفر:
1. التحقق من الصلاحيات عبر CorePermission (نفس آلية جميع أنظمة الشركة).
2. عزل النطاق المؤسسي والأكاديمي (University / Branch Scope Isolation - BR33, BR34).
3. التوثيق التلقائي للعمليات في AuditLog عبر AuditService (BR35).
"""
from django.db import transaction
from django.db.models import Q
from django.http import Http404
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from config.imports.viewmodel_core import AllMVS
from OpenSoftCoreV41.usermanager.permissions import CorePermission
from OpenSoftCoreV41.utils.helpers.exceptions import (
    handle_exceptions,
    PermissionDeniedException,
    ResourceNotFoundException,
    ValidationException,
    ErrorMessages,
)
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from gpms.choices import GPMSRoleChoices
from gpms.services import AuditService


class GPMSScopedMVS(AllMVS):
    """ViewSet أساسي موحد لنظام GPMS — يستخدم CorePermission تماماً مثل بقية الأنظمة"""

    # حقل الفرع/الجامعة في الموديل لعزل البيانات تلقائياً لغير المركزيين
    branch_lookup_field = None  # مثال: 'fk_branch_id' أو 'fk_team__fk_branch_id'
    # عند التفعيل، تبقى السجلات العامة (branch=None) مرئية بجانب سجلات فرع المستخدم
    branch_allow_null = False
    # الأدوار المسموح لها بالاستعادة والاستيراد والعمليات الجماعية
    restore_allowed_roles = [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY]
    bulk_mutation_roles = [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY]

    def get_permissions(self):
        """
        يستخدم CorePermission كما هو في UMS والبوابة:
        - يحترم سياسات @action الصريحة مثل AllowAny للنقاط العامة دون إلحاق CorePermission.
        - يفرض IsAuthenticated القياسية من DRF قبل CorePermission للنقاط المحمية
          (مثل GPMSDashboardAPIView) لإرجاع 401 للزائر غير المصادق عليه بدلاً من 500 في CorePermission.
        """
        base_perms = super().get_permissions()
        if any(isinstance(p, AllowAny) for p in base_perms):
            return base_perms

        perms = []
        if not any(isinstance(p, IsAuthenticated) for p in base_perms):
            perms.append(IsAuthenticated())
        perms.extend(base_perms)
        if not any(isinstance(p, CorePermission) for p in perms):
            perms.append(CorePermission())
        return perms

    def _has_core_process_screen_permission(self, request, core_perm: CorePermission) -> bool:
        """
        دعم شاشات العمليات الفرعية (screen_type=2 / PROCESS) المسجلة في OpenSoftCoreV41
        والمستبعدة من UserTypeScreens (تجنباً لظهورها كروابط جانبية)، بالتحقق حصراً
        من جداول Core نفسها باستخدام دوال CorePermission:
        1. امتلاك مجموعة المستخدم النشطة صلاحية العملية في GroupScreenPermission.
        2. اجتياز المستخدم فحص النطاق المؤسسي ونوع المستخدم على إحدى الشاشات الأب المرتبطة
           في RelatedScreenPermission عبر CorePermission._check_organization_level().
        """
        user = getattr(request, 'user', None)
        if not user or not getattr(user, 'is_authenticated', False):
            return False

        from OpenSoftCoreV41.screens.models.screen import Screen, RelatedScreenPermission

        view_name = self.__class__.__name__
        screen = Screen.objects.filter(view=view_name, is_deleted=False).first()
        if not screen or getattr(screen, 'screen_type', None) != 2:
            return False

        operation = core_perm._get_required_operation(self, request.method)
        if not operation:
            return False

        if not core_perm._has_screen_permission(user, screen, operation):
            return False

        parent_screen_ids = list(
            RelatedScreenPermission.objects.filter(
                fk_related_permission__fk_screen=screen
            ).values_list('fk_screen_permission__fk_screen_id', flat=True).distinct()
        )
        if not parent_screen_ids:
            return False

        parent_screens = Screen.objects.filter(id__in=parent_screen_ids, is_deleted=False)
        return any(core_perm._check_organization_level(user, parent) for parent in parent_screens)

    def check_permissions(self, request):
        for permission in self.get_permissions():
            if not permission.has_permission(request, self):
                if isinstance(permission, CorePermission) and self._has_core_process_screen_permission(request, permission):
                    continue
                self.permission_denied(
                    request,
                    message=getattr(permission, 'message', None),
                    code=getattr(permission, 'code', None),
                )

    def get_serializer(self, *args, **kwargs):
        """
        ضمان تمرير request داخل serializer.context في جميع إجراءات GPMS،
        وتفعيل list_serializer_class تلقائياً في إجراء list (QA-003).
        """
        ctx = dict(kwargs.get('context') or {})
        ctx.setdefault('request', getattr(self, 'request', None))
        ctx.setdefault('view', self)
        ctx.setdefault('format', getattr(self, 'format_kwarg', None))
        kwargs['context'] = ctx

        if getattr(self, 'action', None) == 'list' and getattr(self, 'list_serializer_class', None):
            return self.list_serializer_class(*args, **kwargs)

        return super().get_serializer(*args, **kwargs)

    @staticmethod
    def _get_explicit_header_org_id(request, user=None):
        """
        دعم ترويسات المؤسسة الثلاث المعتمدة عبر منظومة OpenSoft:
        - X-Organization-Id (معرّف رقمي مباشر Organization.id)
        - X-Organization-ExId (UUID من بوابة الطلاب portal_system_frontend / gpms-frontend)
        - X-Organization-User-Id (UUID من نظام الجامعة ums_system_frontend)
        """
        if request is None:
            return None

        raw_id = request.headers.get('X-Organization-Id') or request.META.get('HTTP_X_ORGANIZATION_ID')
        if raw_id:
            try:
                return int(raw_id)
            except (TypeError, ValueError):
                pass

        raw_ex_id = (
            request.headers.get('X-Organization-ExId')
            or request.META.get('HTTP_X_ORGANIZATION_EXID')
            or request.headers.get('X-Organization-User-Id')
            or request.META.get('HTTP_X_ORGANIZATION_USER_ID')
        )
        if raw_ex_id:
            raw_str = str(raw_ex_id).strip()
            # 1. مطابقة مع UserOrganization للمستخدم إن وجد (سياق البوابة / UMS)
            user_orgs = getattr(user, 'user_organizations', None) if user else None
            if user_orgs is not None:
                try:
                    uo_model = user_orgs.model
                    if raw_str.isdigit():
                        # قد يرسل UMS معرّف سجل UserOrganization الرقمي عبر X-Organization-User-Id
                        uo = user_orgs.filter(id=int(raw_str), is_deleted=False).values_list('fk_organization_id', flat=True).first()
                        if uo:
                            return int(uo)
                    elif hasattr(uo_model, 'ex_id'):
                        uo = user_orgs.filter(ex_id=raw_str, is_deleted=False).values_list('fk_organization_id', flat=True).first()
                        if uo:
                            return int(uo)
                except Exception:
                    pass
            if raw_str.isdigit():
                return int(raw_str)
            # 2. مطابقة مع Organization.ex_id مباشرة (معزولة عن أي خطأ في UserOrganization)
            try:
                from OpenSoftCoreV41.common.models.Branch import Organization
                org_pk = Organization.objects.filter(
                    ex_id=raw_str,
                    is_deleted=False,
                ).values_list('id', flat=True).first()
                if org_pk:
                    return int(org_pk)
            except Exception:
                return None
        return None

    @staticmethod
    def _expand_org_with_children(org_id: int):
        """إرجاع معرف المؤسسة مع جميع الكليات والفروع التابعة لها للأسفل عبر الشجرة بالكامل (BFS — بدون أي تسريب للأعلى)."""
        scoped = [int(org_id)]
        visited = {int(org_id)}
        try:
            from OpenSoftCoreV41.common.models.Branch import Organization
            frontier = [int(org_id)]
            while frontier:
                children = list(
                    Organization.objects.filter(
                        fk_parent_organization_id__in=frontier,
                        is_deleted=False,
                    ).values_list('id', flat=True)
                )
                next_frontier = []
                for cid in children:
                    cid_int = int(cid)
                    if cid_int not in visited:
                        visited.add(cid_int)
                        scoped.append(cid_int)
                        next_frontier.append(cid_int)
                frontier = next_frontier
        except Exception:
            pass
        return scoped

    @classmethod
    def _resolve_active_org_id(cls, request, user):
        """تحديد المؤسسة/الفرع النشط مع احترام ترويسة X-Organization-Id ضمن نطاق المستخدم فقط."""
        user_org_id = getattr(user, 'fk_organization_id', None)
        header_org = cls._get_explicit_header_org_id(request, user=user)

        if header_org:
            if getattr(user, 'is_superuser', False) or header_org == user_org_id:
                return header_org
            try:
                from gpms.permissions import GPMSAccessControl
                if GPMSAccessControl.is_central_actor(user):
                    return header_org
                if header_org in GPMSAccessControl.get_user_branch_ids(user):
                    return header_org
            except Exception:
                pass
        return user_org_id

    def get_object(self):
        try:
            return super().get_object()
        except Http404:
            raise ResourceNotFoundException(resource_name='السجل المطلوب')

    def get_queryset(self):
        qs = super().get_queryset()
        request = getattr(self, 'request', None)
        user = getattr(request, 'user', None)
        # Fail-Closed: أي مستخدم غير مصادق عليه يحصل على queryset فارغ
        if not user or not getattr(user, 'is_authenticated', False):
            return qs.none()

        from gpms.permissions import GPMSAccessControl
        is_central = getattr(user, 'is_superuser', False) or GPMSAccessControl.is_central_actor(user)

        if self.branch_lookup_field:
            if is_central:
                header_org = self._get_explicit_header_org_id(request)
                if header_org is None:
                    return qs
                scoped_ids = self._expand_org_with_children(header_org)
            else:
                org_id = self._resolve_active_org_id(request, user)
                # Fail-Closed: مستخدم غير مركزي بدون فرع لا يرى جميع الفروع
                if org_id is None:
                    return qs.none()
                scoped_ids = self._expand_org_with_children(org_id)

            if self.branch_allow_null:
                qs = qs.filter(
                    Q(**{f"{self.branch_lookup_field}__in": scoped_ids})
                    | Q(**{f"{self.branch_lookup_field}__isnull": True})
                )
            else:
                qs = qs.filter(**{f"{self.branch_lookup_field}__in": scoped_ids})
        return qs

    def _require_bulk_permission_if_list(self, request):
        if isinstance(getattr(request, 'data', None), list):
            from gpms.permissions import GPMSAccessControl
            GPMSAccessControl.require_roles(
                request.user,
                self.bulk_mutation_roles,
                'العمليات الجماعية محصورة بالإدارة المركزية فقط.',
            )

    @handle_exceptions
    @transaction.atomic
    def create(self, request, *args, **kwargs):
        self._require_bulk_permission_if_list(request)
        return super().create(request, *args, **kwargs)

    @handle_exceptions
    @transaction.atomic
    def update(self, request, *args, **kwargs):
        self._require_bulk_permission_if_list(request)
        return super().update(request, *args, **kwargs)

    @handle_exceptions
    @transaction.atomic
    def partial_update(self, request, *args, **kwargs):
        self._require_bulk_permission_if_list(request)
        return super().partial_update(request, *args, **kwargs)

    @handle_exceptions
    @transaction.atomic
    def bulk_add_update(self, request, *args, **kwargs):
        """حماية صريحة لأي عملية إضافة/تعديل جماعية — محصورة بالإدارة المركزية فقط."""
        from gpms.permissions import GPMSAccessControl
        GPMSAccessControl.require_roles(
            request.user,
            self.bulk_mutation_roles,
            'العمليات الجماعية محصورة بالإدارة المركزية فقط.',
        )
        if hasattr(super(), 'bulk_add_update'):
            return super().bulk_add_update(request, *args, **kwargs)
        raise PermissionDeniedException(message=str(ErrorMessages.OPERATION_NOT_ALLOWED))

    def perform_create(self, serializer):
        instance = serializer.save()
        if isinstance(instance, list):
            for item in instance:
                AuditService.log(
                    actor_user=self.request.user,
                    action='CREATE',
                    entity_type=item.__class__.__name__,
                    entity_id=item.pk,
                    new_values={'id': item.pk, 'str': str(item)[:120]},
                    request=self.request,
                )
            return instance
        AuditService.log(
            actor_user=self.request.user,
            action='CREATE',
            entity_type=instance.__class__.__name__,
            entity_id=instance.pk,
            new_values={'id': instance.pk, 'str': str(instance)[:120]},
            request=self.request,
        )
        return instance

    def perform_update(self, serializer):
        instance = serializer.save()
        AuditService.log(
            actor_user=self.request.user,
            action='UPDATE',
            entity_type=instance.__class__.__name__,
            entity_id=instance.pk,
            new_values={'id': instance.pk, 'str': str(instance)[:120]},
            request=self.request,
        )
        return instance

    def validate_destroy(self, instance):
        """نقطة تحقق خاصة بقواعد أعمال GPMS قبل تنفيذ أي حذف فردي أو جماعي."""
        return None

    def validate_restore(self, instance):
        """نقطة تحقق خاصة بقواعد أعمال GPMS قبل استعادة أي سجل محذوف ناعماً."""
        return None

    def _extract_ids_from_request(self, request, *args, **kwargs):
        lookup_kwarg = self.lookup_url_kwarg or self.lookup_field
        if lookup_kwarg in kwargs and kwargs.get(lookup_kwarg) is not None:
            return [kwargs.get(lookup_kwarg)], True

        data = getattr(request, 'data', None)
        ids = []
        if isinstance(data, list):
            ids = data
        elif isinstance(data, dict):
            raw = data.get('ids') or data.get('id') or data.get('pks')
            if isinstance(raw, list):
                ids = raw
            elif raw is not None:
                ids = [raw]
        elif isinstance(data, int):
            ids = [data]
        return ids, False

    def _resolve_targets_for_deletion(self, request, *args, include_deleted: bool = False, **kwargs):
        ids, is_single = self._extract_ids_from_request(request, *args, **kwargs)
        if is_single and not include_deleted:
            return [self.get_object()]

        if not ids:
            raise ValidationException('يجب تحديد معرف سجل واحد على الأقل للحذف.')

        if include_deleted:
            model = self.queryset.model
            all_objs_fn = getattr(model.objects, 'all_objects', None)
            base_qs = all_objs_fn() if callable(all_objs_fn) else model._base_manager.all()
            user = getattr(request, 'user', None)
            from gpms.permissions import GPMSAccessControl
            is_central = getattr(user, 'is_superuser', False) or GPMSAccessControl.is_central_actor(user)
            if not is_central and self.branch_lookup_field:
                org_id = self._resolve_active_org_id(request, user)
                if org_id is None:
                    base_qs = base_qs.none()
                else:
                    scoped_ids = self._expand_org_with_children(org_id)
                    if self.branch_allow_null:
                        base_qs = base_qs.filter(
                            Q(**{f"{self.branch_lookup_field}__in": scoped_ids})
                            | Q(**{f"{self.branch_lookup_field}__isnull": True})
                        )
                    else:
                        base_qs = base_qs.filter(**{f"{self.branch_lookup_field}__in": scoped_ids})
            targets = list(base_qs.filter(pk__in=ids))
        else:
            targets = list(self.get_queryset().filter(pk__in=ids))

        if not targets:
            raise ValidationException('لم يتم العثور على السجلات المطلوبة ضمن النطاق المصرح به.')
        return targets

    @handle_exceptions
    def destroy(self, request, *args, **kwargs):
        """
        QA-006: تجاوز محلي لـ GPMS يضمن:
        1. جلب السجلات حصراً عبر get_queryset() (حماية عزل النطاق).
        2. تشغيل validate_destroy() قبل أي حذف فردي أو جماعي (حماية BR30/BR03).
        3. تنفيذ perform_destroy() وتوثيق عملية DELETE في AuditLog.
        """
        if 'destroy' not in getattr(self, 'enable_actions', []):
            raise PermissionDeniedException(message=str(ErrorMessages.OPERATION_NOT_ALLOWED))

        targets = self._resolve_targets_for_deletion(request, *args, **kwargs)
        deleted_info = []
        with transaction.atomic():
            for instance in targets:
                self.validate_destroy(instance)
            for instance in targets:
                pk = instance.pk
                label = str(instance)[:120]
                self.perform_destroy(instance)
                deleted_info.append({'id': pk, 'name': label})

        payload = (
            {'deleted_object': deleted_info[0]}
            if len(deleted_info) == 1
            else {'deleted_objects': deleted_info, 'count': len(deleted_info)}
        )
        return ResponseHandler.success(data=payload, message='تم الحذف بنجاح')

    @handle_exceptions
    @action(detail=False, methods=['delete'], url_path='force-delete', url_name='force_delete')
    def force_delete(self, request, *args, **kwargs):
        """تطبيق فحص الأدوار المركزية و validate_destroy داخل transaction.atomic() مع AuditLog."""
        if 'force_delete' not in getattr(self, 'enable_actions', []):
            raise PermissionDeniedException(message=str(ErrorMessages.OPERATION_NOT_ALLOWED))

        from gpms.permissions import GPMSAccessControl
        GPMSAccessControl.require_roles(
            request.user,
            [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY],
            'الحذف النهائي محصور بالإدارة المركزية فقط.',
        )

        targets = self._resolve_targets_for_deletion(request, *args, include_deleted=True, **kwargs)
        deleted_info = []
        with transaction.atomic():
            for instance in targets:
                self.validate_destroy(instance)
            for instance in targets:
                pk = instance.pk
                ename = instance.__class__.__name__
                label = str(instance)[:120]
                if hasattr(instance, 'hard_delete'):
                    instance.hard_delete()
                else:
                    super(instance.__class__, instance).delete() if hasattr(instance, 'is_deleted') and hasattr(super(instance.__class__, instance), 'delete') else instance.delete()
                AuditService.log(
                    actor_user=request.user,
                    action='FORCE_DELETE',
                    entity_type=ename,
                    entity_id=pk,
                    reason='حذف نهائي للسجل من قبل الإدارة المركزية',
                    request=request,
                )
                deleted_info.append({'id': pk, 'name': label})

        return ResponseHandler.success(
            data={'deleted_objects': deleted_info, 'count': len(deleted_info)},
            message='تم الحذف النهائي بنجاح',
        )

    @handle_exceptions
    @action(detail=False, methods=['patch'], url_path='restore', url_name='restore')
    def restore(self, request, *args, **kwargs):
        """استعادة السجلات المحذوفة ناعماً بعد التحقق من الصلاحيات وقواعد أعمال GPMS."""
        if 'restore' not in getattr(self, 'enable_actions', []):
            raise PermissionDeniedException(message=str(ErrorMessages.OPERATION_NOT_ALLOWED))

        from gpms.permissions import GPMSAccessControl
        GPMSAccessControl.require_roles(
            request.user,
            self.restore_allowed_roles,
            'استعادة السجلات المحذوفة غير مصرح بها لهذا الدور.',
        )

        ids, _ = self._extract_ids_from_request(request, *args, **kwargs)
        if not ids:
            raise ValidationException('يجب تحديد معرف سجل واحد على الأقل للاستعادة.')

        targets = [
            inst for inst in self._resolve_targets_for_deletion(request, *args, include_deleted=True, **kwargs)
            if getattr(inst, 'is_deleted', False)
        ]
        if not targets:
            raise ValidationException('لم يتم العثور على سجلات محذوفة ضمن النطاق المصرح به.')

        restored_info = []
        with transaction.atomic():
            for instance in targets:
                self.validate_restore(instance)
            for instance in targets:
                instance.is_deleted = False
                instance.save(update_fields=['is_deleted'])
                AuditService.log(
                    actor_user=request.user,
                    action='RESTORE',
                    entity_type=instance.__class__.__name__,
                    entity_id=instance.pk,
                    new_values={'id': instance.pk, 'is_deleted': False},
                    reason='استعادة سجل محذوف ناعماً',
                    request=request,
                )
                restored_info.append({'id': instance.pk, 'name': str(instance)[:120]})

        return ResponseHandler.success(
            data={'restored_objects': restored_info, 'count': len(restored_info)},
            message='تمت الاستعادة بنجاح',
        )

    @handle_exceptions
    @action(detail=False, methods=['post'], url_path='import-data', url_name='import-data')
    @transaction.atomic
    def import_data(self, request, *args, **kwargs):
        """حماية استيراد البيانات الجماعي — محصور بالإدارة المركزية فقط مع AuditLog."""
        if 'import_data' not in getattr(self, 'enable_actions', []):
            raise PermissionDeniedException(message=str(ErrorMessages.OPERATION_NOT_ALLOWED))

        from gpms.permissions import GPMSAccessControl
        GPMSAccessControl.require_roles(
            request.user,
            [GPMSRoleChoices.R01_ADMIN, GPMSRoleChoices.R02_MINISTRY],
            'استيراد البيانات الجماعي محصور بالإدارة المركزية فقط.',
        )
        response = super().import_data(request, *args, **kwargs)
        AuditService.log(
            actor_user=request.user,
            action='IMPORT_DATA',
            entity_type=self.queryset.model.__name__ if getattr(self, 'queryset', None) is not None else self.__class__.__name__,
            entity_id='bulk',
            reason='استيراد بيانات جماعي',
            request=request,
        )
        return response

    def perform_destroy(self, instance):
        pk = instance.pk
        ename = instance.__class__.__name__
        if hasattr(instance, 'is_deleted'):
            instance.is_deleted = True
            instance.save(update_fields=['is_deleted'])
        else:
            instance.delete()
        AuditService.log(
            actor_user=self.request.user,
            action='DELETE',
            entity_type=ename,
            entity_id=pk,
            reason='حذف ناعم للسجل',
            request=self.request,
        )
