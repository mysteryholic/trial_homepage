from pathlib import Path
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.snippets.models import register_snippet


def validate_product_file(value) -> None:
    suffix = Path(value.name).suffix.lower()
    allowed = settings.ALLOWED_IMAGE_EXTENSIONS | settings.ALLOWED_VIDEO_EXTENSIONS
    if suffix not in allowed:
        raise ValidationError("허용되지 않은 파일 형식입니다.")
    if value.size > settings.MAX_UPLOAD_SIZE:
        raise ValidationError("파일은 20MB 이하만 업로드할 수 있습니다.")


@register_snippet
class Category(models.Model):
    name = models.CharField("카테고리명", max_length=100)
    slug = models.SlugField("슬러그", unique=True, help_text="URL에 쓰이는 영문 식별자입니다.")
    description = models.TextField("설명", blank=True)
    sort_order = models.PositiveIntegerField("정렬 순서", default=0)
    is_active = models.BooleanField("노출", default=True)

    panels = [
        FieldPanel("name"),
        FieldPanel("slug"),
        FieldPanel("description"),
        MultiFieldPanel([FieldPanel("sort_order"), FieldPanel("is_active")], heading="전시 설정"),
    ]

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "카테고리"
        verbose_name_plural = "카테고리"

    def __str__(self) -> str:
        return self.name


@register_snippet
class Product(models.Model):
    class ProductType(models.TextChoices):
        STANDARD = "standard", "일반 상품"
        OPTIONS = "options", "옵션 상품"
        SET = "set", "세트 상품"
        CUSTOM = "custom", "커스텀 상품"

    category = models.ForeignKey(Category, related_name="products", on_delete=models.PROTECT)
    name = models.CharField("상품명", max_length=180)
    slug = models.SlugField("슬러그", unique=True)
    product_type = models.CharField("상품 유형", max_length=20, choices=ProductType.choices)
    short_description = models.CharField("한 줄 설명", max_length=240, blank=True)
    description = models.TextField("상세 설명", blank=True)
    price = models.PositiveIntegerField("판매가")
    compare_at_price = models.PositiveIntegerField("소비자가", null=True, blank=True)
    is_active = models.BooleanField("판매/노출", default=True)
    is_best = models.BooleanField("베스트 상품", default=False)
    is_featured = models.BooleanField("추천 상품", default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    panels = [
        MultiFieldPanel([FieldPanel("name"), FieldPanel("slug"), FieldPanel("category")], heading="기본 정보"),
        MultiFieldPanel(
            [FieldPanel("product_type"), FieldPanel("price"), FieldPanel("compare_at_price")],
            heading="판매 정보",
        ),
        FieldPanel("short_description"),
        FieldPanel("description"),
        MultiFieldPanel(
            [FieldPanel("is_active"), FieldPanel("is_best"), FieldPanel("is_featured")],
            heading="전시 설정",
        ),
    ]

    class Meta:
        ordering = ["-is_best", "-created_at"]
        verbose_name = "상품"
        verbose_name_plural = "상품"

    def __str__(self) -> str:
        return self.name

    @property
    def primary_media(self):
        return self.media.filter(is_primary=True).first() or self.media.first()


class ProductVariant(models.Model):
    product = models.ForeignKey(Product, related_name="variants", on_delete=models.CASCADE)
    sku = models.CharField("SKU", max_length=80, unique=True)
    name = models.CharField("옵션명", max_length=120, help_text="예: 크림 / M")
    options = models.JSONField("옵션 값", default=dict, blank=True)
    stock_qty = models.PositiveIntegerField("재고", default=0)
    price_override = models.PositiveIntegerField("옵션 판매가", null=True, blank=True)
    is_active = models.BooleanField("판매", default=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "상품 옵션"
        verbose_name_plural = "상품 옵션"

    def __str__(self) -> str:
        return f"{self.product.name} / {self.name}"

    @property
    def selling_price(self) -> int:
        return self.price_override if self.price_override is not None else self.product.price


class ProductMedia(models.Model):
    class MediaType(models.TextChoices):
        IMAGE = "image", "이미지"
        VIDEO = "video", "비디오 파일"
        YOUTUBE = "youtube", "YouTube"

    product = models.ForeignKey(Product, related_name="media", on_delete=models.CASCADE)
    media_type = models.CharField("미디어 유형", max_length=20, choices=MediaType.choices)
    file = models.FileField("파일", upload_to="products/%Y/%m/", validators=[validate_product_file], blank=True)
    youtube_url = models.URLField("YouTube URL", blank=True)
    alt_text = models.CharField("대체 텍스트", max_length=180, blank=True)
    is_primary = models.BooleanField("대표 미디어", default=False)
    sort_order = models.PositiveIntegerField("정렬", default=0)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "상품 미디어"
        verbose_name_plural = "상품 미디어"

    def clean(self):
        super().clean()
        if self.media_type == self.MediaType.YOUTUBE and not self.youtube_url:
            raise ValidationError({"youtube_url": "YouTube URL을 입력해 주세요."})
        if self.media_type != self.MediaType.YOUTUBE and not self.file:
            raise ValidationError({"file": "이미지 또는 비디오 파일을 선택해 주세요."})

    def __str__(self) -> str:
        return f"{self.product.name} - {self.get_media_type_display()}"


class Wishlist(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="wishlist_items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name="wishlisted_by", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "product"], name="unique_wishlist_item")
        ]
