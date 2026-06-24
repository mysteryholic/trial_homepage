import pytest
from rest_framework.test import APIClient
from apps.catalog.models import ProductVariant


@pytest.mark.django_db
def test_variant_uses_product_price(product):
    variant = ProductVariant.objects.get(product=product)
    assert variant.selling_price == 15000


@pytest.mark.django_db
def test_catalog_api_filters_products(product):
    response = APIClient().get("/api/catalog/products", {"category": "test-category"})
    assert response.status_code == 200
    assert response.json()["results"][0]["slug"] == "test-product"


@pytest.mark.django_db
def test_product_detail_exposes_variants(product):
    response = APIClient().get("/api/catalog/products/test-product")
    assert response.status_code == 200
    assert response.json()["variants"][0]["stock_qty"] == 10

