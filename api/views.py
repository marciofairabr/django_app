from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken


class LoginView(APIView):
    permission_classes = []

    def post(self, request):

        user = authenticate(
            username=request.data.get("username"),
            password=request.data.get("password")
        )

        if user is None:
            return Response(
                {"error": "invalid credentials"},
                status=401
            )

        refresh = RefreshToken.for_user(user)

        return Response({
            "user": user.username,
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        })