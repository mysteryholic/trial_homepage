import pytest
from django.contrib.auth.models import Group
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_me_requires_login():
    response = APIClient().get("/api/auth/me")
    assert response.status_code in (401, 403)


@pytest.mark.django_db
def test_operations_user_can_reach_upload_validation(user):
    operations = Group.objects.create(name="operations")
    user.groups.add(operations)
    client = APIClient()
    client.force_authenticate(user)
    response = client.post(
        "/api/media/upload",
        {"title": "잘못된 파일", "media_type": "image"},
        format="multipart",
    )
    assert response.status_code == 400
    assert "file" in response.json()["error"]["details"]


@pytest.mark.django_db
def test_customer_cannot_upload_media(user):
    client = APIClient()
    client.force_authenticate(user)
    response = client.post("/api/media/upload", {"title": "차단"}, format="multipart")
    assert response.status_code == 403

