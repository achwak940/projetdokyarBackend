from rest_framework import serializers
from .models import Dossier, Document


class DocumentSerializer(serializers.ModelSerializer):

    taille = serializers.IntegerField(read_only=True)
    type_fichier = serializers.CharField(read_only=True)
    dossier_nom = serializers.CharField(
        source='dossier.nom',
        read_only=True
    )

    class Meta:
        model = Document
        fields = [
            'id',
            'nom',
            'fichier',
            'dossier',
            'dossier_nom',
            'taille',
            'type_fichier',
            'date_ajout',
            'date_modification'
        ]
        read_only_fields = [
            'id',
            'date_ajout',
            'date_modification'
        ]

    def validate_fichier(self, fichier):

        extensions_autorisees = [
            'pdf', 'docx', 'doc', 'png',
            'jpg', 'jpeg', 'txt'
        ]

        extension = fichier.name.split('.')[-1].lower()

        if extension not in extensions_autorisees:
            raise serializers.ValidationError(
                "Ce type de fichier n'est pas autorisé."
            )

        taille_max = 10 * 1024 * 1024

        if fichier.size > taille_max:
            raise serializers.ValidationError(
                "La taille du fichier ne doit pas dépasser 10 Mo."
            )

        return fichier

    def validate_dossier(self, dossier):

        request = self.context.get('request')

        if request and dossier.utilisateur != request.user:
            raise serializers.ValidationError(
                "Vous ne pouvez pas utiliser ce dossier."
            )

        return dossier


class DossierSerializer(serializers.ModelSerializer):

    nombre_documents = serializers.IntegerField(
        source='documents.count',
        read_only=True
    )

    class Meta:
        model = Dossier
        fields = [
            'id',
            'nom',
            'date_creation',
            'date_modification',
            'nombre_documents'
        ]