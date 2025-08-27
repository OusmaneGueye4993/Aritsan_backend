from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdmin(BasePermission):
    """
    Autorise uniquement les administrateurs.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_staff


class IsClient(BasePermission):
    """
    Autorise uniquement les utilisateurs de type client.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.type_utilisateur == 'client'


class IsProfessionnel(BasePermission):
    """
    Autorise uniquement les utilisateurs de type professionnel.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.type_utilisateur == 'professionnel'


class IsOwnerOrAdmin(BasePermission):
    """
    Autorise un utilisateur à agir sur son propre compte OU s’il est admin.
    """
    def has_object_permission(self, request, view, obj):
        return obj == request.user or request.user.is_staff


class IsRendezVousParticipant(BasePermission):
    """
    Seuls le client ou le professionnel concernés par le rendez-vous peuvent y accéder.
    """
    def has_object_permission(self, request, view, obj):
        utilisateur = request.user
        return (
            obj.client.utilisateur == utilisateur or
            obj.professionnel.utilisateur == utilisateur or
            utilisateur.is_staff
        )
