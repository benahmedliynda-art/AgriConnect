from rest_framework.permissions import BasePermission


class IsFarmer(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.auth.get('role') == 'farmer'
        )


class IsEngineer(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.auth.get('role') == 'engineer'
        )