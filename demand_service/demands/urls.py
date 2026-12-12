
from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import DemandViewSet, InternalVerifyDemandView

router = DefaultRouter()
router.register(r'demands', DemandViewSet, basename='demand')

urlpatterns = [
    path(
        'internal/verify-demand/<int:demand_id>/',
        InternalVerifyDemandView.as_view(),
        name='internal-verify-demand'
    ),
] + router.urls
