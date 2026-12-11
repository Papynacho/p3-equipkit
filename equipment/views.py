from rest_framework import generics, mixins, viewsets

from .models import Equipment
from .serializers import EquipmentSerializer


class EquipmentViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Equipment.objects.all()
    serializer_class = EquipmentSerializer


class EquipmentDetailView(generics. GenericAPIView):
    queryset = Equipment.objects.all()
    serializer_class = EquipmentSerializer

    def put(self, request, equipment_id, action):
        return self.http_method_not_allowed(request)
