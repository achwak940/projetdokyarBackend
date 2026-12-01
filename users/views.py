
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from .serializers import InscriptionSerializer, ProfilSerializer
from .models import Utilisateur


class InscriptionView(generics.CreateAPIView):
    serializer_class = InscriptionSerializer


class LoginView(APIView):

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response(
                {'message': 'Email et mot de passe obligatoires.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        utilisateur = Utilisateur.objects.filter(
            email__iexact=email
        ).first()

        if utilisateur is None or not utilisateur.check_password(password):
            return Response(
                {'message': 'Email ou mot de passe incorrect.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        token, created = Token.objects.get_or_create(user=utilisateur)

        return Response({
            'message': 'Connexion réussie.',
            'token': token.key,
            'utilisateur': {
                'id': utilisateur.id,
                'nom': utilisateur.nom,
                'prenom': utilisateur.prenom,
                'email': utilisateur.email,
                'role': utilisateur.role
            }
        }, status=status.HTTP_200_OK)


class ProfilView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfilSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
