import uuid
from django.conf import settings
from django.contrib.auth import get_user_model
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import RegisterSerializer, UserProfileSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "user": UserProfileSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            },
            status=201,
        )


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserProfileSerializer(request.user).data)

    def patch(self, request):
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class GoogleLoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        token = (request.data.get("credential") or "").strip()
        if not token:
            return Response(
                {"detail": "Google credential token inahitajika."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        client_id = (getattr(settings, "GOOGLE_CLIENT_ID", "") or "").strip()
        if not client_id:
            return Response(
                {"detail": "GOOGLE_CLIENT_ID haijawekwa kwenye server."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        try:
            idinfo = id_token.verify_oauth2_token(
                token,
                google_requests.Request(),
                client_id,
            )
            email = (idinfo.get("email") or "").lower().strip()
            if not email:
                return Response(
                    {"detail": "Akaunti ya Google haina email."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if idinfo.get("email_verified") is False:
                return Response(
                    {"detail": "Email ya Google haijathibitishwa."},
                    status=status.HTTP_401_UNAUTHORIZED,
                )
        except Exception as exc:
            return Response(
                {"detail": f"Google token si sahihi au imeisha muda: {exc}"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        full_name = (idinfo.get("name") or "").strip()
        given_name = (idinfo.get("given_name") or full_name.split(" ")[0] or email.split("@")[0]).strip()
        family_name = (idinfo.get("family_name") or "").strip()

        user = User.objects.filter(email__iexact=email).first()
        if not user:
            base_username = (email.split("@")[0] or "user")[:30]
            username = base_username
            if User.objects.filter(username=username).exists():
                username = f"{base_username[:20]}_{uuid.uuid4().hex[:6]}"
            user = User.objects.create_user(
                username=username,
                email=email,
                first_name=given_name[:30],
                last_name=family_name[:30],
            )
        else:
            updated_fields = []
            if given_name and not user.first_name:
                user.first_name = given_name[:30]
                updated_fields.append("first_name")
            if family_name and not user.last_name:
                user.last_name = family_name[:30]
                updated_fields.append("last_name")
            if updated_fields:
                user.save(update_fields=updated_fields)

        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "user": UserProfileSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "email": user.email,
                "name": full_name or user.first_name or user.username,
            },
            status=status.HTTP_200_OK,
        )