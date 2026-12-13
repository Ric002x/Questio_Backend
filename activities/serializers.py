from rest_framework import serializers
from django.conf import settings

from activities.models import Activity


class ActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Activity
        fields = ['id', 'content', 'document', 'created_at', 'updated_at']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["document"] = f"{settings.CURRENT_URL}{instance.document}"

        return data
