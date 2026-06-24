from django.utils import timezone
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import serializers


@extend_schema(
    responses=inline_serializer(
        name="HealthResponse",
        fields={
            "status": serializers.CharField(),
            "service": serializers.CharField(),
            "time": serializers.DateTimeField(),
        },
    )
)
@api_view(["GET"])
def health(request):
    return Response({"status": "ok", "service": "webshop-api", "time": timezone.now()})
