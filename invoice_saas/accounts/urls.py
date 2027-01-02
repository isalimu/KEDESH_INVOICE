from django.urls import path
from .views import GoogleLoginView, MeView, RegisterView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("google/", GoogleLoginView.as_view(), name="auth-google"),
]