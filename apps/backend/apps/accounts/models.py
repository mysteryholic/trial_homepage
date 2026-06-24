from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    email = models.EmailField("이메일", unique=True)
    phone = models.CharField("연락처", max_length=30, blank=True)

    def __str__(self) -> str:
        return self.email or self.username

