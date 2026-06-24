from io import BytesIO
import pytest
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APIClient


def png_file():
    output = BytesIO()
    Image.new("RGB", (40, 40), "#DDE8D8").save(output, "PNG")
    return SimpleUploadedFile("sample.png", output.getvalue(), content_type="image/png")


@pytest.mark.django_db
def test_image_upload_creates_thumbnail(user):
    user.groups.add(Group.objects.create(name="editor"))
    client = APIClient()
    client.force_authenticate(user)
    response = client.post(
        "/api/media/upload",
        {"title": "테스트 이미지", "media_type": "image", "file": png_file(), "alt_text": "대체 텍스트"},
        format="multipart",
    )
    assert response.status_code == 201
    assert response.json()["thumbnail_url"].endswith(".webp")


@pytest.mark.django_db
def test_disallowed_extension_is_rejected(user):
    user.groups.add(Group.objects.create(name="operations"))
    client = APIClient()
    client.force_authenticate(user)
    bad_file = SimpleUploadedFile("payload.exe", b"bad", content_type="application/octet-stream")
    response = client.post(
        "/api/media/upload",
        {"title": "위험 파일", "media_type": "image", "file": bad_file},
        format="multipart",
    )
    assert response.status_code == 400

