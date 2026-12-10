import factory

from factories import ClientFactory
from parking.models import Client


def test_create_client_with_factory(client, db):
    """Создание клиента фабрикой ClientFactory"""
    payload = factory.build(dict, FACTORY_CLASS=ClientFactory)
    count_before = db.session.query(Client).count()

    response = client.post("/clients", json=payload)
    data = response.get_json()

    assert response.status_code == 201
    assert "id" in data  # проверка, что создался ID
    assert data["name"] == payload["name"]  # данные дошли без искажений
    assert data["credit_card"] == payload.get("credit_card")

    count_after = db.session.query(Client).count()
    assert count_after == count_before + 1  # проверка добавления строки
