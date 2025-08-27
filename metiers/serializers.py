
from rest_framework import serializers
from .models import Utilisateur, Categorie, ProfessionnelProfile, Service , Commentaire, Publication
from datetime import datetime, date
from django.utils.timezone import localtime
from .models import Utilisateur

class UtilisateurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Utilisateur
        fields = ['id', 'prenom', 'nom', 'type_utilisateur', 'telephone', 'date_inscription', 'last_login', 'is_active']


class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categorie
        fields = ['id', 'nom', 'description']


class ProfessionnelProfileSerializer(serializers.ModelSerializer):
    utilisateur = serializers.PrimaryKeyRelatedField(queryset=Utilisateur.objects.all(), required=False)

    categorie = serializers.PrimaryKeyRelatedField(queryset=Categorie.objects.all())

    class Meta:
        model = ProfessionnelProfile
        fields = [
            'id', 'utilisateur', 'categorie',
            'description_profil', 'ville',
            'photo_profile', 'disponibilite', 'note_moyenne', 'annees_experience'
        ]



class ServiceSerializer(serializers.ModelSerializer):
    utilisateur = serializers.HiddenField(default=serializers.CurrentUserDefault())
    artisan = serializers.PrimaryKeyRelatedField(queryset=ProfessionnelProfile.objects.all())
    nom_utilisateur = serializers.SerializerMethodField()
    prenom_utilisateur = serializers.SerializerMethodField()
    telephone_utilisateur = serializers.SerializerMethodField()
    date_intervention = serializers.SerializerMethodField()
    date_demande = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = [
            'id', 'titre', 'description', 'prix', 'statut',
            'date_demande', 'date_intervention',
            'utilisateur', 'artisan',
            'nom_utilisateur', 'prenom_utilisateur', 'telephone_utilisateur', 'vocal'
        ]

    def get_nom_utilisateur(self, obj):
        return obj.utilisateur.nom if obj.utilisateur else None

    def get_prenom_utilisateur(self, obj):
        return obj.utilisateur.prenom if obj.utilisateur else None

    def get_telephone_utilisateur(self, obj):
        return obj.utilisateur.telephone if obj.utilisateur else None

    def get_date_intervention(self, obj):
        if obj.date_intervention:
            if isinstance(obj.date_intervention, datetime):
                return obj.date_intervention.date().isoformat()
            return obj.date_intervention.isoformat()
        return None

    def get_date_demande(self, obj):
        if obj.date_demande:
            if isinstance(obj.date_demande, datetime):
                return obj.date_demande.date().isoformat()
            return obj.date_demande.isoformat()
        return None


class CommentaireSerializer(serializers.ModelSerializer):
    class Meta:
        model = Commentaire
        fields = ['id', 'auteur', 'contenu', 'date_commentaire']


class PublicationSerializer(serializers.ModelSerializer):
    commentaires = CommentaireSerializer(many=True, read_only=True)
    total_likes = serializers.SerializerMethodField()

    class Meta:
        model = Publication
        fields = [
            'id', 'utilisateur', 'professionnel',
            'image', 'message_vocal', 'description',
            'date_publication', 'total_likes', 'commentaires'
        ]
        read_only_fields = ['utilisateur', 'professionnel', 'date_publication']

    def get_total_likes(self, obj):
        return obj.aime.count()
