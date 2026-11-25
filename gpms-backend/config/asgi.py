"""config/asgi.py"""
import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# تهيئة تطبيق Django ASGI أولاً لضمان جاهزية التطبيقات والموديلات قبل استيراد مسارات WebSocket من Core
django_asgi_app = get_asgi_application()

from OpenSoftCoreV41.advanced_chat.routing import websocket_urlpatterns

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AuthMiddlewareStack(
        URLRouter(websocket_urlpatterns)
    ),
})

