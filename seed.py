from factories import ClientFactory, ParkingFactory
from parking import create_app
from parking.models import db


def main():
    """Просто для проверки в браузере, что фабрика работает"""
    app = create_app()
    with app.app_context():
        ClientFactory._meta.sqlalchemy_session = db.session
        ParkingFactory._meta.sqlalchemy_session = db.session

        for _ in range(5):
            ClientFactory.create()
        for _ in range(3):
            ParkingFactory.create()

        db.session.commit()
        print("База наполнена: 5 клиентов, 3 парковки")


if __name__ == "__main__":
    main()
