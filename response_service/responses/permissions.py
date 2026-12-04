from rest_framework.permissions import BasePermission


class IsEngineer(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.auth.get('role') == 'engineer'
        )


class IsEngineerOrFarmer(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.auth.get('role') in ['engineer', 'farmer']
        )