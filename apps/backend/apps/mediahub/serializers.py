from typing import Optional
from rest_framework import serializers
from .models import MediaAsset


class MediaAssetSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()
    thumbnail_url = serializers.SerializerMethodField()

    class Meta:
        model = MediaAsset
        fields = ["id", "title", "media_type", "file", "youtube_url", "alt_text", "url", "thumbnail_url"]
        extra_kwargs = {"file": {"write_only": True, "required": False}}

    def validate(self, attrs):
        media_type = attrs.get("media_type")
        file = attrs.get("file")
        youtube_url = attrs.get("youtube_url")
        if media_type == MediaAsset.MediaType.YOUTUBE and not youtube_url:
            raise serializers.ValidationError({"youtube_url": "YouTube URL을 입력해 주세요."})
        if media_type != MediaAsset.MediaType.YOUTUBE and not file:
            raise serializers.ValidationError({"file": "파일을 선택해 주세요."})
        return attrs

    def create(self, validated_data):
        request = self.context["request"]
        return MediaAsset.objects.create(created_by=request.user, **validated_data)

    def _absolute(self, file_field) -> Optional[str]:
        if not file_field:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(file_field.url) if request else file_field.url

    def get_url(self, obj) -> Optional[str]:
        return self._absolute(obj.file)

    def get_thumbnail_url(self, obj) -> Optional[str]:
        return self._absolute(obj.thumbnail)
