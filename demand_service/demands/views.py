
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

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

        serializer.save(
            farmer_id=self.request.user.id,
            status='pending'
        )

    def perform_update(self, serializer):
        role = self.request.auth.get('role')

        if role == 'engineer':
            demand = self.get_object()

            print("DEMAND ENGINEER ID:", demand.engineer_id)
            print("REQUEST USER ID:", self.request.user.id)
            print("JWT ROLE:", role)

            if demand.engineer_id != self.request.user.id:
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

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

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

        serializer.save(
            farmer_id=self.request.user.id,
            status='pending'
        )

    def perform_update(self, serializer):
        role = self.request.auth.get('role')

        if role == 'engineer':
            demand = self.get_object()

            print("DEMAND ENGINEER ID:", demand.engineer_id)
            print("REQUEST USER ID:", self.request.user.id)
            print("JWT ROLE:", role)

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
