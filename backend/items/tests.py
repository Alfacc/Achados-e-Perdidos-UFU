import tempfile
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Category, Item, Notification

User = get_user_model()


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ItemCreateTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("ana@ufu.br", "SenhaForte#2026", name="Ana")
        self.category = Category.objects.first()
        self.data = {
            "type": "LOST",
            "title": "Garrafa azul",
            "description": "Garrafa térmica azul com adesivos.",
            "category": self.category.id,
            "location": "Bloco 1B, sala 101",
            "date_occurred": "2026-11-03",
        }

    def test_seed_categories_exist(self):
        self.assertGreaterEqual(Category.objects.count(), 5)

    def test_create_requires_login(self):
        res = self.client.post("/api/items/", self.data, format="json")
        self.assertEqual(res.status_code, 401)

    def test_create_lost_item_sets_owner_and_status(self):
        self.client.force_authenticate(self.user)
        res = self.client.post("/api/items/", self.data, format="json")
        self.assertEqual(res.status_code, 201)
        item = Item.objects.get()
        self.assertEqual(item.owner, self.user)
        self.assertEqual(item.status, "OPEN")

    def test_create_found_item(self):
        self.client.force_authenticate(self.user)
        res = self.client.post("/api/items/", {**self.data, "type": "FOUND"}, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["type"], "FOUND")
        item = Item.objects.get()
        self.assertEqual(item.type, "FOUND")
        self.assertEqual(item.owner, self.user)
        self.assertEqual(item.status, "OPEN")

    def test_invalid_type_rejected(self):
        self.client.force_authenticate(self.user)
        res = self.client.post("/api/items/", {**self.data, "type": "STOLEN"}, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertIn("type", res.data)

    def test_future_date_rejected(self):
        self.client.force_authenticate(self.user)
        res = self.client.post("/api/items/", {**self.data, "date_occurred": "2999-01-01"}, format="json")
        self.assertEqual(res.status_code, 400)

    def test_blank_title_rejected(self):
        self.client.force_authenticate(self.user)
        res = self.client.post("/api/items/", {**self.data, "title": "   "}, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertIn("title", res.data)

    def test_invalid_category_has_friendly_message(self):
        self.client.force_authenticate(self.user)
        res = self.client.post("/api/items/", {**self.data, "category": 9999}, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data["category"], ["Selecione uma categoria válida."])

    def test_description_too_long_rejected(self):
        self.client.force_authenticate(self.user)
        res = self.client.post("/api/items/", {**self.data, "description": "x" * 1001}, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertIn("description", res.data)

    def test_client_cannot_forge_status_or_owner(self):
        other = User.objects.create_user("bia@ufu.br", "SenhaForte#2026", name="Bia")
        self.client.force_authenticate(self.user)
        res = self.client.post(
            "/api/items/", {**self.data, "status": "RESOLVED", "owner": other.id}, format="json"
        )
        self.assertEqual(res.status_code, 201)
        item = Item.objects.get()
        self.assertEqual(item.status, "OPEN")
        self.assertEqual(item.owner, self.user)

    def test_non_image_photo_rejected(self):
        self.client.force_authenticate(self.user)
        txt = SimpleUploadedFile("nota.txt", b"nao sou imagem", content_type="text/plain")
        res = self.client.post("/api/items/", {**self.data, "photo": txt}, format="multipart")
        self.assertEqual(res.status_code, 400)
        self.assertIn("photo", res.data)

    @override_settings(MAX_PHOTO_MB=0)
    def test_photo_over_size_limit_rejected(self):
        self.client.force_authenticate(self.user)
        res = self.client.post("/api/items/", {**self.data, "photo": self._gif()}, format="multipart")
        self.assertEqual(res.status_code, 400)
        self.assertIn("photo", res.data)

    def _gif(self):
        gif = (b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00,"
               b"\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;")
        return SimpleUploadedFile("foto.gif", gif, content_type="image/gif")

    def test_create_with_photo_multipart(self):
        self.client.force_authenticate(self.user)
        res = self.client.post("/api/items/", {**self.data, "photo": self._gif()}, format="multipart")
        self.assertEqual(res.status_code, 201, res.data)
        self.assertTrue(res.data["photo"])


def make_item(owner, category, **kwargs):
    data = {
        "type": "LOST",
        "title": "Garrafa azul",
        "description": "Garrafa térmica azul com adesivos.",
        "location": "Bloco 1B",
        "date_occurred": "2026-11-03",
    }
    data.update(kwargs)
    return Item.objects.create(owner=owner, category=category, **data)


class ItemFilterTests(APITestCase):
    """SCRUM-14: filtrar objetos por categoria."""

    def setUp(self):
        self.user = User.objects.create_user("ana@ufu.br", "SenhaForte#2026", name="Ana")
        self.cat_a, self.cat_b = Category.objects.all()[:2]
        make_item(self.user, self.cat_a, title="Garrafa")
        make_item(self.user, self.cat_b, title="Carteira")
        self.client.force_authenticate(self.user)

    def test_list_without_filter_returns_all(self):
        res = self.client.get("/api/items/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 2)

    def test_filter_by_category(self):
        res = self.client.get("/api/items/", {"category": self.cat_a.id})
        self.assertEqual(res.status_code, 200)
        self.assertEqual([i["title"] for i in res.data], ["Garrafa"])

    def test_filter_with_no_results(self):
        res = self.client.get("/api/items/", {"category": 9999})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data, [])

    def test_invalid_category_filter(self):
        res = self.client.get("/api/items/", {"category": "abc"})
        self.assertEqual(res.status_code, 400)


class ItemResolveTests(APITestCase):
    """SCRUM-17: marcar como devolvido."""

    def setUp(self):
        self.ana = User.objects.create_user("ana@ufu.br", "SenhaForte#2026", name="Ana")
        self.bia = User.objects.create_user("bia@ufu.br", "SenhaForte#2026", name="Bia")
        self.item = make_item(self.ana, Category.objects.first())

    def test_owner_can_resolve(self):
        self.client.force_authenticate(self.ana)
        res = self.client.post(f"/api/items/{self.item.id}/resolve/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["status"], "RESOLVED")
        self.assertIsNotNone(res.data["resolved_at"])
        self.item.refresh_from_db()
        self.assertEqual(self.item.status, "RESOLVED")

    def test_other_user_cannot_resolve(self):
        self.client.force_authenticate(self.bia)
        res = self.client.post(f"/api/items/{self.item.id}/resolve/")
        self.assertEqual(res.status_code, 403)
        self.item.refresh_from_db()
        self.assertEqual(self.item.status, "OPEN")

    def test_cannot_resolve_twice(self):
        self.client.force_authenticate(self.ana)
        self.client.post(f"/api/items/{self.item.id}/resolve/")
        res = self.client.post(f"/api/items/{self.item.id}/resolve/")
        self.assertEqual(res.status_code, 400)

    def test_resolve_requires_login(self):
        res = self.client.post(f"/api/items/{self.item.id}/resolve/")
        self.assertEqual(res.status_code, 401)

    def test_is_mine_flag(self):
        self.client.force_authenticate(self.bia)
        res = self.client.get("/api/items/")
        self.assertFalse(res.data[0]["is_mine"])
        self.client.force_authenticate(self.ana)
        res = self.client.get("/api/items/")
        self.assertTrue(res.data[0]["is_mine"])


class NotificationTests(APITestCase):
    """SCRUM-18: aviso quando aparece um objeto parecido com o que perdi."""

    def setUp(self):
        self.ana = User.objects.create_user("ana@ufu.br", "SenhaForte#2026", name="Ana")
        self.bia = User.objects.create_user("bia@ufu.br", "SenhaForte#2026", name="Bia")
        self.cat, self.other_cat = Category.objects.all()[:2]
        self.lost = make_item(self.ana, self.cat, title="Garrafa térmica azul", date_occurred="2026-11-03")
        self.found_data = {
            "type": "FOUND",
            "title": "Garrafa termica",
            "description": "Achei uma garrafa azul na cantina.",
            "category": self.cat.id,
            "location": "Cantina",
            "date_occurred": "2026-11-04",
        }

    def post_found(self, **overrides):
        self.client.force_authenticate(self.bia)
        res = self.client.post("/api/items/", {**self.found_data, **overrides}, format="json")
        self.assertEqual(res.status_code, 201, res.data)
        return res

    def test_similar_found_item_notifies_owner_of_lost(self):
        self.post_found()
        notification = Notification.objects.get()
        self.assertEqual(notification.user, self.ana)
        self.assertEqual(notification.lost_item, self.lost)

    def test_different_category_does_not_notify(self):
        self.post_found(category=self.other_cat.id)
        self.assertFalse(Notification.objects.exists())

    def test_unrelated_title_does_not_notify(self):
        self.post_found(title="Carteira preta", description="Carteira de couro com documentos.")
        self.assertFalse(Notification.objects.exists())

    def test_found_before_lost_does_not_notify(self):
        self.post_found(date_occurred="2026-11-01")
        self.assertFalse(Notification.objects.exists())

    def test_resolved_lost_item_does_not_notify(self):
        self.lost.status = Item.Status.RESOLVED
        self.lost.save()
        self.post_found()
        self.assertFalse(Notification.objects.exists())

    def test_own_found_item_does_not_notify(self):
        self.client.force_authenticate(self.ana)
        self.client.post("/api/items/", self.found_data, format="json")
        self.assertFalse(Notification.objects.exists())

    def test_lost_registered_after_found_also_notifies(self):
        found = make_item(self.bia, self.cat, type="FOUND", title="Fone de ouvido branco", date_occurred="2026-11-10")
        self.client.force_authenticate(self.ana)
        self.client.post(
            "/api/items/",
            {**self.found_data, "type": "LOST", "title": "Fones de ouvido", "date_occurred": "2026-11-09"},
            format="json",
        )
        self.assertTrue(Notification.objects.filter(user=self.ana, found_item=found).exists())

    def test_list_unread_count_and_mark_read(self):
        self.post_found()
        self.client.force_authenticate(self.ana)

        res = self.client.get("/api/notifications/unread-count/")
        self.assertEqual(res.data, {"count": 1})

        res = self.client.get("/api/notifications/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 1)
        self.assertEqual(res.data[0]["lost_item_title"], "Garrafa térmica azul")
        self.assertEqual(res.data[0]["found_item"]["title"], "Garrafa termica")
        self.assertFalse(res.data[0]["is_read"])

        res = self.client.post(f"/api/notifications/{res.data[0]['id']}/read/")
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.data["is_read"])
        self.assertEqual(self.client.get("/api/notifications/unread-count/").data, {"count": 0})

    def test_read_all(self):
        self.post_found()
        self.client.force_authenticate(self.ana)
        res = self.client.post("/api/notifications/read-all/")
        self.assertEqual(res.data, {"updated": 1})
        self.assertEqual(self.client.get("/api/notifications/unread-count/").data, {"count": 0})

    def test_user_only_sees_own_notifications(self):
        self.post_found()
        notification = Notification.objects.get()
        self.client.force_authenticate(self.bia)
        self.assertEqual(self.client.get("/api/notifications/").data, [])
        res = self.client.post(f"/api/notifications/{notification.id}/read/")
        self.assertEqual(res.status_code, 404)


class ItemListTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("ana@ufu.br", "SenhaForte#2026", name="Ana")
        self.client.force_authenticate(self.user)

    def _item(self, title):
        return Item.objects.create(
            type="LOST", title=title, description="Descrição.", category=Category.objects.first(),
            location="Bloco 1B", date_occurred="2026-11-03", owner=self.user,
        )

    def test_list_requires_login(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/items/").status_code, 401)

    def test_list_returns_newest_first(self):
        old, new = self._item("Antigo"), self._item("Novo")
        Item.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=1))
        res = self.client.get("/api/items/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual([i["title"] for i in res.data], ["Novo", "Antigo"])

    def test_detail_says_if_logged_user_is_owner(self):
        item = self._item("Garrafa")
        self.assertTrue(self.client.get(f"/api/items/{item.id}/").data["is_mine"])
        other = User.objects.create_user("bia@ufu.br", "SenhaForte#2026", name="Bia")
        self.client.force_authenticate(other)
        res = self.client.get(f"/api/items/{item.id}/")
        self.assertFalse(res.data["is_mine"])
        self.assertEqual(res.data["owner_name"], "Ana")
