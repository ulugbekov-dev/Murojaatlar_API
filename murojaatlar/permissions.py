from rest_framework.permissions import SAFE_METHODS, BasePermission


class AdminYokiOqish(BasePermission):
    message = "Bu amal faqat admin uchun."

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or request.user.is_staff
