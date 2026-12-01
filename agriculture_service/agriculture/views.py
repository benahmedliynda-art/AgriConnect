 
from rest_framework import viewsets
from rest_framework.filters import SearchFilter

from .models import Farmer, Engineer, Farm, Specialty
from .serializers import (
    FarmerSerializer,
    EngineerSerializer,
    FarmSerializer,
    SpecialtySerializer
)


class FarmerViewSet(viewsets.ModelViewSet):
    queryset = Farmer.objects.all()
    serializer_class = FarmerSerializer


class EngineerViewSet(viewsets.ModelViewSet):
    queryset = Engineer.objects.all()
    serializer_class = EngineerSerializer

    filter_backends = [SearchFilter]
    search_fields = [
        'full_name',
        'specialties__name'
        
    ]

    def get_queryset(self):
        queryset = Engineer.objects.all()

        specialty = self.request.query_params.get('specialty')

        if specialty:
            queryset = queryset.filter(
                specialties__name__icontains=specialty
            ).distinct()

        return queryset


class FarmViewSet(viewsets.ModelViewSet):
    queryset = Farm.objects.all()
    serializer_class = FarmSerializer


class SpecialtyViewSet(viewsets.ModelViewSet):
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer
