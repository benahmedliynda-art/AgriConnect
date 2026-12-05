
import requests
from .consul_client import discover_service

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import (
    PermissionDenied,
    ValidationError,
    APIException
)

from .models import Response
from .serializers import ResponseSerializer
from .rabbitmq import publish_response_notification


class ResponseViewSet(viewsets.ModelViewSet):
    serializer_class = ResponseSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        role = self.request.auth.get('role')
        user_id = self.request.user.id

        if role == 'engineer':
            return Response.objects.filter(engineer_id=user_id)

        elif role == 'farmer':
            return Response.objects.none()

        return Response.objects.none()

    def perform_create(self, serializer):
        if self.request.auth.get('role') != 'engineer':
            raise PermissionDenied(
                "Only engineers can create responses."
            )

        demand_id = serializer.validated_data.get('demand_id')

        if not demand_id:
            raise ValidationError("A demand ID is required.")

        # Discover Demand Service through Consul
        try:
            demand_url = discover_service("demand-service")
        except Exception:
            raise APIException(
                "Demand Service could not be discovered through Consul."
            )

        authorization = self.request.headers.get('Authorization')

        # Retrieve demand information
        try:
            demand_response = requests.get(
                f"{demand_url}/api/demands/{demand_id}/",
                headers={'Authorization': authorization},
                timeout=5
            )
        except requests.RequestException:
            raise APIException(
                "Demand Service is unavailable."
            )

        if demand_response.status_code == 404:
            raise ValidationError(
                "Demand not found or not assigned to this engineer."
            )

        if demand_response.status_code != 200:
            raise APIException(
                "Could not retrieve demand information."
            )

        demand_data = demand_response.json()
        farmer_id = demand_data.get('farmer_id')

        if not farmer_id:
            raise ValidationError(
                "The farmer information is missing from this demand."
            )

        # Save the response first
        new_response = serializer.save(
            engineer_id=self.request.user.id
        )

        # Prepare the notification event
        notification_data = {
            'response_id': new_response.id,
            'demand_id': new_response.demand_id,
            'engineer_id': new_response.engineer_id,
            'farmer_id': farmer_id,
            'content': new_response.content,
            'notification_type': 'response'
        }

        # Publish notification through RabbitMQ
        try:
            publish_response_notification(notification_data)
        except Exception:
            raise APIException(
                "Response saved, but notification could not be sent."
            )

    def perform_update(self, serializer):
        if self.request.auth.get('role') != 'engineer':
            raise PermissionDenied(
                "Only engineers can update responses."
            )

        response = self.get_object()

        if response.engineer_id != self.request.user.id:
            raise PermissionDenied(
                "You cannot update this response."
            )

        serializer.save()

    def perform_destroy(self, instance):
        if self.request.auth.get('role') != 'engineer':
            raise PermissionDenied(
                "Only engineers can delete responses."
            )

        if instance.engineer_id != self.request.user.id:
            raise PermissionDenied(
                "You cannot delete this response."
            )

        instance.delete()
