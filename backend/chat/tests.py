from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import TestCase

from items.models import Category, Item

from .models import Chat, Message

User = get_user_model()


class ChatModelTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("ana@ufu.br", "SenhaForte#2026", name="Ana")
        self.finder = User.objects.create_user("bia@ufu.br", "SenhaForte#2026", name="Bia")
        self.item = Item.objects.create(
            type="LOST", title="Garrafa azul", description="Garrafa térmica.", category=Category.objects.first(),
            location="Bloco 1B", date_occurred="2026-11-03", owner=self.owner,
        )

    def test_owner_comes_from_item(self):
        chat = Chat.objects.create(item=self.item, interested=self.finder)
        self.assertEqual(chat.owner, self.owner)

    def test_one_chat_per_item_and_interested(self):
        Chat.objects.create(item=self.item, interested=self.finder)
        with self.assertRaises(IntegrityError):
            Chat.objects.create(item=self.item, interested=self.finder)

    def test_messages_in_sending_order(self):
        chat = Chat.objects.create(item=self.item, interested=self.finder)
        Message.objects.create(chat=chat, sender=self.finder, text="Achei sua garrafa!")
        Message.objects.create(chat=chat, sender=self.owner, text="Obrigada!")
        self.assertEqual([m.text for m in chat.messages.all()], ["Achei sua garrafa!", "Obrigada!"])
