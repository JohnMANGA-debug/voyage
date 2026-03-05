from rest_framework.permissions import BasePermission


class IsClient(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.type == 'CLIENT'


class IsAgence(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.type == 'AGENCE'


class IsAgent(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.type == 'AGENT'


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.type == 'ADMIN'


class IsAgenceOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.type in ['AGENCE', 'ADMIN']


class IsAgenceActive(BasePermission):
    message = 'Votre agence doit être validée et active.'
    def has_permission(self, request, view):
        if not request.user.is_authenticated or request.user.type != 'AGENCE':
            return False
        try:
            return request.user.agence.statut_kyc == 'VALIDE'
        except Exception:
            return False
            