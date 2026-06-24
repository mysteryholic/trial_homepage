from django.db import models
from wagtail.admin.panels import FieldPanel
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.fields import StreamField
from wagtail.models import Page
from .blocks import StoreContentStreamBlock


@register_setting
class SiteSetting(BaseSiteSetting):
    brand_name = models.CharField("브랜드명", max_length=100, default="포우앤코")
    announcement = models.CharField("상단 공지", max_length=200, blank=True)
    instagram_url = models.URLField("Instagram", blank=True)
    customer_center_phone = models.CharField("고객센터", max_length=30, blank=True)
    business_info = models.TextField("사업자 정보", blank=True)

    panels = [
        FieldPanel("brand_name"),
        FieldPanel("announcement"),
        FieldPanel("instagram_url"),
        FieldPanel("customer_center_phone"),
        FieldPanel("business_info"),
    ]


class StorePageMixin(models.Model):
    body = StreamField(StoreContentStreamBlock(), blank=True, use_json_field=True, verbose_name="페이지 블록")
    content_panels = Page.content_panels + [
        FieldPanel("body", help_text="블록을 추가하고 드래그해 순서를 바꾼 뒤 미리보기로 확인하세요."),
    ]

    class Meta:
        abstract = True


class HomePage(StorePageMixin, Page):
    max_count = 1
    subpage_types = ["shop_cms.CategoryLandingPage", "shop_cms.PromoPage"]
    template = "cms/home_page.html"


class CategoryLandingPage(StorePageMixin, Page):
    category = models.ForeignKey(
        "catalog.Category", related_name="landing_pages", on_delete=models.PROTECT, null=True, blank=True
    )
    content_panels = StorePageMixin.content_panels + [FieldPanel("category")]
    parent_page_types = ["shop_cms.HomePage"]
    template = "cms/category_landing_page.html"


class PromoPage(StorePageMixin, Page):
    starts_at = models.DateTimeField("시작", null=True, blank=True)
    ends_at = models.DateTimeField("종료", null=True, blank=True)
    content_panels = StorePageMixin.content_panels + [FieldPanel("starts_at"), FieldPanel("ends_at")]
    parent_page_types = ["shop_cms.HomePage"]
    template = "cms/promo_page.html"

