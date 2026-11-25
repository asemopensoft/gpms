"""
GPMS - User Contexts & Organizations API
يوفر نقاط النهاية لاختيار وتبديل سياق المؤسسة والكلية للمستخدم بشكل حقيقي ومستمر
"""
from django.db import transaction
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from OpenSoftCoreV41.common.models.Branch import Organization
from config.levels import CompanyLevel
from gpms.permissions import GPMSAccessControl


def _resolve_user_organization(user):
    user_orgs = getattr(user, 'user_organizations', None)
    if user_orgs and user_orgs.exists():
        current_uo = user_orgs.select_related('fk_organization').filter(is_current=True).first()
        if current_uo and current_uo.fk_organization:
            return current_uo.fk_organization
        first_uo = user_orgs.select_related('fk_organization').first()
        if first_uo and first_uo.fk_organization:
            return first_uo.fk_organization
    org = (
        getattr(user, 'fk_organization', None)
        or Organization.objects.filter(company_level=CompanyLevel.COLLEGE, is_deleted=False).first()
        or Organization.objects.filter(company_level=CompanyLevel.COMPANY, is_deleted=False).first()
        or Organization.objects.filter(is_deleted=False).first()
    )
    return org


def _resolve_portal_user_type(user):
    """
    QA-012: مطابقة نوع المستخدم حسب تعريفات UMS الرسمية (دون أي مطابقة نصية لاسم المستخدم):
    1=public, 2=student, 3=employee, 4=guardian, 5=teacher.
    """
    ut_obj = getattr(user, 'fk_user_type', None)
    ut_name = (getattr(ut_obj, 'name_en', '') or '').strip().lower()
    ut_id = getattr(user, 'fk_user_type_id', None)

    if ut_name in ('student', 'employee', 'teacher', 'guardian', 'public'):
        return ut_name

    id_map = {
        1: 'public',
        2: 'student',
        3: 'employee',
        4: 'guardian',
        5: 'teacher',
    }
    if ut_id in id_map:
        return id_map[ut_id]

    if GPMSAccessControl.is_student_user(user):
        return 'student'
    return 'employee'


class MyOrganizationsView(APIView):
    """
    Endpoint: GET /api/v1/portal/organizations/my-organizations/
    Used by gpms-frontend/src/plugins/Institution-plugin.js and SelectOrganization.vue
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        orgs_payload = []

        user_orgs = getattr(user, 'user_organizations', None)
        if user_orgs and user_orgs.exists():
            for uo in user_orgs.select_related('fk_organization').all():
                org = uo.fk_organization
                if not org:
                    continue
                orgs_payload.append({
                    "id": org.id,
                    "fk_organization": org.id,
                    "ex_id": str(getattr(org, 'ex_id', org.id)),
                    "name": org.name_ar,
                    "name_ar": org.name_ar,
                    "name_en": getattr(org, 'name_en', org.name_ar) or org.name_ar,
                    "fk_organization_name_ar": org.name_ar,
                    "fk_organization__name_en": getattr(org, 'name_en', org.name_ar) or org.name_ar,
                    "code": getattr(org, 'code', str(org.id)),
                    "company_level": getattr(org, 'company_level', CompanyLevel.COLLEGE),
                    "is_current": bool(getattr(uo, 'is_current', False)),
                    "system_type": "university",
                    "system_type_display": "النظام الجامعي",
                })
        else:
            org = _resolve_user_organization(user)
            if org:
                orgs_payload.append({
                    "id": org.id,
                    "fk_organization": org.id,
                    "ex_id": str(getattr(org, 'ex_id', org.id)),
                    "name": org.name_ar,
                    "name_ar": org.name_ar,
                    "name_en": getattr(org, 'name_en', org.name_ar) or org.name_ar,
                    "fk_organization_name_ar": org.name_ar,
                    "fk_organization__name_en": getattr(org, 'name_en', org.name_ar) or org.name_ar,
                    "code": getattr(org, 'code', str(org.id)),
                    "company_level": getattr(org, 'company_level', CompanyLevel.COLLEGE),
                    "is_current": True,
                    "system_type": "university",
                    "system_type_display": "النظام الجامعي",
                })

        return Response({
            "success": True,
            "data": {
                "user_type": _resolve_portal_user_type(user),
                "organizations": orgs_payload,
            }
        })


class MyContextsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        contexts = []

        user_orgs = getattr(user, 'user_organizations', None)
        if user_orgs and user_orgs.exists():
            for uo in user_orgs.select_related('fk_organization').all():
                org = uo.fk_organization
                if not org:
                    continue
                contexts.append({
                    "id": uo.id,
                    "ex_id": str(getattr(uo, 'ex_id', uo.id)),
                    "is_current": bool(uo.is_current),
                    "organization": {
                        "id": org.id,
                        "ex_id": str(getattr(org, 'ex_id', org.id)),
                        "name_ar": org.name_ar,
                        "name_en": getattr(org, 'name_en', org.name_ar),
                        "code": getattr(org, 'code', str(org.id)),
                        "company_level": getattr(org, 'company_level', CompanyLevel.COLLEGE),
                    },
                    "user_type": {
                        "id": getattr(user.fk_user_type, 'id', 1) if getattr(user, 'fk_user_type', None) else 1,
                        "name_ar": getattr(user.fk_user_type, 'name_ar', 'عام') if getattr(user, 'fk_user_type', None) else 'عام',
                        "name_en": getattr(user.fk_user_type, 'name_en', 'General') if getattr(user, 'fk_user_type', None) else 'General',
                    }
                })
        else:
            org = _resolve_user_organization(user)
            if org:
                contexts.append({
                    "id": org.id,
                    "ex_id": str(getattr(org, 'ex_id', org.id)),
                    "is_current": True,
                    "organization": {
                        "id": org.id,
                        "ex_id": str(getattr(org, 'ex_id', org.id)),
                        "name_ar": org.name_ar,
                        "name_en": getattr(org, 'name_en', org.name_ar),
                        "code": getattr(org, 'code', str(org.id)),
                        "company_level": getattr(org, 'company_level', CompanyLevel.COLLEGE),
                    },
                    "user_type": {
                        "id": getattr(user.fk_user_type, 'id', 1) if getattr(user, 'fk_user_type', None) else 1,
                        "name_ar": getattr(user.fk_user_type, 'name_ar', 'عام') if getattr(user, 'fk_user_type', None) else 'عام',
                        "name_en": getattr(user.fk_user_type, 'name_en', 'General') if getattr(user, 'fk_user_type', None) else 'General',
                    }
                })

        return Response(contexts)


class SwitchContextView(APIView):
    """تبديل سياق المؤسسة النشط مع حفظ is_current فعلياً في user_organizations."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        raw_context_id = request.data.get('context_id') or request.data.get('id')
        raw_org_id = request.data.get('organization_id') or request.data.get('fk_organization')

        if raw_context_id is None and raw_org_id is None:
            return Response(
                {"success": False, "message": "يجب تحديد معرف السياق أو المؤسسة المطلوب التبديل إليها."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user_orgs = getattr(user, 'user_organizations', None)
        if user_orgs is not None and user_orgs.exists():
            target = None
            if raw_context_id is not None:
                try:
                    target = user_orgs.select_related('fk_organization').filter(pk=int(raw_context_id)).first()
                except (TypeError, ValueError):
                    target = None
            if target is None and raw_org_id is not None:
                try:
                    target = user_orgs.select_related('fk_organization').filter(fk_organization_id=int(raw_org_id)).first()
                except (TypeError, ValueError):
                    target = None
            if target is None and raw_context_id is not None:
                try:
                    target = user_orgs.select_related('fk_organization').filter(fk_organization_id=int(raw_context_id)).first()
                except (TypeError, ValueError):
                    target = None

            if not target or not target.fk_organization:
                return Response(
                    {"success": False, "message": "السياق أو المؤسسة المطلوبة غير متاحة لهذا المستخدم."},
                    status=status.HTTP_403_FORBIDDEN,
                )

            with transaction.atomic():
                user_orgs.update(is_current=False)
                target.is_current = True
                target.save(update_fields=['is_current'])
                if user.fk_organization_id != target.fk_organization_id:
                    user.fk_organization_id = target.fk_organization_id
                    user.save(update_fields=['fk_organization'])

            return Response({
                "success": True,
                "message": "تم تبديل السياق المؤسسي بنجاح",
                "data": {
                    "context_id": target.id,
                    "organization_id": target.fk_organization_id,
                    "organization_name_ar": target.fk_organization.name_ar,
                    "is_current": True,
                },
            })

        # في حال عدم وجود سجلات في user_organizations: التحقق من النطاق المسموح به للمستخدم
        candidate_org_id = raw_org_id if raw_org_id is not None else raw_context_id
        try:
            org_id = int(candidate_org_id)
        except (TypeError, ValueError):
            return Response(
                {"success": False, "message": "معرف المؤسسة غير صالح."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        org = Organization.objects.filter(id=org_id, is_deleted=False).first()
        if not org:
            return Response(
                {"success": False, "message": "المؤسسة المحددة غير موجودة."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if not GPMSAccessControl.is_central_actor(user):
            allowed_branches = GPMSAccessControl.get_user_branch_ids(user)
            if org.id not in allowed_branches:
                return Response(
                    {"success": False, "message": "لا تملك صلاحية التبديل إلى هذه المؤسسة."},
                    status=status.HTTP_403_FORBIDDEN,
                )

        if user.fk_organization_id != org.id:
            user.fk_organization_id = org.id
            user.save(update_fields=['fk_organization'])

        return Response({
            "success": True,
            "message": "تم تبديل السياق المؤسسي بنجاح",
            "data": {
                "organization_id": org.id,
                "organization_name_ar": org.name_ar,
                "is_current": True,
            },
        })
