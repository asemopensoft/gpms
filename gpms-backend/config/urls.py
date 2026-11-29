"""
GPMS Backend - Main URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

# ═══ Auth User Contexts (للفرونت إند) ═══
from config.standalone_views.auth_contexts import MyContextsView, SwitchContextView, MyOrganizationsView
from config.standalone_views.system_dashboard import MainDashboardView, HeaderView
from gpms.apis.choices import GetChoicesAPIView

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

class SafeSystemNotificationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        from gpms.models import GPMSNotification
        qs = GPMSNotification.objects.filter(
            fk_recipient=request.user,
            is_read=False,
            is_deleted=False,
        ).order_by('-created_at', '-id')[:30]
        items = [
            {
                'id': n.id,
                'title': n.title_ar or n.title_en,
                'title_ar': n.title_ar,
                'title_en': n.title_en,
                'message': n.body_ar or n.body_en,
                'body_ar': n.body_ar,
                'body_en': n.body_en,
                'created_at': n.created_at.isoformat() if n.created_at else None,
                'is_read': n.is_read,
                'action_route': n.action_route,
                'category': n.category,
                'severity': n.severity,
                'entity_type': n.entity_type,
                'entity_id': n.entity_id,
            }
            for n in qs
        ]
        return Response({'success': True, 'data': items, 'unread_count': len(items)})

urlpatterns = [
    path('admin/', admin.site.urls),
    path('chat/system-notifications/', SafeSystemNotificationsView.as_view(), name='safe-system-notifications'),

    # ═══ User Organizations & Contexts ═══
    path('api/v1/portal/organizations/my-organizations/', MyOrganizationsView.as_view(), name='my-organizations'),
    path('auth/user-organizations/my-contexts/', MyContextsView.as_view(), name='my-contexts'),
    path('auth/user-organizations/switch-context/', SwitchContextView.as_view(), name='switch-context'),
    path('user-manager/', include('OpenSoftCoreV41.usermanager.urls')),

    # ═══ Fallback Dashboard & Headers for UMS Frontend ═══
    path('choices/<str:choices>/', GetChoicesAPIView.as_view(), name='choices-api'),
    path('system-management/dashboard/main/', MainDashboardView.as_view(), name='system-dashboard-main'),
    path('common/get-header/', HeaderView.as_view(), name='common-get-header'),

    # ═══ GPMS Core App ═══
    path('gpms/', include('gpms.urls')),

    # ═══ API Documentation ═══
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

# إضافة مسارات OpenSoftCore (Auth, User Management, Screens)
from config.imports.viewmodel_core import urlpatterns_core
urlpatterns += urlpatterns_core

# الملفات الوسائط في بيئة التطوير
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

