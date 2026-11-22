from django.db.models import Q
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Chat
from .serializers import ChatSerializer, MessageSerializer


class ChatViewSet(mixins.CreateModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = ChatSerializer

    def get_queryset(self):
        # Só os dois participantes enxergam o chat; para os demais ele "não existe" (404).
        user = self.request.user
        return Chat.objects.filter(Q(owner=user) | Q(interested=user)).select_related("item", "owner", "interested")

    def create(self, request, *args, **kwargs):
        """Cria o chat sobre um objeto ou devolve o que já existe (200)."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        chat, created = Chat.objects.get_or_create(item=serializer.validated_data["item"], interested=request.user)
        return Response(self.get_serializer(chat).data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

    @action(detail=True, methods=["get", "post"])
    def messages(self, request, pk=None):
        chat = self.get_object()
        context = self.get_serializer_context()

        if request.method == "POST":
            serializer = MessageSerializer(data=request.data, context=context)
            serializer.is_valid(raise_exception=True)
            serializer.save(chat=chat, sender=request.user)
            chat.save(update_fields=["updated_at"])  # sobe o chat em "Minhas conversas"
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(MessageSerializer(chat.messages.all(), many=True, context=context).data)
