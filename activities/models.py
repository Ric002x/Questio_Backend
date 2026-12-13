from django.db import models

from setup import settings


class Activity(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="activities",
        null=True,
        blank=True
    )
    guest_id = models.UUIDField(
        null=True,
        blank=True,
        db_index=True
    )
    document = models.TextField(
        null=True,
        blank=True
    )
    content = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Atividade {self.pk}"
