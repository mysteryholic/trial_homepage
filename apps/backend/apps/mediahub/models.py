from io import BytesIO
from pathlib import Path
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import models
from PIL import Image
from wagtail.admin.panels import FieldPanel
from wagtail.snippets.models import register_snippet


def validate_media_file(value) -> None:
    suffix = Path(value.name).suffix.lower()
    allowed = settings.ALLOWED_IMAGE_EXTENSIONS | settings.ALLOWED_VIDEO_EXTENSIONS
    if suffix not in allowed:
        raise ValidationError("허용되지 않은 파일 확장자입니다.")
    if value.size > settings.MAX_UPLOAD_SIZE:
        raise ValidationError("업로드 파일은 20MB 이하여야 합니다.")
    content_type = getattr(value, "content_type", "")
    allowed_mime = settings.ALLOWED_IMAGE_MIME_TYPES | settings.ALLOWED_VIDEO_MIME_TYPES
    if content_type and content_type not in allowed_mime:
        raise ValidationError("허용되지 않은 MIME 타입입니다.")


@register_snippet
class MediaAsset(models.Model):
    class MediaType(models.TextChoices):
        IMAGE = "image", "이미지"
        VIDEO = "video", "비디오 파일"
        YOUTUBE = "youtube", "YouTube"

    title = models.CharField("이름", max_length=160)
    media_type = models.CharField("유형", max_length=20, choices=MediaType.choices)
    file = models.FileField("파일", upload_to="assets/%Y/%m/", validators=[validate_media_file], blank=True)
    thumbnail = models.ImageField("썸네일", upload_to="assets/thumbnails/%Y/%m/", blank=True, editable=False)
    youtube_url = models.URLField("YouTube URL", blank=True)
    alt_text = models.CharField("대체 텍스트", max_length=180, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="media_assets", on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    panels = [
        FieldPanel("title"),
        FieldPanel("media_type"),
        FieldPanel("file"),
        FieldPanel("youtube_url"),
        FieldPanel("alt_text"),
    ]

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "미디어 자산"
        verbose_name_plural = "미디어 자산"

    def clean(self):
        super().clean()
        if self.media_type == self.MediaType.YOUTUBE and not self.youtube_url:
            raise ValidationError({"youtube_url": "YouTube URL을 입력해 주세요."})
        if self.media_type != self.MediaType.YOUTUBE and not self.file:
            raise ValidationError({"file": "파일을 선택해 주세요."})

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.media_type == self.MediaType.IMAGE and self.file and not self.thumbnail:
            try:
                self.file.open("rb")
                image = Image.open(self.file)
                image.thumbnail((640, 640))
                if image.mode not in ("RGB", "RGBA"):
                    image = image.convert("RGB")
                output = BytesIO()
                image.save(output, format="WEBP", quality=82)
                output.seek(0)
                name = f"{Path(self.file.name).stem}-thumb.webp"
                self.thumbnail.save(name, ContentFile(output.read()), save=False)
                super().save(update_fields=["thumbnail"])
            except (OSError, ValueError):
                pass

    def __str__(self) -> str:
        return self.title

