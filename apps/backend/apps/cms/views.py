from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view
from rest_framework.response import Response
from wagtail.models import Page
from .serializers import serialize_page


@extend_schema(responses=OpenApiTypes.OBJECT)
@api_view(["GET"])
def page_detail(request, slug):
    page = get_object_or_404(Page.objects.live().public().specific(), slug=slug)
    return Response(serialize_page(page, request))
