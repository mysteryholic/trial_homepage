import pytest
from django.contrib.auth import get_user_model
from apps.catalog.models import Category, Product, ProductVariant


@pytest.fixture
def user(db):
    return get_user_model().objects.create_user(
        username="customer-test", email="customer-test@example.com", password="test-pass-123"
    )


@pytest.fixture
def product(db):
    category = Category.objects.create(name="테스트 카테고리", slug="test-category")
    product = Product.objects.create(
        category=category,
        name="테스트 상품",
        slug="test-product",
        product_type=Product.ProductType.STANDARD,
        short_description="테스트 설명",
        price=15000,
    )
    ProductVariant.objects.create(
        product=product,
        sku="TEST-001",
        name="기본 옵션",
        stock_qty=10,
    )
    return product

