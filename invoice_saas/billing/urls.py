from django.urls import path
from .views import AzamPayWebhookView, InitiateAzamPayView, SubscriptionStatusView

urlpatterns = [
    path("status/", SubscriptionStatusView.as_view(), name="billing-status"),
    path("checkout/", InitiateAzamPayView.as_view(), name="billing-checkout"),
    path("azampay/initiate/", InitiateAzamPayView.as_view(), name="azampay-initiate"),
    path("azampay/webhook/", AzamPayWebhookView.as_view(), name="azampay-webhook"),
]