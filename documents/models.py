
from django.db import models
from django.conf import settings
from pathlib import Path


class Dossier(models.Model):
    nom = models.CharField(max_length=150)

    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='dossiers'
    )

    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nom


class Document(models.Model):
    nom = models.CharField(max_length=255)

    fichier = models.FileField(upload_to='documents/')

    dossier = models.ForeignKey(
        Dossier,
        on_delete=models.CASCADE,
        related_name='documents'
    )

    date_ajout = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    @property
    def taille(self):
        if self.fichier:
            return self.fichier.size
        return 0

    @property
    def type_fichier(self):
        if self.fichier:
            return Path(self.fichier.name).suffix.lower().replace('.', '')
        return ''

    def __str__(self):
        return self.nom
