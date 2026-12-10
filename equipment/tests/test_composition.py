from equipment.composition import build_equipment_service
from equipment.services import EquipmentService


def test_build_equipment_service():
    service = build_equipment_service()
    assert isinstance(service, EquipmentService)

