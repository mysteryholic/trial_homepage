from django.contrib.auth import login, logout
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import permissions, status
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .serializers import LoginSerializer, UserSerializer


@extend_schema(
    responses=inline_serializer(
        name="CsrfResponse", fields={"csrfToken": serializers.CharField()}
    )
)
@api_view(["GET"])
@ensure_csrf_cookie
def csrf(request):
    return Response({"csrfToken": get_token(request)})


@extend_schema(request=LoginSerializer, responses=UserSerializer)
@api_view(["POST"])
def login_view(request):
    serializer = LoginSerializer(data=request.data, context={"request": request})
    serializer.is_valid(raise_exception=True)
    login(request, serializer.validated_data["user"])
    return Response(UserSerializer(request.user).data)


@extend_schema(request=None, responses={204: None})
@api_view(["POST"])
def logout_view(request):
    logout(request)
    return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(responses=UserSerializer)
@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def me(request):
    return Response(UserSerializer(request.user).data)
