from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response as APIResponse
from rest_framework.permissions import AllowAny

from .models import Notification
from .serializers import NotificationSerializer


class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all().order_by('-created_at')
    serializer_class = NotificationSerializer
    permission_classes = [AllowAny]

    @action(detail=True, methods=['patch'])
    def mark_as_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save()

        return APIResponse({
            'message': 'Notification marked as read',
            'is_read': notification.is_read
        })
        @action(detail=False, methods=['get'])
        def unread(self, request):
         notifications = self.get_queryset().filter(is_read=False)
         serializer = self.get_serializer(notifications, many=True)
         return APIResponse(serializer.data)