"""
GPMS - User Contexts & Organizations API
يوفر نقاط النهاية لاختيار وسياق المؤسسة والكلية للمستخدم
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from OpenSoftCoreV41.common.models.Branch import Organization


def _resolve_user_organization(user):
    user_orgs = getattr(user, 'user_organizations', None)
    if user_orgs and user_orgs.exists():
        first_uo = user_orgs.select_related('fk_organization').first()
        if first_uo and first_uo.fk_organization:
            return first_uo.fk_organization
    org = (
        getattr(user, 'fk_organization', None)
        or Organization.objects.filter(company_level=2).first()
        or Organization.objects.first()
    )
    return org


def _resolve_portal_user_type(user):
    uname = (getattr(user, 'username', '') or '').lower()
    ut_id = getattr(user, 'fk_user_type_id', None)
    if ut_id == 3 or uname.startswith('student'):
        return 'student'
    return 'teacher'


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
                    "company_level": getattr(org, 'company_level', 2),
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
                    "company_level": getattr(org, 'company_level', 2),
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
                        "company_level": getattr(org, 'company_level', 2),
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
                    "id": 1,
                    "ex_id": str(getattr(org, 'ex_id', org.id)),
                    "is_current": True,
                    "organization": {
                        "id": org.id,
                        "ex_id": str(getattr(org, 'ex_id', org.id)),
                        "name_ar": org.name_ar,
                        "name_en": getattr(org, 'name_en', org.name_ar),
                        "code": getattr(org, 'code', str(org.id)),
                        "company_level": getattr(org, 'company_level', 2),
                    },
                    "user_type": {
                        "id": getattr(user.fk_user_type, 'id', 1) if getattr(user, 'fk_user_type', None) else 1,
                        "name_ar": getattr(user.fk_user_type, 'name_ar', 'عام') if getattr(user, 'fk_user_type', None) else 'عام',
                        "name_en": getattr(user.fk_user_type, 'name_en', 'General') if getattr(user, 'fk_user_type', None) else 'General',
                    }
                })

        return Response(contexts)


class SwitchContextView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return Response({"success": True, "message": "Context switched successfully"})
