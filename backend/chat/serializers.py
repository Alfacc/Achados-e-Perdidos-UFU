from rest_framework import serializers

from items.models import Item

from .models import Chat, Message


class MessageSerializer(serializers.ModelSerializer):
    is_mine = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = ("id", "text", "is_mine", "created_at")

    def get_is_mine(self, obj):
        return obj.sender_id == self.context["request"].user.id


class ChatSerializer(serializers.ModelSerializer):
    """Chat visto por um dos participantes: `other_name` é o nome da outra pessoa."""

    item = serializers.PrimaryKeyRelatedField(
        queryset=Item.objects.all(), error_messages={"does_not_exist": "Objeto não encontrado."}
    )
    item_title = serializers.CharField(source="item.title", read_only=True)
    item_type = serializers.CharField(source="item.type", read_only=True)
    item_photo = serializers.ImageField(source="item.photo", read_only=True)
    other_name = serializers.SerializerMethodField()
    last_message = serializers.CharField(read_only=True, default=None)  # só em GET /chats/me/

    class Meta:
        model = Chat
        fields = ("id", "item", "item_title", "item_type", "item_photo", "other_name", "last_message", "updated_at")

    def get_other_name(self, obj):
        is_owner = obj.owner_id == self.context["request"].user.id
        return obj.interested.name if is_owner else obj.owner.name

    def validate_item(self, item):
        if item.owner_id == self.context["request"].user.id:
            raise serializers.ValidationError("Você não pode iniciar um chat sobre o seu próprio objeto.")
        return item
