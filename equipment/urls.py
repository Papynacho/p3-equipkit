from django.urls import include, path
from rest_framework.routers import SimpleRouter
from .views import EquipmentDetailView, EquipmentViewSet


router = SimpleRouter()
router.register(prefix="equipment", viewset=EquipmentViewSet, basename="equipment")

urlpatterns = [
    path("equipment/<int:equipment_id>/<str:action>/",
         EquipmentDetailView.as_view(),
         name="equipment-action"),
    path("", include(router.urls)
    ),
]
