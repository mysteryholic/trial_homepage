import uuid
from django.conf import settings
from django.db import models
from wagtail.snippets.models import register_snippet


class Address(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="addresses", on_delete=models.CASCADE, null=True, blank=True)
    recipient = models.CharField("받는 분", max_length=80)
    phone = models.CharField("연락처", max_length=30)
    postal_code = models.CharField("우편번호", max_length=12)
    address1 = models.CharField("기본 주소", max_length=200)
    address2 = models.CharField("상세 주소", max_length=200, blank=True)
    is_default = models.BooleanField("기본 배송지", default=False)

    def __str__(self) -> str:
        return f"{self.recipient} / {self.address1}"


class Cart(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="carts", on_delete=models.CASCADE, null=True, blank=True)
    session_key = models.CharField(max_length=40, blank=True, db_index=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Cart {self.pk}"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name="items", on_delete=models.CASCADE)
    variant = models.ForeignKey("catalog.ProductVariant", related_name="cart_items", on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["cart", "variant"], name="unique_cart_variant")
        ]

    @property
    def line_total(self) -> int:
        return self.variant.selling_price * self.quantity


@register_snippet
class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "결제 대기"
        PAID = "paid", "결제 완료"
        PREPARING = "preparing", "상품 준비"
        SHIPPED = "shipped", "배송 중"
        COMPLETED = "completed", "구매 확정"
        CANCELLED = "cancelled", "취소"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="orders", on_delete=models.SET_NULL, null=True, blank=True)
    order_no = models.CharField("주문번호", max_length=32, unique=True, editable=False)
    status = models.CharField("상태", max_length=20, choices=Status.choices, default=Status.PENDING)
    customer_name = models.CharField("주문자", max_length=80)
    customer_email = models.EmailField("이메일")
    customer_phone = models.CharField("연락처", max_length=30)
    postal_code = models.CharField("우편번호", max_length=12)
    address1 = models.CharField("기본 주소", max_length=200)
    address2 = models.CharField("상세 주소", max_length=200, blank=True)
    total_amount = models.PositiveIntegerField("총 결제액")
    payment_reference = models.CharField("결제 참조", max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "주문"
        verbose_name_plural = "주문"

    def save(self, *args, **kwargs):
        if not self.order_no:
            self.order_no = f"POW-{uuid.uuid4().hex[:10].upper()}"
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.order_no


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    variant = models.ForeignKey("catalog.ProductVariant", related_name="order_items", on_delete=models.PROTECT)
    product_name = models.CharField(max_length=180)
    option_name = models.CharField(max_length=120, blank=True)
    quantity = models.PositiveIntegerField()
    unit_price = models.PositiveIntegerField()

    @property
    def line_total(self) -> int:
        return self.unit_price * self.quantity

