
import os
import requests

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied, ValidationError, APIException

from .models import Demand
from .serializers import DemandSerializer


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
