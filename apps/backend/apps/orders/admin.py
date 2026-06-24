from django.contrib import admin
from .models import Address, Cart, CartItem, Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ["product_name", "option_name", "quantity", "unit_price"]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["order_no", "customer_name", "status", "total_amount", "created_at"]
    list_filter = ["status"]
    search_fields = ["order_no", "customer_name", "customer_email"]
    inlines = [OrderItemInline]


admin.site.register(Address)
admin.site.register(Cart)
admin.site.register(CartItem)
