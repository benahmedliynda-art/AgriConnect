from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Utilisateur
from .serializers import UtilisateurSerializer


@api_view(['GET'])
def liste_utilisateurs(request):
    utilisateurs = Utilisateur.objects.all()
    serializer = UtilisateurSerializer(utilisateurs, many=True)
    return Response(serializer.data)
