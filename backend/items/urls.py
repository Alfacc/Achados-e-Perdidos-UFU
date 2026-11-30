from rest_framework.routers import DefaultRouter

from .views import CategoryViewSet, ItemViewSet, NotificationViewSet

router = DefaultRouter()
router.register("items", ItemViewSet, basename="item")
router.register("categories", CategoryViewSet, basename="category")
router.register("notifications", NotificationViewSet, basename="notification")

urlpatterns = router.urls