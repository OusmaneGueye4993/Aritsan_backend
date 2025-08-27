from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from .models import Utilisateur, Categorie, ProfessionnelProfile, Service
from .serializers import UtilisateurSerializer, CategorieSerializer, ProfessionnelProfileSerializer, ServiceSerializer, PublicationSerializer
from .permissions import IsAdmin, IsOwnerOrAdmin
from django.utils import timezone
from drf_yasg.utils import swagger_auto_schema

# ===== UTILISATEUR =====

@api_view(['POST'])
#@permission_classes([IsAuthenticated, IsAdmin])
def ajouter_utilisateur(request):
    serializer = UtilisateurSerializer(data=request.data)
    if serializer.is_valid():
        utilisateur = serializer.save()
        utilisateur.set_password(request.data['password'])  # hash mot de passe
        utilisateur.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def liste_utilisateurs(request):
    utilisateurs = Utilisateur.objects.all()
    serializer = UtilisateurSerializer(utilisateurs, many=True)
    return Response(serializer.data)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsAdmin])
def supprimer_utilisateur(request, id):
    try:
        utilisateur = Utilisateur.objects.get(pk=id)
    except Utilisateur.DoesNotExist:
        return Response({'error': 'Utilisateur non trouvé'}, status=404)

    utilisateur.delete()
    return Response({'message': 'Utilisateur supprimé avec succès'}, status=204)


@api_view(['GET'])
#@permission_classes([AllowAny])  # Ou [IsAuthenticated] si tu veux la protéger
def voir_profil_utilisateur(request, id):
    try:
        utilisateur = Utilisateur.objects.get(pk=id)
    except Utilisateur.DoesNotExist:
        return Response({'error': 'Utilisateur non trouvé'}, status=404)

    # Données de base
    data = {
        'id': utilisateur.id,
        'prenom': utilisateur.prenom,
        'nom': utilisateur.nom,
        'email': utilisateur.email,
        'telephone': utilisateur.telephone,
        'type_utilisateur': utilisateur.type_utilisateur,
        'date_inscription': utilisateur.date_inscription,
        'is_active': utilisateur.is_active,
    }

    # Ajouter les infos pro s’il est artisan
    if utilisateur.type_utilisateur == 'artisan':
        try:
            profil = ProfessionnelProfile.objects.get(utilisateur=utilisateur)
            data['professionnel'] = {
                'categorie': profil.categorie.nom if profil.categorie else None,
                'description_profil': profil.description_profil,
                'ville': profil.ville,
                'photo_profile': profil.photo_profile.url if profil.photo_profile else None,
                'disponibilite': profil.disponibilite,
                'note_moyenne': profil.note_moyenne,
                'annees_experience': profil.annees_experience,
                'nombre_etoile': profil.nombre_etoile,
            }
        except ProfessionnelProfile.DoesNotExist:
            data['professionnel'] = None

    return Response(data)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def modifier_mon_profil(request):
    utilisateur = request.user  # Récupère l'utilisateur connecté

    # Champs autorisés pour tous
    champs_utilisateur = ['prenom', 'nom', 'email', 'telephone']
    data_utilisateur = {champ: request.data[champ] for champ in champs_utilisateur if champ in request.data}

    # ✅ Mise à jour utilisateur (client ou artisan)
    for champ, valeur in data_utilisateur.items():
        setattr(utilisateur, champ, valeur)

    utilisateur.save()

    reponse = {
        "utilisateur": UtilisateurSerializer(utilisateur).data
    }

    # 🔄 S'il est un artisan, mettre à jour aussi son profil professionnel
    if utilisateur.type_utilisateur == 'artisan':
        try:
            profil = ProfessionnelProfile.objects.get(utilisateur=utilisateur)
        except ProfessionnelProfile.DoesNotExist:
            return Response({'error': 'Profil professionnel introuvable'}, status=404)

        champs_pro = ['ville', 'photo_profile', 'categorie', 'annees_experience', 'description_profil']
        data_pro = {champ: request.data[champ] for champ in champs_pro if champ in request.data}

        serializer = ProfessionnelProfileSerializer(profil, data=data_pro, partial=True)
        if serializer.is_valid():
            serializer.save()
            reponse["professionnel"] = serializer.data
        else:
            return Response(serializer.errors, status=400)

    return Response(reponse, status=200)


@api_view(['PUT'])
@permission_classes([IsAuthenticated , IsOwnerOrAdmin])
def utilisateur_changer_mot_de_passe(request):
    try:
        utilisateur = request.user

    except Utilisateur.DoesNotExist:
        return Response({'error': 'Utilisateur non trouvé'}, status=404)

    ancien = request.data.get('ancien_password')
    nouveau = request.data.get('nouveau_password')
    confirmation = request.data.get('confirmation')

    if not all([ancien, nouveau, confirmation]):
        return Response({'error': 'Tous les champs sont obligatoires'}, status=400)

    if not utilisateur.check_password(ancien):
        return Response({'error': 'Ancien mot de passe incorrect'}, status=400)

    if nouveau != confirmation:
        return Response({'error': 'Les mots de passe ne correspondent pas'}, status=400)

    utilisateur.set_password(nouveau)
    utilisateur.save()
    return Response({'message': 'Mot de passe modifié avec succès'}, status=200)




@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mes_services_utilisateur(request):
    services = Service.objects.filter(utilisateur=request.user)
    serializer = ServiceSerializer(services, many=True)
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def modifier_service_utilisateur(request, id):
    try:
        service = Service.objects.get(id=id, utilisateur=request.user)
    except Service.DoesNotExist:
        return Response({"detail": "Service non trouvé ou non autorisé."}, status=404)

    # ✅ Ne garder que les champs autorisés
    champs_autorises = ['description', 'prix' ,'titre']
    data_filtrée = {champ: request.data[champ] for champ in champs_autorises if champ in request.data}

    serializer = ServiceSerializer(service, data=data_filtrée, partial=True, context={'request': request})
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)

    return Response(serializer.errors, status=400)



@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def supprimer_service_utilisateur(request, id):
    try:
        service = Service.objects.get(id=id, utilisateur=request.user)
    except Service.DoesNotExist:
        return Response({"detail": "Service non trouvé ou non autorisé."}, status=404)

    service.delete()
    return Response({"detail": "Service supprimé avec succès."})




# ===== CATEGORIE =====
@swagger_auto_schema(
        method = 'post',
        operation_id = "ajouter un catogories ",
        operation_descripton = "Creation d'un nouvel categories",
        request_body= CategorieSerializer,
        responses= {201: CategorieSerializer, 401: "erreurs validation"},
)
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdmin])
def ajouter_categorie(request):
    serializer = CategorieSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)




@swagger_auto_schema(
        method = 'put',
        operation_id = "modifier un catogories ",
        operation_descripton = "modifier  categories",
        request_body= CategorieSerializer,
        responses= {201: CategorieSerializer, 401: "erreurs validation"},
)
@api_view(['PUT'])
@permission_classes([IsAuthenticated, IsAdmin])
def modifier_categorie(request, id):
    try:
        categorie = Categorie.objects.get(pk=id)
    except Categorie.DoesNotExist:
        return Response({'error': 'Catégorie non trouvée'}, status=404)

    serializer = CategorieSerializer(categorie, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)


@swagger_auto_schema(
        method = 'delete',
        operation_id = "supprimer un catogories ",
        operation_descripton = "supprimer categories",
        request_body= CategorieSerializer,
        responses= {201: CategorieSerializer, 401: "erreurs validation"},
)
@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsAdmin])
def supprimer_categorie(request, id):
    try:
        categorie = Categorie.objects.get(pk=id)
    except Categorie.DoesNotExist:
        return Response({'error': 'Catégorie non trouvée'}, status=404)

    categorie.delete()
    return Response({'message': 'Catégorie supprimée avec succès'}, status=204)


@api_view(['GET'])
def liste_categories(request):
    categories = Categorie.objects.all()
    serializer = CategorieSerializer(categories, many=True)
    return Response(serializer.data)




# ===== PROFESSIONNEL =====
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def ajouter_professionnel(request):
    data = request.data.copy()
    data['utilisateur'] = request.user.id  # injection manuelle

    serializer = ProfessionnelProfileSerializer(data=data)
    if serializer.is_valid():
        serializer.save()

        # ✅ Mise à jour automatique du type_utilisateur
        utilisateur = request.user
        if utilisateur.type_utilisateur != 'artisan':
            utilisateur.type_utilisateur = 'artisan'
            utilisateur.save()

        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)

@api_view(['GET'])
def liste_professionnels(request):
    professionnels = ProfessionnelProfile.objects.all()
    serializer = ProfessionnelProfileSerializer(professionnels, many=True)
    return Response(serializer.data)



@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def modifier_professionnel(request, id):
    try:
        professionnel = ProfessionnelProfile.objects.get(pk=id)
    except ProfessionnelProfile.DoesNotExist:
        return Response({'error': 'Professionnel non trouvé'}, status=404)

    # Vérification de permission : seul le propriétaire ou un admin
    if not request.user.is_staff and request.user != professionnel.utilisateur:
        return Response({'error': 'Permission refusée'}, status=403)

    serializer = ProfessionnelProfileSerializer(professionnel, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)



@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def supprimer_professionnel(request, id):
    try:
        professionnel = ProfessionnelProfile.objects.get(pk=id)
    except ProfessionnelProfile.DoesNotExist:
        return Response({'error': 'Professionnel non trouvé'}, status=404)

    professionnel.delete()
    return Response({'message': 'Professionnel supprimé avec succès'}, status=204)


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from metiers.models import ProfessionnelProfile, Categorie
from metiers.serializers import ProfessionnelProfileSerializer

@api_view(['GET'])
@permission_classes([AllowAny])
def professionnels_par_categorie(request):
    categorie_id = request.query_params.get('id')
    categorie_nom = request.query_params.get('nom')

    if not categorie_id and not categorie_nom:
        return Response({'error': 'Vous devez fournir soit un id, soit un nom de catégorie.'}, status=400)

    try:
        if categorie_id:
            categorie = Categorie.objects.get(id=categorie_id)
        else:
            categorie = Categorie.objects.get(nom__iexact=categorie_nom)
    except Categorie.DoesNotExist:
        return Response({'error': 'Catégorie introuvable.'}, status=404)

    professionnels = ProfessionnelProfile.objects.filter(categorie=categorie)
    serializer = ProfessionnelProfileSerializer(professionnels, many=True)
    return Response(serializer.data)

# ===== SERVICE =====
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def ajouter_service(request):
    data = request.data.copy()
    data['utilisateur'] = request.user.id
    data['date_intervention'] = timezone.now().date()  # ✅ juste la date

    serializer = ServiceSerializer(data=request.data, context={'request': request})

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)



@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def liste_services(request):
    services = Service.objects.all()
    serializer = ServiceSerializer(services, many=True)
    return Response(serializer.data)


from rest_framework.pagination import PageNumberPagination
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from metiers.models import Service, ProfessionnelProfile
from metiers.serializers import ServiceSerializer

class ServicePagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mes_services_professionnel(request):
    try:
        professionnel = ProfessionnelProfile.objects.get(utilisateur=request.user)
    except ProfessionnelProfile.DoesNotExist:
        return Response({"detail": "Aucun profil professionnel associé à cet utilisateur."}, status=404)

    # Filtrer les services de ce professionnel
    services = Service.objects.filter(artisan=professionnel)

    # Filtrage par statut (facultatif)
    #statut = request.query_params.get('statut')
    #if statut:
    #    services = services.filter(statut=statut)

    # Tri par date_intervention décroissante
    services = services.order_by('-date_intervention')

    # Pagination
    paginator = ServicePagination()
    result_page = paginator.paginate_queryset(services, request)
    serializer = ServiceSerializer(result_page, many=True)

    return paginator.get_paginated_response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def detail_service(request, id):
    try:
        service = Service.objects.get(id=id)
    except Service.DoesNotExist:
        return Response({'error': 'Service non trouvé'}, status=404)

    serializer = ServiceSerializer(service)
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def repondre_service(request, id):
    try:
        service = Service.objects.get(id=id)
    except Service.DoesNotExist:
        return Response({'error': 'Service non trouvé'}, status=404)

    # Vérifie que l'utilisateur connecté est un professionnel
    if not hasattr(request.user, 'professionnelprofile'):
        return Response({'error': 'Vous devez être un professionnel pour effectuer cette action.'}, status=403)

    professionnel = request.user.professionnelprofile

    # Vérifie que ce professionnel est bien assigné à ce service
    if service.artisan != professionnel:
        return Response({'error': 'Vous n\'êtes pas autorisé à modifier ce service.'}, status=403)

    # Récupère et valide le statut
    statut = request.data.get('statut')
    if statut not in ['en_attente', 'accepte', 'refuse']:
        return Response({'error': 'Statut invalide. Choisissez entre: en_attente, accepte, refuse.'}, status=400)

    # Mise à jour
    service.statut = statut
    service.save()
    return Response({'message': f'Statut du service mis à jour en \"{statut}\".'}, status=200)




@api_view(['POST'])
@permission_classes([IsAuthenticated])
def creer_publication(request):
    user = request.user

    if user.type_utilisateur != 'artisan':
        return Response({'error': 'Seuls les professionnels peuvent publier.'}, status=403)

    try:
        professionnel = ProfessionnelProfile.objects.get(utilisateur=user)
    except ProfessionnelProfile.DoesNotExist:
        return Response({'error': 'Profil professionnel introuvable.'}, status=404)

    serializer = PublicationSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(utilisateur=user, professionnel=professionnel)  # ✅ on les injecte ici
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)



@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def modifier_publication(request, id):
    from .models import Publication
    try:
        publication = Publication.objects.get(pk=id)
    except Publication.DoesNotExist:
        return Response({'error': 'Publication introuvable'}, status=404)

    # ✅ Vérifie que c’est l’auteur OU un admin
    if request.user != publication.utilisateur and not request.user.is_staff:
        return Response({'error': 'Vous n\'avez pas la permission de modifier cette publication.'}, status=403)

    # ✅ On autorise uniquement certains champs
    champs_autorises = ['description', 'image']
    data_filtrée = {champ: request.data[champ] for champ in champs_autorises if champ in request.data}

    serializer = PublicationSerializer(publication, data=data_filtrée, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)



@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def supprimer_publication(request, id):
    from .models import Publication
    try:
        publication = Publication.objects.get(pk=id)
    except Publication.DoesNotExist:
        return Response({'error': 'Publication introuvable'}, status=404)

    if request.user != publication.utilisateur and not request.user.is_staff:
        return Response({'error': 'Vous n\'avez pas la permission de supprimer cette publication.'}, status=403)

    publication.delete()
    return Response({'message': 'Publication supprimée avec succès.'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mes_publications(request):
    from .models import Publication
    from .serializers import PublicationSerializer

    publications = Publication.objects.filter(utilisateur=request.user).order_by('-date_publication')
    serializer = PublicationSerializer(publications, many=True)
    return Response(serializer.data)




@api_view(['GET'])
@permission_classes([AllowAny])
def liste_publications(request):
    from .models import Publication
    publications = Publication.objects.all().order_by('-date_publication')
    serializer = PublicationSerializer(publications, many=True)
    return Response(serializer.data)



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def aimer_publication(request, id):
    from .models import Publication
    try:
        publication = Publication.objects.get(pk=id)
    except Publication.DoesNotExist:
        return Response({'error': 'Publication introuvable'}, status=404)

    publication.aime.add(request.user)
    return Response({'message': 'Vous avez aimé cette publication.'})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def commenter_publication(request, id):
    from .models import Publication, Commentaire
    from .serializers import CommentaireSerializer

    try:
        publication = Publication.objects.get(pk=id)
    except Publication.DoesNotExist:
        return Response({'error': 'Publication introuvable'}, status=404)

    contenu = request.data.get('contenu')
    if not contenu:
        return Response({'error': 'Le commentaire est vide.'}, status=400)

    commentaire = Commentaire.objects.create(
        publication=publication,
        auteur=request.user,
        contenu=contenu
    )

    serializer = CommentaireSerializer(commentaire)
    return Response(serializer.data, status=201)





from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

@api_view(['POST'])
def login_view(request):
    telephone = request.data.get('telephone')
    password = request.data.get('password')

    user = authenticate(username=telephone, password=password)
    if user is not None:
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'is_admin': user.is_staff
        })
    return Response({'detail': 'Identifiants invalides'}, status=401)




from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

class CheckAuthView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"message": "Authenticated"}, status=200)
