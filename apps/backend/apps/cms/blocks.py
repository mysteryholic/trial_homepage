from wagtail import blocks
from wagtail.documents.blocks import DocumentChooserBlock
from wagtail.embeds.blocks import EmbedBlock
from wagtail.images.blocks import ImageChooserBlock
from wagtail.snippets.blocks import SnippetChooserBlock
from apps.catalog.models import Category


class PreviewableStructBlock(blocks.StructBlock):
    preview_template = "cms/blocks/preview.html"

    def get_preview_context(self, value, parent_context=None):
        context = super().get_preview_context(value, parent_context=parent_context)
        context["block_template"] = self.meta.template
        return context


class HeroBannerBlock(PreviewableStructBlock):
    eyebrow = blocks.CharBlock(required=False, label="작은 제목")
    title = blocks.CharBlock(label="큰 제목", help_text="첫 화면에서 가장 먼저 보이는 핵심 문구입니다.")
    subtitle = blocks.TextBlock(required=False, label="설명")
    image = ImageChooserBlock(required=False, label="배경 이미지")
    button_label = blocks.CharBlock(required=False, label="버튼 문구")
    button_url = blocks.URLBlock(required=False, label="버튼 링크")

    class Meta:
        label = "히어로 배너"
        icon = "image"
        template = "cms/blocks/hero_banner.html"


class SectionTitleBlock(PreviewableStructBlock):
    title = blocks.CharBlock(label="섹션 제목")
    subtitle = blocks.CharBlock(required=False, label="보조 문구")
    align = blocks.ChoiceBlock(choices=[("left", "왼쪽"), ("center", "가운데")], default="left", label="정렬")

    class Meta:
        label = "섹션 제목"
        icon = "title"
        template = "cms/blocks/section_title.html"


class RichTextBlock(blocks.RichTextBlock):
    preview_template = "cms/blocks/preview.html"

    class Meta:
        label = "본문 텍스트"
        icon = "doc-full"
        template = "cms/blocks/rich_text.html"
        features = ["h2", "h3", "bold", "italic", "ol", "ul", "link"]


class ImageBlock(PreviewableStructBlock):
    image = ImageChooserBlock(label="이미지")
    caption = blocks.CharBlock(required=False, label="캡션")
    full_width = blocks.BooleanBlock(required=False, default=False, label="전체 너비")

    class Meta:
        label = "이미지"
        icon = "image"
        template = "cms/blocks/image.html"


class ProductGridBlock(PreviewableStructBlock):
    title = blocks.CharBlock(required=False, label="그리드 제목")
    category = SnippetChooserBlock(Category, required=False, label="카테고리")
    limit = blocks.IntegerBlock(default=4, min_value=1, max_value=12, label="노출 상품 수")
    best_only = blocks.BooleanBlock(required=False, default=False, label="베스트 상품만")

    class Meta:
        label = "상품 그리드"
        icon = "list-ul"
        template = "cms/blocks/product_grid.html"


class CategoryTabsBlock(PreviewableStructBlock):
    categories = blocks.ListBlock(
        SnippetChooserBlock(Category),
        min_num=1,
        label="탭 카테고리",
        help_text="사용자가 빠르게 이동할 카테고리를 순서대로 추가하세요.",
    )

    class Meta:
        label = "카테고리 탭"
        icon = "tag"
        template = "cms/blocks/category_tabs.html"


class PromoCardBlock(PreviewableStructBlock):
    title = blocks.CharBlock(label="프로모션 제목")
    text = blocks.TextBlock(required=False, label="설명")
    image = ImageChooserBlock(required=False, label="이미지")
    badge = blocks.CharBlock(required=False, label="배지")
    link_url = blocks.URLBlock(required=False, label="링크")

    class Meta:
        label = "프로모션 카드"
        icon = "pick"
        template = "cms/blocks/promo_card.html"


class VideoFileBlock(PreviewableStructBlock):
    video = DocumentChooserBlock(label="업로드 비디오", help_text="MP4/WebM 파일을 문서 라이브러리에서 선택하세요.")
    caption = blocks.CharBlock(required=False, label="설명")

    class Meta:
        label = "업로드 비디오"
        icon = "media"
        template = "cms/blocks/video_file.html"


class YouTubeEmbedBlock(PreviewableStructBlock):
    video = EmbedBlock(label="YouTube URL", help_text="공개 YouTube 영상 URL을 붙여 넣으세요.")
    caption = blocks.CharBlock(required=False, label="설명")

    class Meta:
        label = "YouTube 영상"
        icon = "media"
        template = "cms/blocks/youtube_embed.html"


class ReviewCardBlock(blocks.StructBlock):
    image = ImageChooserBlock(required=False, label="후기 사진")
    author = blocks.CharBlock(label="작성자")
    text = blocks.TextBlock(label="후기")
    rating = blocks.IntegerBlock(default=5, min_value=1, max_value=5, label="별점")


class ReviewGalleryBlock(PreviewableStructBlock):
    title = blocks.CharBlock(default="포토 리뷰", label="제목")
    reviews = blocks.ListBlock(ReviewCardBlock(), min_num=1, label="리뷰")

    class Meta:
        label = "리뷰 갤러리"
        icon = "group"
        template = "cms/blocks/review_gallery.html"


class FAQItemBlock(blocks.StructBlock):
    question = blocks.CharBlock(label="질문")
    answer = blocks.TextBlock(label="답변")


class FAQAccordionBlock(PreviewableStructBlock):
    title = blocks.CharBlock(default="자주 묻는 질문", label="제목")
    items = blocks.ListBlock(FAQItemBlock(), min_num=1, label="질문 목록")

    class Meta:
        label = "FAQ 아코디언"
        icon = "help"
        template = "cms/blocks/faq_accordion.html"


class SocialLinkBlock(blocks.StructBlock):
    label = blocks.CharBlock(label="채널명")
    url = blocks.URLBlock(label="URL")


class InstagramLinksBlock(PreviewableStructBlock):
    title = blocks.CharBlock(default="Instagram", label="제목")
    handle = blocks.CharBlock(required=False, label="계정명")
    links = blocks.ListBlock(SocialLinkBlock(), min_num=1, label="SNS 링크")

    class Meta:
        label = "Instagram / SNS"
        icon = "site"
        template = "cms/blocks/instagram_links.html"


class SpacerBlock(blocks.StructBlock):
    size = blocks.ChoiceBlock(
        choices=[("sm", "작게"), ("md", "보통"), ("lg", "크게")],
        default="md",
        label="간격",
    )

    class Meta:
        label = "여백"
        icon = "arrows-up-down"
        template = "cms/blocks/spacer.html"
        preview_template = "cms/blocks/preview.html"


class ColumnContentBlock(blocks.StreamBlock):
    heading = blocks.CharBlock(label="제목")
    text = blocks.TextBlock(label="텍스트")
    image = ImageChooserBlock(label="이미지")
    button = blocks.StructBlock([
        ("label", blocks.CharBlock(label="버튼 문구")),
        ("url", blocks.URLBlock(label="URL")),
    ], label="버튼")


class TwoColumnBlock(PreviewableStructBlock):
    left = ColumnContentBlock(label="왼쪽 열")
    right = ColumnContentBlock(label="오른쪽 열")
    ratio = blocks.ChoiceBlock(choices=[("1-1", "1:1"), ("2-1", "2:1"), ("1-2", "1:2")], default="1-1")

    class Meta:
        label = "2열 레이아웃"
        icon = "grip"
        template = "cms/blocks/two_column.html"


class CTAButtonBlock(PreviewableStructBlock):
    label = blocks.CharBlock(label="버튼 문구")
    url = blocks.URLBlock(label="이동 URL")
    style = blocks.ChoiceBlock(
        choices=[("primary", "강조"), ("secondary", "보조"), ("outline", "외곽선")],
        default="primary",
        label="스타일",
    )
    align = blocks.ChoiceBlock(choices=[("left", "왼쪽"), ("center", "가운데"), ("right", "오른쪽")], default="center")

    class Meta:
        label = "CTA 버튼"
        icon = "link"
        template = "cms/blocks/cta_button.html"


class StoreContentStreamBlock(blocks.StreamBlock):
    hero_banner = HeroBannerBlock()
    section_title = SectionTitleBlock()
    rich_text = RichTextBlock()
    image = ImageBlock()
    product_grid = ProductGridBlock()
    category_tabs = CategoryTabsBlock()
    promo_card = PromoCardBlock()
    video_file = VideoFileBlock()
    youtube_embed = YouTubeEmbedBlock()
    review_gallery = ReviewGalleryBlock()
    faq_accordion = FAQAccordionBlock()
    instagram_links = InstagramLinksBlock()
    spacer = SpacerBlock()
    two_column = TwoColumnBlock()
    cta_button = CTAButtonBlock()

    class Meta:
        label = "페이지 콘텐츠"

