
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from .models import Response
from .serializers import ResponseSerializer


class ResponseViewSet(viewsets.ModelViewSet):
    queryset = Response.objects.all()
    serializer_class = ResponseSerializer
    permission_classes = [AllowAny]
