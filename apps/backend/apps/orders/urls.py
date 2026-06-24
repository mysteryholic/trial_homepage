from django.urls import path
from .views import CartItemDetailView, CartItemView, CartView, CheckoutView, OrderListView

urlpatterns = [
    path("cart", CartView.as_view(), name="cart"),
    path("cart/items", CartItemView.as_view(), name="cart-items"),
    path("cart/items/<int:pk>", CartItemDetailView.as_view(), name="cart-item-detail"),
    path("checkout", CheckoutView.as_view(), name="checkout"),
    path("orders", OrderListView.as_view(), name="orders"),
]

