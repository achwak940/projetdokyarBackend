
from rest_framework import serializers
from .models import Utilisateur


class InscriptionSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    class Meta:
        model = Utilisateur
        fields = [
            'id',
            'nom',
            'prenom',
            'email',
            'password',
        ]

    def create(self, validated_data):
        email = validated_data['email']
        validated_data['username'] = email

        return Utilisateur.objects.create_user(
            **validated_data,
            role=Utilisateur.Role.UTILISATEUR
        )


class ProfilSerializer(serializers.ModelSerializer):

    class Meta:
        model = Utilisateur
        fields = [
            'id',
            'nom',
            'prenom',
            'email',
            'username',
            'role',
            'date_creation',
        ]
        read_only_fields = [
            'id',
            'username',
            'role',
            'date_creation',
        ]

    def validate_email(self, value):
        utilisateur = self.instance

        existe = Utilisateur.objects.filter(
            email__iexact=value
        ).exclude(pk=utilisateur.pk).exists()

        if existe:
            raise serializers.ValidationError(
                "Cette adresse e-mail est déjà utilisée."
            )

        return value

    def update(self, instance, validated_data):
        instance.nom = validated_data.get('nom', instance.nom)
        instance.prenom = validated_data.get('prenom', instance.prenom)

        email = validated_data.get('email', instance.email)
        instance.email = email
        instance.username = email

        instance.save()
        return instance
