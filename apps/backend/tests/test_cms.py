import pytest
from rest_framework.test import APIClient
from wagtail.models import Page
from apps.cms.models import HomePage


@pytest.mark.django_db
def test_live_cms_page_is_serialized():
    root = Page.get_first_root_node()
    placeholder = root.get_children().filter(slug="home").first()
    if placeholder:
        placeholder.delete()
        Page.fix_tree()
        root.refresh_from_db()
    home = HomePage(title="홈", slug="home")
    root.add_child(instance=home)
    home.body = [("section_title", {"title": "테스트 홈", "subtitle": "API", "align": "center"})]
    home.save_revision().publish()
    response = APIClient().get("/api/cms/pages/home")
    assert response.status_code == 200
    assert response.json()["body"][0]["type"] == "section_title"

