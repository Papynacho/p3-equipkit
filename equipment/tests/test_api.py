import pytest
from rest_framework.test import APIClient

from equipment.models import Equipment


@pytest.mark.django_db
def test_list_equipment_returns_all_equipment():
    Equipment.objects.create(name="Chariot", category="Vehicle")
    Equipment.objects.create(name="Perceuse", category="Portable")
    client = APIClient()
    response = client.get("/api/equipment/")
    data = response.json()

    assert response.status_code == 200
    assert len(data) == 2
    assert {item["name"] for item in data} == {"Chariot", "Perceuse"}


@pytest.mark.django_db
def test_borrow_equipment_returns_200():
    equipment = Equipment.objects.create(name="Chariot", category="Vehicle")
    client = APIClient()
    body = {"first_name": "Pierre", "last_name": "Paul"}
    response = client.put(f"/api/equipment/{equipment.id}/borrow/", body, format="json")
    data = response.json()

    assert response.status_code == 200
    assert data["name"] == "Chariot"
    assert data["is_available"] is False
    assert data["returned_at"] is None
    assert data["borrowed_at"] is not None
    assert data["borrower_first_name"] == body["first_name"]
    assert data["borrower_last_name"] == body["last_name"]


@pytest.mark.django_db
def test_borrow_equipment_with_invalid_body_returns_400():
    equipment = Equipment.objects.create(name="Chariot", category="Vehicle")
    client = APIClient()
    body = {"first_name": "Pierre", "last_name": ""}
    response = client.put(f"/api/equipment/{equipment.id}/borrow/", body, format="json")
    data = response.json()
    equipment.refresh_from_db()
    assert response.status_code == 400
    assert equipment.is_available is True
    assert "last_name" in data


@pytest.mark.django_db
def test_borrow_unknown_equipment_returns_404():
    client = APIClient()
    body = {"first_name": "Pierre", "last_name": "Paul"}
    response = client.put(f"/api/equipment/{999}/borrow/", body, format="json")
    assert response.status_code == 404


@pytest.mark.django_db
def test_borrow_unavailable_equipment_returns_400():
    equipment = Equipment.objects.create(
        name="Chariot",
        category="Vehicle",
        borrower_first_name="Pierre",
        borrower_last_name="Paul",
        is_available=False,
    )
    client = APIClient()
    body = {"first_name": "Alice", "last_name": "Raoul"}
    response = client.put(f"/api/equipment/{equipment.id}/borrow/", body, format="json")
    equipment.refresh_from_db()
    assert response.status_code == 400
    assert equipment.borrower_first_name == "Pierre"
    assert equipment.borrower_last_name == "Paul"
    assert equipment.is_available is False
