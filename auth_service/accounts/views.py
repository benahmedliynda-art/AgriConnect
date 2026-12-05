
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from .serializers import RegisterSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import CustomTokenObtainPairSerializer


# Register API
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


# Profile API
class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            'id': request.user.id,
            'username': request.user.username,
            'email': request.user.email,
            'role': request.user.role
        })


# Logout API
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response(
                {"error": "Refresh token is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()

            return Response(
                {"message": "Logout successful"},
                status=status.HTTP_200_OK
            )

        except TokenError:
            return Response(
                {"error": "Invalid or expired refresh token"},
                status=status.HTTP_400_BAD_REQUEST
            )
from .permissions import IsFarmer, IsEngineer


class FarmerOnlyView(APIView):
    permission_classes = [IsAuthenticated, IsFarmer]

    def get(self, request):
        return Response({
            "message": "Welcome Farmer!",
            "role": request.user.role
        })


class EngineerOnlyView(APIView):
    permission_classes = [IsAuthenticated, IsEngineer]

    def get(self, request):
        return Response({
            "message": "Welcome Engineer!",
            "role": request.user.role
        })
class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer   

from django.shortcuts import get_object_or_404
from .models import User



import os
from django.http import JsonResponse
from django.views import View
from django.shortcuts import get_object_or_404
from .models import User


class EngineerVerificationView(View):
    def get(self, request, user_id):
        expected_token = os.environ.get('INTERNAL_SERVICE_TOKEN')
        received_token = request.headers.get('X-Internal-Service-Token')

        if not expected_token or received_token != expected_token:
            return JsonResponse(
                {'error': 'Unauthorized service'},
                status=401
            )

        user = get_object_or_404(
            User,
            id=user_id,
            role='engineer'
        )

        return JsonResponse({
            'id': user.id,
            'username': user.username,
            'role': user.role,
            'is_engineer': True
        })
