from django.db.models import Count, Q
from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import Category, Product, Wishlist
from .serializers import CategorySerializer, ProductDetailSerializer, ProductListSerializer


class CategoryListView(generics.ListAPIView):
    serializer_class = CategorySerializer
    pagination_class = None

    def get_queryset(self):
        return Category.objects.filter(is_active=True).annotate(
            product_count=Count("products", filter=Q(products__is_active=True))
        )


class ProductListView(generics.ListAPIView):
    serializer_class = ProductListSerializer

    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True).select_related("category").prefetch_related("media", "variants")
        category = self.request.query_params.get("category")
        search = self.request.query_params.get("search")
        featured = self.request.query_params.get("featured")
        best = self.request.query_params.get("best")
        ordering = self.request.query_params.get("ordering", "-created_at")
        allowed_ordering = {"price", "-price", "name", "-created_at"}
        if category:
            queryset = queryset.filter(category__slug=category)
        if search:
            queryset = queryset.filter(Q(name__icontains=search) | Q(short_description__icontains=search))
        if featured == "true":
            queryset = queryset.filter(is_featured=True)
        if best == "true":
            queryset = queryset.filter(is_best=True)
        return queryset.order_by(ordering if ordering in allowed_ordering else "-created_at")


class ProductDetailView(generics.RetrieveAPIView):
    serializer_class = ProductDetailSerializer
    lookup_field = "slug"
    queryset = Product.objects.filter(is_active=True).select_related("category").prefetch_related("media", "variants")


class WishlistView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ProductListSerializer

    @extend_schema(responses=ProductListSerializer(many=True))
    def get(self, request):
        products = Product.objects.filter(wishlisted_by__user=request.user, is_active=True).select_related("category").prefetch_related("media", "variants")
        return Response(ProductListSerializer(products, many=True, context={"request": request}).data)

    @extend_schema(request={"application/json": {"type": "object", "properties": {"product_slug": {"type": "string"}}}})
    def post(self, request):
        product = generics.get_object_or_404(Product, slug=request.data.get("product_slug"), is_active=True)
        Wishlist.objects.get_or_create(user=request.user, product=product)
        return Response({"product_slug": product.slug, "wishlisted": True}, status=status.HTTP_201_CREATED)

    @extend_schema(request={"application/json": {"type": "object", "properties": {"product_slug": {"type": "string"}}}}, responses={204: None})
    def delete(self, request):
        Wishlist.objects.filter(user=request.user, product__slug=request.data.get("product_slug")).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
