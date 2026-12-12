

import os
import requests

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import (
    PermissionDenied,
    MethodNotAllowed,
    APIException,
    ValidationError,
)

from .models import Appointment
from .serializers import AppointmentSerializer


class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user_id = self.request.auth.get("user_id")
        role = self.request.auth.get("role")

        if role == "farmer":
            return Appointment.objects.filter(farmer_id=user_id)

        if role == "engineer":
            return Appointment.objects.filter(engineer_id=user_id)

        return Appointment.objects.none()

    def perform_create(self, serializer):
        role = self.request.auth.get("role")
        user_id = self.request.auth.get("user_id")

        if role != "engineer":
            raise PermissionDenied(
                "Only engineers can create appointments."
            )

        demand_id = serializer.validated_data.get("demand_id")


        demand_url = os.environ.get("DEMAND_SERVICE_URL")
        internal_token = os.environ.get("INTERNAL_SERVICE_TOKEN")

        if not demand_url or not internal_token:
            raise APIException(
                "Demand service configuration is missing."
            )

        try:
            response = requests.get(
                f"{demand_url}/api/internal/verify-demand/{demand_id}/",
                headers={
                    "X-Internal-Service-Token": internal_token
                },
                timeout=5
            )
        except requests.RequestException:
            raise APIException(
                "Demand Service is unavailable."
            )

        if response.status_code == 404:
            raise ValidationError("Demand does not exist.")

        if response.status_code != 200:
            raise APIException(
                "Could not verify demand."
            )

        demand = response.json()

        if str(demand.get("engineer_id")) != str(user_id):
            raise PermissionDenied(
                "You are not assigned to this demand."
            )



        serializer.save(
            engineer_id=user_id,
            farmer_id=demand["farmer_id"]
        )

    def perform_update(self, serializer):
        role = self.request.auth.get("role")
        appointment = self.get_object()
        new_status = self.request.data.get("status")

        if role == "farmer":
            if appointment.status != "pending":
                raise PermissionDenied(
                    "Only pending appointments can be confirmed or cancelled."
                )

            if new_status not in ["confirmed", "cancelled"]:
                raise PermissionDenied(
                    "Farmers can only confirm or cancel appointments."
                )

            serializer.save(
                demand_id=appointment.demand_id,
                farmer_id=appointment.farmer_id,
                engineer_id=appointment.engineer_id,
                date_time=appointment.date_time,
                location=appointment.location,
                status=new_status,
            )

        elif role == "engineer":
            if appointment.status == "cancelled":
                raise PermissionDenied(
                    "This appointment is already cancelled."
                )

            if new_status != "cancelled":
                raise PermissionDenied(
                    "Engineers can only cancel appointments."
                )

            serializer.save(
                demand_id=appointment.demand_id,
                farmer_id=appointment.farmer_id,
                engineer_id=appointment.engineer_id,
                date_time=appointment.date_time,
                location=appointment.location,
                status="cancelled",
            )

        else:
            raise PermissionDenied("Invalid user role.")

    def destroy(self, request, *args, **kwargs):
        raise MethodNotAllowed(
            "DELETE",
            detail="Appointments cannot be deleted. Please cancel instead."
        )
