from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .views import EquipmentViewSet

router = SimpleRouter()
router.register(prefix="equipment", viewset=EquipmentViewSet, basename="equipment")

urlpatterns = [
    path("", include(router.urls)),
]
