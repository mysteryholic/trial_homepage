from dataclasses import dataclass
from django.db import transaction
from rest_framework.exceptions import ValidationError
from .models import Cart, Order, OrderItem


def get_or_create_cart(request) -> Cart:
    if not request.session.session_key:
        request.session.create()
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user, is_active=True)
        anonymous = Cart.objects.filter(session_key=request.session.session_key, is_active=True).exclude(pk=cart.pk).first()
        if anonymous:
            for item in anonymous.items.all():
                existing = cart.items.filter(variant=item.variant).first()
                if existing:
                    existing.quantity += item.quantity
                    existing.save(update_fields=["quantity"])
                else:
                    item.cart = cart
                    item.save(update_fields=["cart"])
            anonymous.delete()
        return cart
    cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key, is_active=True, user=None)
    return cart


class PaymentGateway:
    def charge(self, *, order: Order) -> str:
        raise NotImplementedError


@dataclass
class StubPaymentGateway(PaymentGateway):
    prefix: str = "stub"

    def charge(self, *, order: Order) -> str:
        return f"{self.prefix}_{order.order_no}"


@transaction.atomic
def checkout_cart(*, cart: Cart, payload: dict, gateway: PaymentGateway) -> Order:
    items = list(cart.items.select_related("variant__product"))
    if not items:
        raise ValidationError("장바구니가 비어 있습니다.")
    for item in items:
        if item.quantity < 1 or item.quantity > item.variant.stock_qty:
            raise ValidationError(f"{item.variant.name} 재고가 부족합니다.")
    total = sum(item.line_total for item in items)
    order = Order.objects.create(
        user=cart.user,
        total_amount=total,
        status=Order.Status.PENDING,
        **payload,
    )
    for item in items:
        OrderItem.objects.create(
            order=order,
            variant=item.variant,
            product_name=item.variant.product.name,
            option_name=item.variant.name,
            quantity=item.quantity,
            unit_price=item.variant.selling_price,
        )
        item.variant.stock_qty -= item.quantity
        item.variant.save(update_fields=["stock_qty"])
    order.payment_reference = gateway.charge(order=order)
    order.status = Order.Status.PAID
    order.save(update_fields=["payment_reference", "status", "updated_at"])
    cart.is_active = False
    cart.save(update_fields=["is_active", "updated_at"])
    return order

