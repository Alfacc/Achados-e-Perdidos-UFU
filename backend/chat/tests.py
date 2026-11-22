from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import TestCase
from rest_framework.test import APITestCase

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


class ChatApiTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user("ana@ufu.br", "SenhaForte#2026", name="Ana")
        self.finder = User.objects.create_user("bia@ufu.br", "SenhaForte#2026", name="Bia")
        self.stranger = User.objects.create_user("caio@ufu.br", "SenhaForte#2026", name="Caio")
        self.item = Item.objects.create(
            type="LOST", title="Garrafa azul", description="Garrafa térmica.", category=Category.objects.first(),
            location="Bloco 1B", date_occurred="2026-11-03", owner=self.owner,
        )

    def start(self, user=None, item=None):
        self.client.force_authenticate(user or self.finder)
        return self.client.post("/api/chats/", {"item": (item or self.item).id}, format="json")

    def send(self, chat_id, text, user):
        self.client.force_authenticate(user)
        return self.client.post(f"/api/chats/{chat_id}/messages/", {"text": text}, format="json")

    # --- criar/recuperar chat ---
    def test_requires_login(self):
        self.assertEqual(self.client.post("/api/chats/", {"item": self.item.id}).status_code, 401)

    def test_create_chat(self):
        res = self.start()
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["other_name"], "Ana")
        chat = Chat.objects.get()
        self.assertEqual((chat.owner, chat.interested), (self.owner, self.finder))

    def test_create_twice_returns_existing_chat(self):
        first, second = self.start(), self.start()
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.data["id"], second.data["id"])
        self.assertEqual(Chat.objects.count(), 1)

    def test_cannot_chat_about_own_item(self):
        res = self.start(user=self.owner)
        self.assertEqual(res.status_code, 400)
        self.assertIn("item", res.data)


    def test_unknown_item(self):
        self.client.force_authenticate(self.finder)
        self.assertEqual(self.client.post("/api/chats/", {"item": 9999}, format="json").status_code, 400)

    # --- mensagens ---
    def test_send_and_read_messages(self):
        chat_id = self.start().data["id"]
        self.assertEqual(self.send(chat_id, "Achei sua garrafa!", self.finder).status_code, 201)
        self.assertEqual(self.send(chat_id, "Que ótimo, obrigada!", self.owner).status_code, 201)

        self.client.force_authenticate(self.finder)
        res = self.client.get(f"/api/chats/{chat_id}/messages/")
        self.assertEqual([m["text"] for m in res.data], ["Achei sua garrafa!", "Que ótimo, obrigada!"])
        self.assertEqual([m["is_mine"] for m in res.data], [True, False])


    def test_blank_or_long_message_rejected(self):
        chat_id = self.start().data["id"]
        self.assertEqual(self.send(chat_id, "   ", self.finder).status_code, 400)
        self.assertEqual(self.send(chat_id, "x" * 1001, self.finder).status_code, 400)

    def test_stranger_cannot_read_or_write(self):
        chat_id = self.start().data["id"]
        self.client.force_authenticate(self.stranger)
        self.assertEqual(self.client.get(f"/api/chats/{chat_id}/").status_code, 404)
        self.assertEqual(self.client.get(f"/api/chats/{chat_id}/messages/").status_code, 404)
        self.assertEqual(self.send(chat_id, "Intrometido", self.stranger).status_code, 404)

