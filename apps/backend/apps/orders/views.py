from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import CartItem, Order
from .serializers import CartItemSerializer, CartSerializer, CheckoutSerializer, OrderSerializer
from .services import StubPaymentGateway, checkout_cart, get_or_create_cart


class CartView(APIView):
    @extend_schema(responses=CartSerializer)
    def get(self, request):
        return Response(CartSerializer(get_or_create_cart(request)).data)


class CartItemView(APIView):
    @extend_schema(request=CartItemSerializer, responses=CartSerializer)
    def post(self, request):
        cart = get_or_create_cart(request)
        serializer = CartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        variant = serializer.validated_data["variant"]
        quantity = serializer.validated_data["quantity"]
        if quantity > variant.stock_qty:
            return Response({"quantity": ["재고가 부족합니다."]}, status=status.HTTP_400_BAD_REQUEST)
        item, created = CartItem.objects.get_or_create(cart=cart, variant=variant, defaults={"quantity": quantity})
        if not created:
            item.quantity = min(item.quantity + quantity, variant.stock_qty)
            item.save(update_fields=["quantity"])
        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)


class CartItemDetailView(APIView):
    @extend_schema(request=CartItemSerializer, responses=CartSerializer)
    def patch(self, request, pk):
        cart = get_or_create_cart(request)
        item = generics.get_object_or_404(CartItem, pk=pk, cart=cart)
        serializer = CartItemSerializer(item, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        quantity = serializer.validated_data.get("quantity", item.quantity)
        if quantity > item.variant.stock_qty:
            return Response({"quantity": ["재고가 부족합니다."]}, status=status.HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response(CartSerializer(cart).data)

    @extend_schema(responses=CartSerializer)
    def delete(self, request, pk):
        cart = get_or_create_cart(request)
        item = generics.get_object_or_404(CartItem, pk=pk, cart=cart)
        item.delete()
        return Response(CartSerializer(cart).data)


class CheckoutView(APIView):
    @extend_schema(request=CheckoutSerializer, responses=OrderSerializer)
    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart = get_or_create_cart(request)
        order = checkout_cart(
            cart=cart,
            payload=serializer.validated_data,
            gateway=StubPaymentGateway(),
        )
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("items")
