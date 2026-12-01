from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from documents.models import Document

from .services import (
    extraire_texte,
    generer_resume,
    generer_qcm,
    poser_question,
    ChatbotServiceError,
    QCM_NOMBRE_PAR_DEFAUT,
    QCM_NOMBRE_MAX,
)


class ResumeDocumentView(APIView):
    """
    Génération automatique du résumé d'un document.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):

        document_id = request.data.get("document_id")

        if not document_id:
            return Response(
                {"error": "L'identifiant du document est obligatoire."},
                status=status.HTTP_400_BAD_REQUEST
            )

        document = get_object_or_404(
            Document.objects.filter(
                dossier__utilisateur=request.user
            ),
            pk=document_id
        )

        try:
            texte = extraire_texte(document)

            resume = generer_resume(
                texte,
                document.nom
            )

            return Response(
                {
                    "document_id": document.id,
                    "document_nom": document.nom,
                    "resume": resume
                },
                status=status.HTTP_200_OK
            )

        except ChatbotServiceError as erreur:
            return Response(
                {"error": str(erreur)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )


class ChatDocumentView(APIView):
    """
    Conversation avec un document.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):

        document_id = request.data.get("document_id")
        question = request.data.get("question", "").strip()
        historique = request.data.get("historique", [])

        if not document_id:
            return Response(
                {"error": "L'identifiant du document est obligatoire."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not question:
            return Response(
                {"error": "Veuillez saisir une question."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if len(question) > 3000:
            return Response(
                {"error": "La question ne doit pas dépasser 3000 caractères."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not isinstance(historique, list):
            return Response(
                {"error": "L'historique doit être une liste."},
                status=status.HTTP_400_BAD_REQUEST
            )

        document = get_object_or_404(
            Document.objects.filter(
                dossier__utilisateur=request.user
            ),
            pk=document_id
        )

        try:
            texte = extraire_texte(document)

            reponse = poser_question(
                texte,
                question,
                historique
            )

            return Response(
                {
                    "document_id": document.id,
                    "document_nom": document.nom,
                    "question": question,
                    "reponse": reponse
                },
                status=status.HTTP_200_OK
            )

        except ChatbotServiceError as erreur:
            return Response(
                {"error": str(erreur)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )


class QcmDocumentView(APIView):
    """
    Génération d'un QCM interactif à partir d'un document.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):

        document_id = request.data.get("document_id")
        nombre_questions = request.data.get(
            "nombre_questions",
            QCM_NOMBRE_PAR_DEFAUT
        )

        if not document_id:
            return Response(
                {"error": "L'identifiant du document est obligatoire."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            nombre_questions = int(nombre_questions)
        except (TypeError, ValueError):
            return Response(
                {"error": "Le nombre de questions doit être un entier."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not 1 <= nombre_questions <= QCM_NOMBRE_MAX:
            return Response(
                {
                    "error": (
                        "Le nombre de questions doit être compris "
                        f"entre 1 et {QCM_NOMBRE_MAX}."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        document = get_object_or_404(
            Document.objects.filter(
                dossier__utilisateur=request.user
            ),
            pk=document_id
        )

        try:
            texte = extraire_texte(document)

            questions = generer_qcm(
                texte,
                document.nom,
                nombre_questions
            )

            return Response(
                {
                    "document_id": document.id,
                    "document_nom": document.nom,
                    "nombre_questions": len(questions),
                    "questions": questions
                },
                status=status.HTTP_200_OK
            )

        except ChatbotServiceError as erreur:
            return Response(
                {"error": str(erreur)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )