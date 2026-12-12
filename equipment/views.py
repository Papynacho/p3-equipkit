from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .composition import build_equipment_service
from .models import Equipment
from .serializers import BorrowRequestSerializer, EquipmentSerializer


class EquipmentViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Equipment.objects.all()
    serializer_class = EquipmentSerializer

    @action(detail=True, methods=["put"])
    def borrow(self, request, pk=None):
        data = request.data
        serializer = BorrowRequestSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        service = build_equipment_service()
        equipment = service.borrow_equipment(
            pk,
            first_name=serializer.validated_data["first_name"],
            last_name=serializer.validated_data["last_name"],
        )
        return Response(EquipmentSerializer(equipment).data)
