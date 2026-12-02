from rest_framework.routers import DefaultRouter
from .views import ResponseViewSet

router = DefaultRouter()
router.register('responses', ResponseViewSet)

urlpatterns = router.urls