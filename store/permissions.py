from rest_framework import permissions
from rest_framework.permissions import SAFE_METHODS


class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        else:
            return bool(request.user and request.user.is_staff)

class FullDjangoModelPermissions(permissions.DjangoModelPermissions):
    def __init__(self):
        self.perms_map['GET'] =  ['%(app_label)s.view_%(model_name)s']

class ViewOrderHistoryPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.has('store.view_history')
