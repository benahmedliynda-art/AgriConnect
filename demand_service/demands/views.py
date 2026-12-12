
import os
import requests

from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError, APIException

from .models import Demand
from .serializers import DemandSerializer


class InternalVerifyDemandView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, demand_id):
        expected_token = os.environ.get("INTERNAL_SERVICE_TOKEN")
        received_token = request.headers.get("X-Internal-Service-Token")

        if not expected_token or received_token != expected_token:
            return Response(
                {"detail": "Invalid internal service token."},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            demand = Demand.objects.get(id=demand_id)
        except Demand.DoesNotExist:
            return Response(
                {"detail": "Demand not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response({
            "id": demand.id,
            "farmer_id": demand.farmer_id,
            "engineer_id": demand.engineer_id,
            "status": demand.status,
        })


class DemandViewSet(viewsets.ModelViewSet):
    serializer_class = DemandSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user_id = self.request.user.id
        role = self.request.auth.get('role')

        if role == 'farmer':
            return Demand.objects.filter(farmer_id=user_id)

        elif role == 'engineer':
            return Demand.objects.filter(engineer_id=user_id)

        return Demand.objects.none()

    def perform_create(self, serializer):
        if self.request.auth.get('role') != 'farmer':
            raise PermissionDenied(
                "Only farmers can create demands."
            )

        engineer_id = serializer.validated_data.get('engineer_id')

        if not engineer_id:
            raise ValidationError(
                "You must select an engineer."
            )

        auth_url = os.environ.get(
            'AUTH_SERVICE_URL',
            'http://127.0.0.1:8000'
        )

        internal_token = os.environ.get('INTERNAL_SERVICE_TOKEN')

        if not internal_token:
            raise APIException(
                "Internal service token is not configured."
            )

        try:
            response = requests.get(
                f"{auth_url}/api/auth/engineers/{engineer_id}/",
                headers={
                    'X-Internal-Service-Token': internal_token
                },
                timeout=5
            )
        except requests.RequestException:
            raise APIException(
                "Auth Service is unavailable."
            )

        if response.status_code == 404:
            raise ValidationError(
                "Selected engineer does not exist."
            )

        if response.status_code != 200:
            raise APIException(
                "Could not verify the selected engineer."
            )

        serializer.save(
            farmer_id=self.request.user.id,
            status='pending'
        )

    def perform_update(self, serializer):
        role = self.request.auth.get('role')

        if role == 'engineer':
            demand = self.get_object()

            if str(demand.engineer_id) != str(self.request.user.id):
                raise PermissionDenied(
                    "You cannot update this demand."
                )

            serializer.save()

        elif role == 'farmer':
            raise PermissionDenied(
                "Farmers cannot update demands here."
            )

        else:
            raise PermissionDenied("Permission denied.")
