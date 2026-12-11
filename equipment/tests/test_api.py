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
