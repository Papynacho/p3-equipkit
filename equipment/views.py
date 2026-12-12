from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .composition import build_equipment_service
from .models import Equipment
from .serializers import BorrowRequestSerializer, EquipmentSerializer
from .services import (
    EquipmentAlreadyAvailableError,
    EquipmentNotFoundError,
    EquipmentUnavailableError,
)


class EquipmentViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Equipment.objects.all()
    serializer_class = EquipmentSerializer

    @action(detail=True, methods=["put"])
    def borrow(self, request, pk=None):
        data = request.data
        serializer = BorrowRequestSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        service = build_equipment_service()
        try:
            equipment = service.borrow_equipment(
                pk,
                first_name=serializer.validated_data["first_name"],
                last_name=serializer.validated_data["last_name"],
            )
        except EquipmentNotFoundError:
            return Response(status=status.HTTP_404_NOT_FOUND)
        except EquipmentUnavailableError:
            return Response(
                {"detail": "équipement déjà emprunté"}, status=status.HTTP_400_BAD_REQUEST
            )
        return Response(EquipmentSerializer(equipment).data)

    @action(detail=True, methods=["put"], url_path="return")
    def unborrow(self, request, pk=None):
        service = build_equipment_service()
        try:
            equipment = service.return_equipment(pk)
        except EquipmentAlreadyAvailableError:
            return Response({"detail": "équipement disponible"}, status=status.HTTP_400_BAD_REQUEST)
        except EquipmentNotFoundError:
            return Response({"detail": "équipement non trouvé"}, status=status.HTTP_404_NOT_FOUND)

        return Response(EquipmentSerializer(equipment).data)
