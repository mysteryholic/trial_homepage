from django.contrib import admin
from .models import Category, Product, ProductMedia, ProductVariant, Wishlist


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 0


class ProductMediaInline(admin.TabularInline):
    model = ProductMedia
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "price", "is_active", "is_best"]
    list_filter = ["category", "product_type", "is_active", "is_best"]
    search_fields = ["name", "slug"]
    inlines = [ProductVariantInline, ProductMediaInline]


admin.site.register(Category)
admin.site.register(Wishlist)

