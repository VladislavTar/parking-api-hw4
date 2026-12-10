import random

import factory
from factory.alchemy import SQLAlchemyModelFactory

from parking.models import Client, Parking


class ClientFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Client
        sqlalchemy_session = None
        sqlalchemy_session_persistence = "flush"
        exclude = ("has_card",)  # в модель не передается, иначе ругается...

    class Params:
        has_card = factory.Faker("boolean", chance_of_getting_true=70)

    name = factory.Faker("first_name", locale="ru_RU")
    surname = factory.Faker("last_name", locale="ru_RU")
    credit_card = factory.Maybe(
        "has_card",
        yes_declaration=factory.Faker("credit_card_number"),
        no_declaration=None,
    )
    car_number = factory.Faker("license_plate", locale="ru_RU")


class ParkingFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Parking
        sqlalchemy_session = None
        sqlalchemy_session_persistence = "flush"

    address = factory.Faker("address", locale="ru_RU")
    opened = factory.Faker("boolean")
    count_places = factory.Faker("random_int", min=5, max=50)
    count_available_places = factory.LazyAttribute(
        lambda o: random.randint(0, o.count_places)
    )
