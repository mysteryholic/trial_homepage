from rest_framework.permissions import BasePermission


class IsMediaOperator(BasePermission):
    message = "미디어 관리 권한이 필요합니다."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.is_superuser or request.user.groups.filter(name__in=["editor", "operations"]).exists()

