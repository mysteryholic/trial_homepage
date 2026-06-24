from wagtail.images.models import Image
from wagtail.blocks import StreamValue, StructValue
from wagtail.blocks.list_block import ListValue
from wagtail.rich_text import RichText


def serialize_value(value, request=None):
    if isinstance(value, Image):
        rendition = value.get_rendition("max-1600x1200")
        url = rendition.url
        if request:
            url = request.build_absolute_uri(url)
        return {"id": value.id, "title": value.title, "url": url, "width": rendition.width, "height": rendition.height}
    if isinstance(value, StreamValue):
        return [
            {"type": block.block_type, "value": serialize_value(block.value, request)}
            for block in value
        ]
    if isinstance(value, StructValue):
        return {key: serialize_value(item, request) for key, item in value.items()}
    if isinstance(value, ListValue):
        return [serialize_value(item, request) for item in value]
    if isinstance(value, RichText):
        return value.source
    if hasattr(value, "url") and hasattr(value, "title"):
        url = value.url
        if request and url.startswith("/"):
            url = request.build_absolute_uri(url)
        return {"id": value.id, "title": value.title, "url": url}
    if hasattr(value, "pk") and hasattr(value, "_meta"):
        return {
            "id": value.pk,
            "name": getattr(value, "name", str(value)),
            "slug": getattr(value, "slug", None),
        }
    if isinstance(value, dict):
        return {key: serialize_value(item, request) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [serialize_value(item, request) for item in value]
    return value


def serialize_page(page, request=None):
    return {
        "id": page.id,
        "title": page.title,
        "slug": page.slug,
        "type": page.specific_class.__name__,
        "last_published_at": page.last_published_at,
        "body": [
            {"id": block.id, "type": block.block_type, "value": serialize_value(block.value, request)}
            for block in page.specific.body
        ],
    }
