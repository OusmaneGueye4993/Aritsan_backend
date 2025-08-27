
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.contrib.auth.base_user import BaseUserManager


# =============================
# Custom Manager
# =============================
class CustomUserManager(BaseUserManager):
    def create_user(self, telephone, password=None, **extra_fields):
        if not telephone:
            raise ValueError("Le numéro de téléphone est obligatoire.")
        user = self.model(telephone=telephone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, telephone, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if not extra_fields.get("is_staff"):
            raise ValueError("Le superutilisateur doit avoir is_staff=True.")
        if not extra_fields.get("is_superuser"):
            raise ValueError("Le superutilisateur doit avoir is_superuser=True.")

        return self.create_user(telephone, password, **extra_fields)


# =============================
# Utilisateur principal
# =============================
class Utilisateur(AbstractUser):
    username = None
    prenom = models.CharField("Prénom", max_length=30, blank=True)
    nom = models.CharField("Nom", max_length=150, blank=True)
    telephone = models.CharField("Téléphone", max_length=20, unique=True)
    email = models.EmailField("Email", blank=True, null=True)
    type_utilisateur = models.CharField("Type", max_length=10, choices=[('client', 'Client'), ('artisan', 'Artisan')], default='client')
    date_inscription = models.DateTimeField("Date d'inscription", auto_now_add=True)
    last_login = models.DateTimeField("Dernière connexion", blank=True, null=True)
    is_active = models.BooleanField("Actif", default=True)

    USERNAME_FIELD = 'telephone'
    REQUIRED_FIELDS = ['nom', 'prenom']

    objects = CustomUserManager()

    def __str__(self):
        return f"{self.prenom} ({self.type_utilisateur})"


# =============================
# Catégorie de services
# =============================
class Categorie(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.nom


# =============================
# Profil professionnel (Artisan)
# =============================
from django.core.validators import MinValueValidator, MaxValueValidator

class ProfessionnelProfile(models.Model):
    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE)
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True)
    description_profil = models.TextField(blank=True, null=True)
    ville = models.CharField(max_length=100, blank=True, null=True)
    photo_profile = models.ImageField(upload_to='artisans/', blank=True, null=True)
    disponibilite = models.BooleanField(default=True)
    note_moyenne = models.FloatField(default=0.0)
    annees_experience = models.PositiveIntegerField(blank=True, null=True)
    nombre_etoile = models.PositiveIntegerField(
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(1000)
        ]
    )

    def __str__(self):
        return self.utilisateur.telephone


# =============================
# Services entre client et artisan
# =============================
from django.db import models

class Service(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('accepte', 'Accepté'),
        ('refuse', 'Refusé'),
        ('termine', 'Terminé'),
    ]

    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='services_clients')
    artisan = models.ForeignKey(ProfessionnelProfile, on_delete=models.CASCADE, related_name='services_artisan')
    titre = models.CharField(max_length=150)
    description = models.TextField(blank=True, null=True)
    prix = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    date_demande = models.DateField(default=timezone.now)
    date_intervention = models.DateField(blank=True, null=True)

    # ✅ Nouveau champ vocal
    vocal = models.FileField(upload_to='services/vocaux/', blank=True, null=True)

    def __str__(self):
        return f"{self.titre} - {self.utilisateur.telephone} -> {self.artisan.utilisateur.telephone}"




from django.db import models
from .models import Utilisateur, ProfessionnelProfile

class Publication(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    professionnel = models.ForeignKey(ProfessionnelProfile, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='publications/images/', blank=True, null=True)
    message_vocal = models.FileField(upload_to='publications/vocaux/', blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    date_publication = models.DateTimeField(auto_now_add=True)
    
    # ✅ Nouveaux champs
    aime = models.ManyToManyField(Utilisateur, related_name='likes', blank=True)
    # pas besoin de "commentaires" ici, ce sera un modèle séparé lié à Publication

    def total_likes(self):
        return self.aime.count()

    def __str__(self):
        return f"Publication de {self.professionnel.utilisateur.telephone} le {self.date_publication.strftime('%Y-%m-%d')}"


class Commentaire(models.Model):
    publication = models.ForeignKey(Publication, on_delete=models.CASCADE, related_name='commentaires')
    auteur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    contenu = models.TextField()
    date_commentaire = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Commentaire de {self.auteur.telephone} sur publication {self.publication.id}"
