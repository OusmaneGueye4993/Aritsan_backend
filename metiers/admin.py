from django.contrib import admin
from .models import Utilisateur, Categorie, ProfessionnelProfile, Service, Publication, Commentaire

@admin.register(Utilisateur)
class UtilisateurAdmin(admin.ModelAdmin):
    list_display = ('prenom', 'nom', 'email', 'type_utilisateur', 'telephone', 'is_active', 'date_inscription', 'last_login')
    list_filter = ('type_utilisateur', 'is_active')
    search_fields = ('prenom', 'nom', 'email', 'telephone')


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nom',)
    search_fields = ('nom',)


@admin.register(ProfessionnelProfile)
class ProfessionnelProfileAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'categorie', 'ville','annees_experience','disponibilite', 'note_moyenne')
    list_filter = ('categorie', 'disponibilite')
    search_fields = ('utilisateur__prenom', 'ville')


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('titre', 'utilisateur', 'artisan', 'statut', 'date_demande', 'date_intervention')
    list_filter = ('statut', 'date_demande')
    search_fields = ('titre', 'utilisateur__prenom', 'artisan__utilisateur__prenom')

admin.site.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ('titre', 'auteur', 'date_creation')


admin.site.register(Commentaire)
class CommentaireAdmin(admin.ModelAdmin):
    list_display = ('auteur', 'publication', 'date_creation')


