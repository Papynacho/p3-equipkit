from .services import EquipmentService


def build_equipment_service() -> EquipmentService:
    return EquipmentService()
