
from django.urls import path

from .views import (
    DashboardView,
    DossierListCreateView,
    DossierDetailView,
    DocumentListCreateView,
    DocumentDetailView,
    DocumentTelechargerView,
    DocumentApercuView
)

urlpatterns = [

    # ==========================
    # DASHBOARD
    # ==========================

    path(
        'dashboard/',
        DashboardView.as_view(),
        name='dashboard'
    ),

    # ==========================
    # GESTION DES DOSSIERS
    # ==========================

    path(
        'dossiers/',
        DossierListCreateView.as_view(),
        name='dossier-list-create'
    ),

    path(
        'dossiers/<int:pk>/',
        DossierDetailView.as_view(),
        name='dossier-detail'
    ),

    # ==========================
    # GESTION DES DOCUMENTS
    # ==========================

    path(
        '',
        DocumentListCreateView.as_view(),
        name='document-list-create'
    ),

    path(
        '<int:pk>/',
        DocumentDetailView.as_view(),
        name='document-detail'
    ),

    # Télécharger un document
    path(
        '<int:pk>/telecharger/',
        DocumentTelechargerView.as_view(),
        name='document-telecharger'
    ),

    # Aperçu d'un document
    path(
        '<int:pk>/apercu/',
        DocumentApercuView.as_view(),
        name='document-apercu'
    ),
]
