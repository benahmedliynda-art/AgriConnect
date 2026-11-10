from django.urls import path
from . import views

urlpatterns = [
    path('utilisateurs/', views.liste_utilisateurs, name='liste_utilisateurs'),
]