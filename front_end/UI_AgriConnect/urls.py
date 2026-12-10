from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    # agriculteur
    path("farmer/dashboard/", views.farmer_dashboard, name="farmer_dashboard"),
    path("engineers/", views.engineers, name="engineers"),
    path("engineers/<int:pk>/", views.engineer_profile, name="engineer_profile"),
    path("requests/new/", views.send_request, name="send_request"),
    path("requests/", views.my_requests, name="my_requests"),
    # ingénieur
    path("engineer/dashboard/", views.engineer_dashboard, name="engineer_dashboard"),
    path("engineer/demands/<int:pk>/status/", views.demand_status, name="demand_status"),
    path("engineer/demands/<int:pk>/respond/", views.respond, name="respond"),
    path("engineer/demands/<int:pk>/appointment/", views.new_appointment, name="new_appointment"),
    # pages communes
    path("recommendations/", views.recommendations, name="recommendations"),
    path("appointments/", views.appointments, name="appointments"),
    path("appointments/<int:pk>/status/", views.appointment_status, name="appointment_status"),
    path("notifications/", views.notifications, name="notifications"),
    path("notifications/<int:pk>/read/", views.notification_read, name="notification_read"),
]
