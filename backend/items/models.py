from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField("nome", max_length=60, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "categoria"
        verbose_name_plural = "categorias"

    def __str__(self):
        return self.name


class Item(models.Model):
    """Objeto perdido (LOST) ou encontrado (FOUND). Mesmo modelo para as duas histórias."""

    class Type(models.TextChoices):
        LOST = "LOST", "Perdido"
        FOUND = "FOUND", "Encontrado"

    class Status(models.TextChoices):
        OPEN = "OPEN", "Em aberto"
        RESOLVED = "RESOLVED", "Resolvido"

    type = models.CharField(max_length=5, choices=Type.choices)
    title = models.CharField("título", max_length=120)
    description = models.TextField("descrição", max_length=1000)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="items")
    location = models.CharField("local", max_length=150)
    date_occurred = models.DateField("data em que perdeu/encontrou")
    photo = models.ImageField(upload_to="items/%Y/%m/", blank=True, null=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    # SCRUM-17: quando o objeto foi marcado como devolvido.
    resolved_at = models.DateTimeField("devolvido em", blank=True, null=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="items"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.get_type_display()}] {self.title}"


class Notification(models.Model):
    """SCRUM-18: aviso para quem perdeu um objeto quando aparece um objeto parecido."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    lost_item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="+")
    found_item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="+")
    read_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [
            # Um par (perdido, encontrado) só gera um aviso.
            models.UniqueConstraint(
                fields=["lost_item", "found_item"], name="unique_notification_per_match"
            )
        ]

    def __str__(self):
        return f"Aviso para {self.user_id}: {self.lost_item_id} ~ {self.found_item_id}"