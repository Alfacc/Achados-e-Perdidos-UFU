from django.conf import settings
from django.utils import timezone
from rest_framework import serializers

from .models import Category, Item, Notification


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name")


class ItemSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    owner_name = serializers.CharField(source="owner.name", read_only=True)
    # SCRUM-17: o front só mostra "Marcar como devolvido" para o dono do objeto.
    is_mine = serializers.SerializerMethodField()

    class Meta:
        model = Item
        fields = (
            "id", "type", "title", "description", "category", "category_name",
            "location", "date_occurred", "photo", "status", "resolved_at",
            "owner_name", "is_mine", "created_at",
        )
        read_only_fields = (
            "id", "status", "resolved_at", "owner_name", "is_mine", "category_name", "created_at",
        )
        extra_kwargs = {
            "category": {
                "error_messages": {
                    "does_not_exist": "Selecione uma categoria válida.",
                    "null": "Selecione uma categoria.",
                }
            },
        }

    # Também usado pelo Sprint 3 ("Cadastrado por você" e página de detalhes).
    def get_is_mine(self, obj):
        request = self.context.get("request")
        return bool(request and request.user.is_authenticated and obj.owner_id == request.user.id)

    def validate_date_occurred(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("A data não pode estar no futuro.")
        return value

    def validate_photo(self, value):
        limit = settings.MAX_PHOTO_MB * 1024 * 1024
        if value and value.size > limit:
            raise serializers.ValidationError(f"A foto deve ter no máximo {settings.MAX_PHOTO_MB} MB.")
        return value


class NotificationSerializer(serializers.ModelSerializer):
    lost_item_title = serializers.CharField(source="lost_item.title", read_only=True)
    found_item = ItemSerializer(read_only=True)
    is_read = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = ("id", "lost_item", "lost_item_title", "found_item", "is_read", "created_at")

    def get_is_read(self, obj):
        return obj.read_at is not None