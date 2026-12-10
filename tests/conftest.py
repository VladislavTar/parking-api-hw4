# import factory
import os
from datetime import datetime

import pytest

from config import TestConfig
from factories import ClientFactory, ParkingFactory
from parking import create_app
from parking.models import Client, ClientParking, Parking
from parking.models import db as _db


@pytest.fixture(autouse=True)
def factory_session(db):
    """Отдаём фабрикам тестовую сессию вместо рабочей базы"""
    ClientFactory._meta.sqlalchemy_session = db.session
    ParkingFactory._meta.sqlalchemy_session = db.session


@pytest.fixture
def app():
    """Тестовое приложение со своей базой и добавлением исходных данных"""
    app = create_app(TestConfig)

    with app.app_context():
        client_obj = Client(
            name="Анна",
            surname="Петрова",
            credit_card="1234567890123456",
            car_number="В123ВВ70",
        )
        parking_obj = Parking(
            address="ул. Ленина, 1",
            count_places=10,
            count_available_places=10,
            opened=True,
        )
        _db.session.add_all([client_obj, parking_obj])
        _db.session.commit()

        # данные о парковке: кто, где, время въезда и выезда
        visit = ClientParking(
            client_id=client_obj.id,
            parking_id=parking_obj.id,
            time_in=datetime(2026, 12, 1, 10, 0, 0),
            time_out=datetime(2026, 12, 1, 12, 0, 0),
        )
        _db.session.add(visit)
        _db.session.commit()

    yield app

    # --- очищаем базу после теста и отсоединяемся ---
    with app.app_context():
        _db.session.remove()
        _db.drop_all()
        _db.engine.dispose()

    db_file = os.path.join(app.instance_path, "test_parking.db")
    if os.path.exists(db_file):
        os.remove(db_file)


@pytest.fixture
def client(app):
    """Тестовый клиент для запросов к приложению"""
    return app.test_client()


@pytest.fixture
def db(app):
    """База внутри тестового приложения"""
    with app.app_context():
        yield _db


@pytest.fixture
def client_id(app):
    """ID тестового клиента, созданного в app"""
    with app.app_context():
        return Client.query.first().id


@pytest.fixture
def parking_id(app):
    """ID тестовой парковки, созданной в app"""
    with app.app_context():
        return Parking.query.first().id
