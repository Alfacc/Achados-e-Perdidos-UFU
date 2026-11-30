from django.utils import timezone
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from .matching import create_match_notifications
from .models import Category, Item, Notification
from .serializers import CategorySerializer, ItemSerializer, NotificationSerializer


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class ItemViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    # Mais recentes primeiro. Explícito aqui para a lista não depender do Meta.ordering do modelo.
    queryset = Item.objects.select_related("category", "owner").order_by("-created_at", "-id")
    serializer_class = ItemSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        # SCRUM-14: GET /api/items/?category=<id>
        category = self.request.query_params.get("category")
        if self.action == "list" and category:
            if not category.isdigit():
                raise ValidationError({"category": ["Categoria inválida."]})
            queryset = queryset.filter(category_id=int(category))
        return queryset

    def perform_create(self, serializer):
        item = serializer.save(owner=self.request.user)
        # SCRUM-18: avisa quem perdeu um objeto parecido.
        create_match_notifications(item)

    # SCRUM-17: POST /api/items/<id>/resolve/
    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        item = self.get_object()
        if item.owner_id != request.user.id:
            raise PermissionDenied("Só quem cadastrou o objeto pode marcá-lo como devolvido.")
        if item.status == Item.Status.RESOLVED:
            return Response(
                {"detail": "Este objeto já foi marcado como devolvido."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        item.status = Item.Status.RESOLVED
        item.resolved_at = timezone.now()
        item.save(update_fields=["status", "resolved_at"])
        return Response(self.get_serializer(item).data)


class NotificationViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """SCRUM-18: avisos do usuário logado (cada um só vê os seus)."""

    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).select_related(
            "lost_item", "found_item__category", "found_item__owner"
        )

    # GET /api/notifications/unread-count/
    @action(detail=False, methods=["get"], url_path="unread-count")
    def unread_count(self, request):
        count = self.get_queryset().filter(read_at__isnull=True).count()
        return Response({"count": count})

    # POST /api/notifications/<id>/read/
    @action(detail=True, methods=["post"])
    def read(self, request, pk=None):
        notification = self.get_object()  # 404 se o aviso não for do usuário
        if notification.read_at is None:
            notification.read_at = timezone.now()
            notification.save(update_fields=["read_at"])
        return Response(self.get_serializer(notification).data)

    # POST /api/notifications/read-all/
    @action(detail=False, methods=["post"], url_path="read-all")
    def read_all(self, request):
        updated = self.get_queryset().filter(read_at__isnull=True).update(read_at=timezone.now())
        return Response({"updated": updated})