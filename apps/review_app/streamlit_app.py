import json
import os
from pathlib import Path
from typing import Any
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")
STORE_URL = os.getenv("STORE_URL", "http://localhost:5173")
ADMIN_URL = os.getenv("ADMIN_URL", "http://localhost:8000/admin/")
APP_VERSION = os.getenv("APP_VERSION", "0.1.0")
SEED_PATH = Path(__file__).with_name("seed_data.json")

st.set_page_config(page_title="포우앤코 리뷰 데스크", page_icon="🐾", layout="wide")


@st.cache_data(ttl=30)
def api_get(path: str) -> Any:
    response = requests.get(f"{API_BASE_URL}{path}", timeout=4)
    response.raise_for_status()
    return response.json()


@st.cache_data
def fallback_data() -> dict[str, Any]:
    return json.loads(SEED_PATH.read_text(encoding="utf-8"))


def api_status() -> tuple[bool, dict[str, Any] | None]:
    try:
        return True, api_get("/api/health")
    except requests.RequestException:
        return False, None


def product_catalog(live: bool) -> list[dict[str, Any]]:
    if live:
        data = api_get("/api/catalog/products")
        return data.get("results", data)
    return fallback_data()["products"]


def money(value: int) -> str:
    return f"{value:,}원"


live, health = api_status()
st.title("🐾 포우앤코 리뷰 데스크")
st.caption("웹샵 기능과 관리자 편집 결과를 한곳에서 확인하는 검토용 앱")

status_col, api_col, version_col = st.columns(3)
status_col.metric("백엔드 상태", "정상" if live else "Fallback")
api_col.metric("API", API_BASE_URL)
version_col.metric("리뷰 앱 버전", APP_VERSION)
if live:
    st.success(f"실데이터 연결됨 · {health.get('service', 'webshop-api')}", icon="✅")
else:
    st.warning("백엔드에 연결할 수 없어 포함된 seed JSON을 표시합니다.", icon="🟡")

home_tab, catalog_tab, media_tab, admin_tab, deploy_tab = st.tabs(
    ["홈 요약", "카탈로그/상세", "미디어", "관리자 체크", "배포 정보"]
)

with home_tab:
    st.subheader("리뷰 시작점")
    left, right = st.columns([1.3, 1])
    with left:
        st.markdown(
            """
            이 앱은 메인 쇼핑몰을 대신하지 않습니다. 리뷰어가 아래 흐름을 빠르게 확인하도록 돕습니다.

            1. 스토어 홈의 CMS 블록 순서와 문구 확인
            2. 상품 목록 → 상세 → 옵션 선택 → 장바구니
            3. checkout stub 주문 완료
            4. Wagtail에서 홈 수정 → 미리보기 → 발행 → 리비전 복원
            """
        )
    with right:
        st.link_button("스토어프런트 열기", STORE_URL, use_container_width=True)
        st.link_button("Wagtail 관리자 열기", ADMIN_URL, use_container_width=True)
        st.link_button("OpenAPI 문서 열기", f"{API_BASE_URL}/api/docs/", use_container_width=True)
    st.divider()
    products = product_catalog(live)
    cols = st.columns(min(3, len(products)))
    for index, product in enumerate(products[:3]):
        with cols[index]:
            st.caption(product["category"]["name"])
            st.markdown(f"### {product['name']}")
            st.write(product["short_description"])
            st.markdown(f"**{money(product['price'])}**")

with catalog_tab:
    products = product_catalog(live)
    names = {product["name"]: product for product in products}
    selected_name = st.selectbox("검토할 상품", list(names))
    product = names[selected_name]
    detail = product
    if live:
        try:
            detail = api_get(f"/api/catalog/products/{product['slug']}")
        except requests.RequestException:
            pass
    detail_left, detail_right = st.columns([1, 1.4])
    with detail_left:
        image = (detail.get("primary_image") or {}).get("url")
        if image:
            st.image(image, use_container_width=True)
        else:
            st.info("Fallback 데이터에는 이미지 파일을 포함하지 않습니다.")
    with detail_right:
        st.caption(detail["category"]["name"])
        st.header(detail["name"])
        st.write(detail.get("description") or detail["short_description"])
        st.markdown(f"## {money(detail['price'])}")
        variants = detail.get("variants", [])
        if variants:
            st.selectbox("옵션", [f"{item['name']} · 재고 {item['stock_qty']}" for item in variants])
        st.code(json.dumps(detail, ensure_ascii=False, indent=2), language="json")
    st.subheader("포토 리뷰 예시")
    for review in fallback_data()["reviews"]:
        st.write(f"{'⭐' * review['rating']}  **{review['author']}** — {review['text']}")

with media_tab:
    st.subheader("상품 미디어 미리보기")
    media_count = 0
    for product in product_catalog(live):
        for media in product.get("media", []):
            media_count += 1
            st.markdown(f"**{product['name']} · {media['media_type']}**")
            if media["media_type"] == "youtube" and media.get("youtube_url"):
                st.video(media["youtube_url"])
            elif media.get("url"):
                if media["media_type"] == "video":
                    st.video(media["url"])
                else:
                    st.image(media["url"])
    if not media_count:
        st.info("미디어가 아직 없습니다. Wagtail 또는 상품 관리에서 업로드한 뒤 새로고침하세요.")
    st.caption("허용 형식: JPG, PNG, WebP, GIF, MP4, WebM, MOV · 기본 최대 20MB")

with admin_tab:
    st.subheader("관리자 수동 점검 체크리스트")
    checks = [
        "admin / admin1234로 관리자 로그인",
        "홈 페이지에서 Hero 문구와 이미지를 변경",
        "ProductGrid 노출 수 또는 카테고리를 변경",
        "YouTubeEmbed 또는 VideoFile 블록을 추가",
        "미리보기에서 반응형 레이아웃 확인",
        "초안 저장 후 발행",
        "리비전 기록에서 이전 버전으로 복원",
        "operations 계정에서 상품·주문·재고·미디어 메뉴 확인",
    ]
    for index, label in enumerate(checks):
        st.checkbox(label, key=f"admin-check-{index}")
    st.info("editor 계정 비밀번호: demo1234 · operations 계정 비밀번호: demo1234")

with deploy_tab:
    st.subheader("배포 및 버전")
    st.json({
        "version": APP_VERSION,
        "api_base_url": API_BASE_URL,
        "store_url": STORE_URL,
        "admin_url": ADMIN_URL,
        "data_source": "backend API" if live else "seed_data.json",
    })
    st.markdown(
        """
        Streamlit Community Cloud에서 `apps/review_app/streamlit_app.py`를 진입점으로 선택합니다.
        Secrets에는 `API_BASE_URL`, `STORE_URL`, `ADMIN_URL`, `APP_VERSION`을 등록합니다.
        GitHub의 main 브랜치가 갱신되면 Community Cloud가 앱을 다시 배포합니다.
        """
    )

