from typing import Any, Optional
from rest_framework import serializers
from .models import Category, Product, ProductMedia, ProductVariant


class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description", "product_count"]


class ProductMediaSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = ProductMedia
        fields = ["id", "media_type", "url", "youtube_url", "alt_text", "is_primary"]

    def get_url(self, obj) -> Optional[str]:
        if not obj.file:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(obj.file.url) if request else obj.file.url


class ProductVariantSerializer(serializers.ModelSerializer):
    selling_price = serializers.IntegerField(read_only=True)

    class Meta:
        model = ProductVariant
        fields = ["id", "sku", "name", "options", "stock_qty", "selling_price"]


class ProductListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    primary_image = serializers.SerializerMethodField()
    has_options = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id", "name", "slug", "product_type", "short_description", "price",
            "compare_at_price", "is_best", "is_featured", "category", "primary_image",
            "has_options",
        ]

    def get_primary_image(self, obj) -> Optional[dict[str, Any]]:
        media = obj.primary_media
        if not media:
            return None
        return ProductMediaSerializer(media, context=self.context).data

    def get_has_options(self, obj) -> bool:
        return obj.variants.count() > 1


class ProductDetailSerializer(ProductListSerializer):
    media = ProductMediaSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)

    class Meta(ProductListSerializer.Meta):
        fields = ProductListSerializer.Meta.fields + ["description", "media", "variants"]
