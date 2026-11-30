from django.conf import settings
from django.db import models

from items.models import Item


class Chat(models.Model):
    """Conversa sobre um objeto entre o dono do item (quem o cadastrou) e um usuário interessado.

    Serve às duas histórias: no objeto perdido, o interessado é quem achou (SCRUM-15);
    no objeto encontrado, é o dono procurando o que perdeu (SCRUM-16).
    """

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="chats")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="chats_as_owner",
        verbose_name="dono do item",
    )
    interested = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="chats_as_interested",
        verbose_name="interessado",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)  # avança a cada mensagem nova

    class Meta:
        ordering = ["-updated_at"]
        constraints = [
            # Um único chat por item e interessado: clicar de novo reabre o mesmo.
            models.UniqueConstraint(fields=["item", "interested"], name="unique_chat_per_item_interested"),
        ]

    def __str__(self):
        return f"{self.interested} ↔ {self.owner} sobre {self.item}"

    def save(self, *args, **kwargs):
        if not self.owner_id:
            self.owner_id = self.item.owner_id
        super().save(*args, **kwargs)


class Message(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="messages_sent",
        verbose_name="remetente",
    )
    text = models.TextField("texto", max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        verbose_name = "mensagem"
        verbose_name_plural = "mensagens"

    def __str__(self):
        return f"{self.sender}: {self.text[:40]}"
