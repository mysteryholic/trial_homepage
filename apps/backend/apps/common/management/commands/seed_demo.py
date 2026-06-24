from io import BytesIO
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image as PILImage, ImageDraw
from wagtail.images import get_image_model
from wagtail.models import GroupPagePermission, Page, Site
from apps.catalog.models import Category, Product, ProductMedia, ProductVariant
from apps.cms.models import HomePage, SiteSetting


COLORS = ["#DDE8D8", "#F4DCCF", "#D8E5EC", "#E9DFBE", "#E3D8E8"]


def image_content(title: str, color: str, size=(1200, 900)) -> ContentFile:
    image = PILImage.new("RGB", size, color)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((70, 70, size[0] - 70, size[1] - 70), radius=48, outline="#2E4B3C", width=7)
    draw.text((120, size[1] // 2), title, fill="#21302A", stroke_width=1)
    output = BytesIO()
    image.save(output, format="PNG")
    return ContentFile(output.getvalue(), name=f"{title.lower().replace(' ', '-')}.png")


class Command(BaseCommand):
    help = "데모 사용자, 권한, 상품, Wagtail 홈 페이지를 생성합니다."

    def handle(self, *args, **options):
        Page.fix_tree()
        root = Page.get_first_root_node()
        self._groups(root)
        self._users()
        categories = self._catalog()
        home = self._home(root, categories)
        Site.objects.update_or_create(
            hostname="localhost",
            defaults={"root_page": home, "port": 8000, "is_default_site": True, "site_name": "포우앤코"},
        )
        SiteSetting.objects.get_or_create(
            site=Site.objects.get(hostname="localhost"),
            defaults={
                "brand_name": "포우앤코",
                "announcement": "7만원 이상 구매 시 무료배송",
                "instagram_url": "https://instagram.com/",
                "customer_center_phone": "02-0000-0000",
                "business_info": "데모 스토어 · 실제 사업자 정보가 아닙니다.",
            },
        )
        self.stdout.write(self.style.SUCCESS("데모 데이터 생성 완료: admin / admin1234"))

    def _groups(self, root):
        editor, _ = Group.objects.get_or_create(name="editor")
        operations, _ = Group.objects.get_or_create(name="operations")
        customer, _ = Group.objects.get_or_create(name="customer")
        editor.permissions.set(
            Permission.objects.filter(
                content_type__app_label__in=["wagtailcore", "wagtailimages", "wagtaildocs", "shop_cms"],
                codename__in=[
                    "access_admin", "add_page", "change_page", "publish_page", "lock_page",
                    "unlock_page", "add_image", "change_image", "delete_image", "choose_image",
                    "add_document", "change_document", "delete_document", "choose_document",
                    "add_homesite", "change_homesite",
                ],
            )
        )
        operations.permissions.set(
            Permission.objects.filter(
                content_type__app_label__in=["catalog", "orders", "mediahub", "wagtailimages", "wagtaildocs"],
                codename__regex=r"^(add|change|view|delete|choose)_",
            )
        )
        page_permissions = Permission.objects.filter(
            content_type__app_label="wagtailcore",
            content_type__model="page",
            codename__in=["add_page", "change_page", "publish_page", "lock_page", "unlock_page"],
        )
        GroupPagePermission.objects.filter(group=editor, page=root).delete()
        GroupPagePermission.objects.bulk_create(
            [GroupPagePermission(group=editor, page=root, permission=permission) for permission in page_permissions]
        )
        return editor, operations, customer

    def _users(self):
        User = get_user_model()
        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@example.com", "is_staff": True, "is_superuser": True},
        )
        if created:
            admin.set_password("admin1234")
            admin.save()
        for username, group_name in [("editor", "editor"), ("operations", "operations"), ("customer", "customer")]:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": f"{username}@example.com", "is_staff": group_name != "customer"},
            )
            if created:
                user.set_password("demo1234")
                user.save()
            user.groups.add(Group.objects.get(name=group_name))

    def _catalog(self):
        category_data = [
            ("의류 굿즈", "apparel"),
            ("텀블러/컵 굿즈", "drinkware"),
            ("가방 굿즈", "bags"),
            ("세트 구성", "sets"),
            ("수제간식", "treats"),
        ]
        categories = []
        for index, (name, slug) in enumerate(category_data):
            category, _ = Category.objects.update_or_create(
                slug=slug,
                defaults={"name": name, "sort_order": index, "description": f"{name} 컬렉션"},
            )
            categories.append(category)

        products = [
            ("포근한 산책 스웨트셔츠", "walk-sweatshirt", 59000, 0, Product.ProductType.OPTIONS),
            ("매일 함께 텀블러", "daily-tumbler", 28000, 1, Product.ProductType.OPTIONS),
            ("가벼운 데일리 토트", "daily-tote", 34000, 2, Product.ProductType.STANDARD),
            ("우리집 피크닉 세트", "picnic-set", 79000, 3, Product.ProductType.SET),
            ("첨가물 zero 오리 큐브", "duck-cube", 12000, 4, Product.ProductType.STANDARD),
            ("이름을 새기는 머그", "custom-mug", 32000, 1, Product.ProductType.CUSTOM),
            ("보들보들 후드", "soft-hoodie", 62000, 0, Product.ProductType.OPTIONS),
            ("산책 간식 파우치", "treat-pouch", 24000, 2, Product.ProductType.STANDARD),
        ]
        for index, (name, slug, price, category_index, product_type) in enumerate(products):
            product, _ = Product.objects.update_or_create(
                slug=slug,
                defaults={
                    "category": categories[category_index],
                    "name": name,
                    "product_type": product_type,
                    "short_description": "반려동물과 보내는 일상을 위해 천천히 만든 물건",
                    "description": "소재와 사용성을 꼼꼼히 살핀 데모 상품입니다. 커스텀 상품은 주문 후 안내를 확인해 주세요.",
                    "price": price,
                    "compare_at_price": price + 8000 if index % 2 == 0 else None,
                    "is_active": True,
                    "is_best": index < 4,
                    "is_featured": index in [1, 3, 5],
                },
            )
            ProductVariant.objects.update_or_create(
                sku=f"DEMO-{index + 1:03d}-BASE",
                defaults={
                    "product": product,
                    "name": "기본 옵션",
                    "options": {"color": "기본"},
                    "stock_qty": 30,
                },
            )
            if product_type == Product.ProductType.OPTIONS:
                ProductVariant.objects.update_or_create(
                    sku=f"DEMO-{index + 1:03d}-ALT",
                    defaults={
                        "product": product,
                        "name": "다른 색상 / L",
                        "options": {"color": "세이지", "size": "L"},
                        "stock_qty": 18,
                        "price_override": price + 3000,
                    },
                )
            if not product.media.exists():
                media = ProductMedia(
                    product=product,
                    media_type=ProductMedia.MediaType.IMAGE,
                    alt_text=f"{name} 데모 이미지",
                    is_primary=True,
                )
                media.file.save(f"{slug}.png", image_content(name, COLORS[index % len(COLORS)]), save=True)
        return categories

    def _home(self, root, categories):
        home = HomePage.objects.filter(slug="home").first()
        placeholder = root.get_children().filter(slug="home").first()
        if not home and placeholder:
            placeholder.delete()
            Page.fix_tree()
            root.refresh_from_db()
        Image = get_image_model()
        hero_image = Image.objects.filter(title="산책을 닮은 오후").first()
        if not hero_image:
            hero_image = Image(title="산책을 닮은 오후", file=image_content("PAW & CO", "#DCE8D4", (1600, 1000)))
            hero_image.save()
        if not home:
            home = HomePage(title="홈", slug="home")
            root.add_child(instance=home)
        home.body = [
            ("hero_banner", {
                "eyebrow": "PAW & CO. GOODS",
                "title": "함께 사는 하루가 더 다정해지도록",
                "subtitle": "사람과 반려동물이 오래 곁에 둘 수 있는 생활 굿즈",
                "image": hero_image,
                "button_label": "베스트 상품 보기",
                "button_url": "http://localhost:5173/products?best=true",
            }),
            ("category_tabs", {"categories": categories}),
            ("section_title", {"title": "이번 주 베스트", "subtitle": "가장 많이 사랑받은 상품", "align": "left"}),
            ("product_grid", {"title": "", "category": None, "limit": 4, "best_only": True}),
            ("promo_card", {
                "title": "이름을 새기는 하나뿐인 선물",
                "text": "사진과 문구를 보내주시면 제작 전 시안을 안내해 드려요.",
                "image": hero_image,
                "badge": "CUSTOM",
                "link_url": "http://localhost:5173/products/custom-mug",
            }),
            ("review_gallery", {
                "title": "함께한 이야기",
                "reviews": [
                    {"image": hero_image, "author": "콩이네", "text": "산책 가방으로 매일 잘 쓰고 있어요.", "rating": 5},
                    {"image": hero_image, "author": "보리네", "text": "포장이 다정해서 선물하기 좋았습니다.", "rating": 5},
                ],
            }),
            ("faq_accordion", {
                "title": "자주 묻는 질문",
                "items": [
                    {"question": "배송은 얼마나 걸리나요?", "answer": "일반 상품은 영업일 기준 2~4일, 커스텀 상품은 제작 안내 후 7~10일입니다."},
                    {"question": "교환과 반품은 어떻게 하나요?", "answer": "수령 후 7일 이내 문의 게시판으로 주문번호와 사유를 알려 주세요."},
                ],
            }),
            ("instagram_links", {
                "title": "우리의 느린 소식",
                "handle": "@pawandco.demo",
                "links": [{"label": "Instagram", "url": "https://instagram.com/"}],
            }),
        ]
        revision = home.save_revision()
        revision.publish()
        return home
