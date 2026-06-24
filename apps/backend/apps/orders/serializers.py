from typing import Any
from rest_framework import serializers
from apps.catalog.models import ProductVariant
from apps.catalog.serializers import ProductVariantSerializer
from .models import Cart, CartItem, Order, OrderItem


class CartItemSerializer(serializers.ModelSerializer):
    variant = ProductVariantSerializer(read_only=True)
    variant_id = serializers.PrimaryKeyRelatedField(
        source="variant", queryset=ProductVariant.objects.filter(is_active=True), write_only=True
    )
    product = serializers.SerializerMethodField()
    line_total = serializers.IntegerField(read_only=True)

    class Meta:
        model = CartItem
        fields = ["id", "variant", "variant_id", "product", "quantity", "line_total"]

    def get_product(self, obj) -> dict[str, Any]:
        product = obj.variant.product
        media = product.primary_media
        return {
            "name": product.name,
            "slug": product.slug,
            "image": media.file.url if media and media.file else None,
        }

    def validate_quantity(self, value):
        if value < 1 or value > 99:
            raise serializers.ValidationError("수량은 1~99 사이여야 합니다.")
        return value


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_amount = serializers.SerializerMethodField()
    total_quantity = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ["id", "items", "total_amount", "total_quantity"]

    def get_total_amount(self, obj) -> int:
        return sum(item.line_total for item in obj.items.all())

    def get_total_quantity(self, obj) -> int:
        return sum(item.quantity for item in obj.items.all())


class CheckoutSerializer(serializers.Serializer):
    customer_name = serializers.CharField(max_length=80)
    customer_email = serializers.EmailField()
    customer_phone = serializers.CharField(max_length=30)
    postal_code = serializers.CharField(max_length=12)
    address1 = serializers.CharField(max_length=200)
    address2 = serializers.CharField(max_length=200, required=False, allow_blank=True)


class OrderItemSerializer(serializers.ModelSerializer):
    line_total = serializers.IntegerField(read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "product_name", "option_name", "quantity", "unit_price", "line_total"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id", "order_no", "status", "customer_name", "customer_email",
            "total_amount", "payment_reference", "created_at", "items",
        ]
