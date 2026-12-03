
from rest_framework import serializers
from .models import Farmer, Engineer, Farm, Specialty


class FarmerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Farmer
        fields = '__all__'


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialty
        fields = '__all__'


class EngineerSerializer(serializers.ModelSerializer):
    specialties = SpecialtySerializer(many=True, read_only=True)

    class Meta:
        model = Engineer
        fields = [
            'id',
            'user_id',
            'full_name',
            'phone',
            'address',
            'specialties',
            'created_at'
        ]


class FarmSerializer(serializers.ModelSerializer):
    class Meta:
        model = Farm
        fields = '__all__'
