from rest_framework import serializers
from .models import Demand


class DemandSerializer(serializers.ModelSerializer):

    class Meta:
        model = Demand
        fields = '__all__'
        read_only_fields = [
            'id',
            'farmer_id',
            'created_at',
            'updated_at',
        ]

    def validate(self, attrs):
        request = self.context.get('request')

        if request and request.method in ['PUT', 'PATCH']:
            role = request.auth.get('role')

            if role == 'engineer':
                if set(attrs.keys()) != {'status'}:
                    raise serializers.ValidationError(
                        "Engineers can only update the demand status."
                    )

                if attrs.get('status') not in ['accepted', 'rejected']:
                    raise serializers.ValidationError(
                        "Engineers can only accept or reject demands."
                    )

        return attrs  