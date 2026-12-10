from django.utils import timezone
from equipment.services import (EquipmentService,
                                EquipmentNotFoundError,
                                EquipmentUnavailableError,
                                EquipmentAlreadyAvailableError)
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

@pytest.mark.django_db
def test_borrow_equipment_refused():
    service = EquipmentService()
    date = timezone.now()
    new_equipment = Equipment.objects.create(
        name="Tire palette",
        category="Manual",
        is_available=False,
        borrower_first_name="Pierre",
        borrower_last_name="Paul",
        borrowed_at=date
    )
    with pytest.raises(EquipmentUnavailableError):
        service.borrow_equipment(
            new_equipment.id,
            "Jacques",
            "Edouard",
        )
    new_equipment.refresh_from_db()
    assert new_equipment.is_available is False
    assert new_equipment.borrower_first_name == "Pierre"
    assert new_equipment.borrower_last_name == "Paul"
    assert new_equipment.borrowed_at == date
    assert new_equipment.returned_at is None

@pytest.mark.django_db
def test_return_equipment_success():
    service = EquipmentService()
    date = timezone.now()
    new_equipment = Equipment.objects.create(
        name="Tire palette",
        category="Manual",
        is_available=False,
        borrower_first_name="Pierre",
        borrower_last_name="Paul",
        borrowed_at=date
    )

    service.return_equipment(new_equipment.id)
    new_equipment.refresh_from_db()
    assert new_equipment.is_available is True
    assert new_equipment.borrower_first_name == "Pierre"
    assert new_equipment.borrower_last_name == "Paul"
    assert new_equipment.borrowed_at == date
    assert new_equipment.returned_at is not None
    assert new_equipment.returned_at > date

@pytest.mark.django_db
def test_return_equipment_refused():
    service = EquipmentService()
    borrow_date = timezone.now()
    returned_date = timezone.now()
    new_equipment = Equipment.objects.create(
        name="Tire palette",
        category="Manual",
        is_available=True,
        borrower_first_name="Emile",
        borrower_last_name="Louis",
        borrowed_at=borrow_date,
        returned_at=returned_date
    )

    with pytest.raises(EquipmentAlreadyAvailableError):
        service.return_equipment(new_equipment.id)
    new_equipment.refresh_from_db()
    assert new_equipment.is_available is True
    assert new_equipment.borrower_first_name == "Emile"
    assert new_equipment.borrower_last_name == "Louis"
    assert new_equipment.borrowed_at == borrow_date
    assert new_equipment.returned_at == returned_date

@pytest.mark.django_db
def test_return_equipment_notfound():
    service = EquipmentService()
    with pytest.raises(EquipmentNotFoundError):
        service.return_equipment(999)






