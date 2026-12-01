from django.urls import path

from .views import (
    ResumeDocumentView,
    ChatDocumentView,
    QcmDocumentView
)

urlpatterns = [
    path(
        'summarize/',
        ResumeDocumentView.as_view(),
        name='chatbot-resume'
    ),

    path(
        'chat/',
        ChatDocumentView.as_view(),
        name='chatbot-chat'
    ),

    path(
        'quiz/',
        QcmDocumentView.as_view(),
        name='chatbot-quiz'
    ),
]