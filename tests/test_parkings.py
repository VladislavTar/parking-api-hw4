import factory
from factories import ParkingFactory
from parking.models import Parking

# import pytest



def test_create_parking_with_factory(client, db):
    """Создание парковки фабрикой ParkingFactory"""
    payload = factory.build(dict, FACTORY_CLASS=ParkingFactory)
    count_before = db.session.query(Parking).count()

    response = client.post("/parkings", json=payload)
    data = response.get_json()

    assert response.status_code == 201
    assert "id" in data
    assert data["address"] == payload["address"]
    assert data["count_places"] == payload["count_places"]

    count_after = db.session.query(Parking).count()
    assert count_after == count_before + 1
