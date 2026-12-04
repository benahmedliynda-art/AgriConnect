
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Response
from .serializers import ResponseSerializer


class ResponseViewSet(viewsets.ModelViewSet):
    serializer_class = ResponseSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        role = self.request.auth.get('role')
        user_id = self.request.user.id

        if role == 'engineer':
            return Response.objects.filter(engineer_id=user_id)

        elif role == 'farmer':
            # À compléter avec la vérification des demandes
            # dans Demand Service.
            return Response.objects.none()

        return Response.objects.none()

    def perform_create(self, serializer):
        if self.request.auth.get('role') != 'engineer':
            raise PermissionDenied(
                "Only engineers can create responses."
            )

        serializer.save(engineer_id=self.request.user.id)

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