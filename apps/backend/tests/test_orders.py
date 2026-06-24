import pytest
from rest_framework.test import APIClient
from apps.catalog.models import ProductVariant
from apps.orders.models import Cart, CartItem
from apps.orders.services import StubPaymentGateway, checkout_cart


@pytest.mark.django_db
def test_cart_rejects_quantity_above_stock(product):
    variant = ProductVariant.objects.get(product=product)
    response = APIClient().post(
        "/api/cart/items",
        {"variant_id": variant.id, "quantity": 99},
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_checkout_service_creates_paid_order_and_reduces_stock(product, user):
    variant = ProductVariant.objects.get(product=product)
    cart = Cart.objects.create(user=user)
    CartItem.objects.create(cart=cart, variant=variant, quantity=2)
    order = checkout_cart(
        cart=cart,
        payload={
            "customer_name": "테스터",
            "customer_email": "test@example.com",
            "customer_phone": "010-0000-0000",
            "postal_code": "00000",
            "address1": "서울시 테스트로 1",
            "address2": "",
        },
        gateway=StubPaymentGateway(),
    )
    variant.refresh_from_db()
    cart.refresh_from_db()
    assert order.status == "paid"
    assert order.total_amount == 30000
    assert variant.stock_qty == 8
    assert cart.is_active is False


@pytest.mark.django_db
def test_checkout_api_validates_email(product):
    client = APIClient()
    variant = ProductVariant.objects.get(product=product)
    client.post("/api/cart/items", {"variant_id": variant.id, "quantity": 1}, format="json")
    response = client.post(
        "/api/checkout",
        {
            "customer_name": "테스터",
            "customer_email": "not-an-email",
            "customer_phone": "010",
            "postal_code": "00000",
            "address1": "서울",
        },
        format="json",
    )
    assert response.status_code == 400
    assert response.json()["error"]["status"] == 400

