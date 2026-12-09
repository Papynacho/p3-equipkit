from equipment.services import EquipmentService, EquipmentNotFoundError
import pytest
from equipment.models import Equipment


@pytest.mark.django_db
def test_borrow_equipment_notfound():
    service = EquipmentService()
    with pytest.raises(EquipmentNotFoundError):
        service.borrow_equipment(999, "Pierre", "Paul")


@pytest.mark.django_db
def test_borrow_equipment_reussi():
    service = EquipmentService()
    new_equipment = Equipment.objects.create(name="Chariot", category="Vehicle")
    result = service.borrow_equipment(new_equipment.id, "Pierre", "Paul")
    new_equipment.refresh_from_db()
    assert result.id == new_equipment.id
    assert new_equipment.is_available is False
    assert new_equipment.borrower_first_name == "Pierre"
    assert new_equipment.borrower_last_name == "Paul"
    assert new_equipment.borrowed_at is not None
    assert new_equipment.returned_at is None



