from rest_framework.routers import DefaultRouter

from .views import BolimViewSet, MurojaatViewSet, XabarViewSet

router = DefaultRouter()
router.register("bolimlar", BolimViewSet)
router.register("murojaatlar", MurojaatViewSet)
router.register("xabarlar", XabarViewSet)

urlpatterns = router.urls
