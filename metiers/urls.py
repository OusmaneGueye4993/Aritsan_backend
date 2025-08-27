from django.urls import path
from .views import *

urlpatterns = [
    # Utilisateur
    path('utilisateur/ajouter/', ajouter_utilisateur, name='ajouter_utilisateur'),
    path('utilisateur/liste/', liste_utilisateurs, name='liste_utilisateurs'),
    path('utilisateur/supprimer/<int:id>/', supprimer_utilisateur, name='supprimer_utilisateur'),
    path('utilisateur/profil/<int:id>/', voir_profil_utilisateur, name='voir_profil_utilisateur'),
    path('utilisateur/profil/modifier/', modifier_mon_profil, name='modifier_profil_utilisateur'),
    path('utilisateur/changer_mot_de_passe/', utilisateur_changer_mot_de_passe, name='utilisateur_changer_mot_de_passe'),
  
    # Catégorie
    path('categorie/ajouter/', ajouter_categorie, name='ajouter_categorie'),
    path('categorie/liste/', liste_categories, name='liste_categories'),
    path('categorie/modifier/<int:id>/', modifier_categorie, name='modifier_categorie'),
    path('categorie/supprimer/<int:id>/', supprimer_categorie, name='supprimer_categorie'),

    # Professionnel
    path('professionnel/ajouter/', ajouter_professionnel, name='ajouter_professionnel'),
    path('professionnel/liste/', liste_professionnels, name='liste_professionnels'),
    path('professionnel/modifier/<int:id>/', modifier_professionnel, name='modifier_professionnel'),
    path('professionnel/supprimer/<int:id>/', supprimer_professionnel, name='supprimer_professionnel'),
    path('professionnel/rechercher-par-categorie/', professionnels_par_categorie, name='professionnels_par_categorie'),
    # Service
    path('service/ajouter/', ajouter_service, name='ajouter_service'),
    path('service/liste/', liste_services, name='liste_services'),
    path('service/mes-services/', mes_services_professionnel, name='services_utilisateur'),
    path('service/<int:id>/', detail_service, name='detail_service'),
    path('service/<int:id>/repondre/', repondre_service, name='repondre_service'),

    path('service/mes-services-utilisateur/', mes_services_utilisateur, name='mes_services_utilisateur'),
    path('service/modifier/<int:id>/', modifier_service_utilisateur, name='modifier_service_utilisateur'),
    path('service/supprimer/<int:id>/', supprimer_service_utilisateur, name='supprimer_service_utilisateur'),




    path('publication/creer/', creer_publication, name='creer_publication'),
    path('publication/liste/', liste_publications, name='liste_publications'),
    path('publication/<int:id>/modifier/', modifier_publication, name='modifier_publication'),
    path('publication/<int:id>/supprimer/', supprimer_publication, name='supprimer_publication'),
    path('publication/mes/', mes_publications, name='mes_publications'),

    path('publication/<int:id>/aimer/', aimer_publication, name='aimer_publication'),
    path('publication/<int:id>/commenter/', commenter_publication, name='commenter_publication'),



    # Autres URLs...
    path('api/check-auth/', CheckAuthView.as_view(), name='check-auth'),

]
