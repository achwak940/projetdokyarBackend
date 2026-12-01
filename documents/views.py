
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import Dossier, Document
from .serializers import DossierSerializer, DocumentSerializer


# ==========================
# DASHBOARD
# ==========================

class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        utilisateur = request.user
        aujourd_hui = timezone.localdate()

        # Nombre total de documents
        nombre_documents = Document.objects.filter(
            dossier__utilisateur=utilisateur
        ).count()

        # Nombre total de dossiers
        nombre_dossiers = Dossier.objects.filter(
            utilisateur=utilisateur
        ).count()

        # Documents ajoutés pendant le mois actuel
        documents_ce_mois = Document.objects.filter(
            dossier__utilisateur=utilisateur,
            date_ajout__year=aujourd_hui.year,
            date_ajout__month=aujourd_hui.month
        ).count()

        # Les 4 documents les plus récents
        documents_recents = Document.objects.filter(
            dossier__utilisateur=utilisateur
        ).select_related('dossier').order_by('-date_ajout')[:4]

        serializer = DocumentSerializer(
            documents_recents,
            many=True,
            context={'request': request}
        )

        return Response({
            'nombre_documents': nombre_documents,
            'nombre_dossiers': nombre_dossiers,
            'documents_ce_mois': documents_ce_mois,
            'documents_recents': serializer.data
        })


# ==========================
# GESTION DES DOSSIERS
# ==========================

class DossierListCreateView(generics.ListCreateAPIView):
    serializer_class = DossierSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Dossier.objects.filter(
            utilisateur=self.request.user
        ).order_by('-date_modification')

    def perform_create(self, serializer):
        serializer.save(utilisateur=self.request.user)


class DossierDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = DossierSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Dossier.objects.filter(
            utilisateur=self.request.user
        )


# ==========================
# GESTION DES DOCUMENTS
# ==========================

class DocumentListCreateView(generics.ListCreateAPIView):
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        queryset = Document.objects.filter(
            dossier__utilisateur=self.request.user
        ).select_related('dossier')

        # Filtrer par type
        type_fichier = self.request.query_params.get('type')

        if type_fichier:
            queryset = queryset.filter(
                fichier__iendswith='.' + type_fichier.lower()
            )

        # Filtrer par dossier
        dossier_id = self.request.query_params.get('dossier')

        if dossier_id:
            queryset = queryset.filter(dossier_id=dossier_id)

        # Trier les documents
        tri = self.request.query_params.get('tri', 'recents')

        if tri == 'anciens':
            queryset = queryset.order_by('date_modification')

        elif tri == 'nom':
            queryset = queryset.order_by('nom')

        else:
            # Le tri par taille est effectué dans Angular
            queryset = queryset.order_by('-date_modification')

        return queryset


class DocumentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]

    # Accepter JSON pour le renommage
    # et multipart/form-data pour la modification du fichier
    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]

    def get_queryset(self):
        return Document.objects.filter(
            dossier__utilisateur=self.request.user
        )

    def perform_update(self, serializer):
        document = serializer.save()

        # Mettre à jour la date de modification du dossier
        document.dossier.save()


# ==========================
# TELECHARGER UN DOCUMENT
# ==========================

class DocumentTelechargerView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        document = get_object_or_404(
            Document,
            pk=pk,
            dossier__utilisateur=request.user
        )

        if not document.fichier:
            raise Http404("Fichier introuvable.")

        return FileResponse(
            document.fichier.open('rb'),
            as_attachment=True,
            filename=document.fichier.name.split('/')[-1]
        )


# ==========================
# APERCU D'UN DOCUMENT
# ==========================

class DocumentApercuView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        document = get_object_or_404(
            Document,
            pk=pk,
            dossier__utilisateur=request.user
        )

        if not document.fichier:
            raise Http404("Fichier introuvable.")

        return FileResponse(
            document.fichier.open('rb'),
            as_attachment=False,
            filename=document.fichier.name.split('/')[-1]
        )
