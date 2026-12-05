from .views import EngineerVerificationView
from django.urls import path

from .views import (
    RegisterView,
    ProfileView,
    LogoutView,
    FarmerOnlyView,
    EngineerOnlyView,
    CustomTokenObtainPairView
)

from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', CustomTokenObtainPairView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('logout/', LogoutView.as_view(), name='logout'),

    path('farmer-only/', FarmerOnlyView.as_view(), name='farmer_only'),
    path('engineer-only/', EngineerOnlyView.as_view(), name='engineer_only'),
    path('engineers/<int:user_id>/', EngineerVerificationView.as_view(), name='engineer_verification'),
]