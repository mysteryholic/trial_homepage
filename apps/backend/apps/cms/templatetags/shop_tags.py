from django import template
from apps.catalog.models import Product

register = template.Library()


@register.simple_tag
def products_for_block(value):
    queryset = Product.objects.filter(is_active=True).select_related("category").prefetch_related("media")
    category = value.get("category")
    if category:
        queryset = queryset.filter(category=category)
    if value.get("best_only"):
        queryset = queryset.filter(is_best=True)
    return queryset[: value.get("limit", 4)]

