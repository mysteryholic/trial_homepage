from django.contrib.auth import authenticate
from rest_framework import serializers
from .models import CustomUser


class UserSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = ["id", "username", "email", "first_name", "last_name", "roles"]

    def get_roles(self, obj) -> list[str]:
        roles = list(obj.groups.values_list("name", flat=True))
        return ["superadmin"] if obj.is_superuser else roles


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(
            request=self.context.get("request"),
            username=attrs["username"],
            password=attrs["password"],
        )
        if not user or not user.is_active:
            raise serializers.ValidationError("아이디 또는 비밀번호를 확인해 주세요.")
        attrs["user"] = user
        return attrs
