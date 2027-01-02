from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


def api_root(request):
    return JsonResponse({
        "service": "invoice_saas API",
        "status": "running",
        "endpoints": {
            "admin": "/admin/",
            "register": "/api/auth/register/",
            "login": "/api/auth/login/",
            "refresh": "/api/auth/refresh/",
            "me": "/api/auth/me/",
            "google_login": "/api/auth/google/",
            "company": "/api/invoices/company/",
            "clients": "/api/invoices/clients/",
            "invoices": "/api/invoices/",
            "invoice_signature": "/api/invoices/<id>/signature/",
            "invoice_pdf": "/api/invoices/<id>/pdf/",
            "billing_status": "/api/billing/status/",
            "billing_checkout": "/api/billing/checkout/",
            "azampay_initiate": "/api/billing/azampay/initiate/",
            "azampay_webhook": "/api/billing/azampay/webhook/",
        },
    })


urlpatterns = [
    path("", api_root, name="api-root"),
    path("admin/", admin.site.urls),
    path("api/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/auth/", include("accounts.urls")),
    path("api/billing/", include("billing.urls")),
    path("api/invoices/", include("invoices.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)