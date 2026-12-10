from flask_sqlalchemy import SQLAlchemy

# Отложенная инициализация: объект создаётся без привязки к приложению
db = SQLAlchemy()


class Client(db.Model):  # type: ignore[name-defined]
    __tablename__ = "client"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    surname = db.Column(db.String(50), nullable=False)
    credit_card = db.Column(db.String(50), nullable=True)
    car_number = db.Column(db.String(10), nullable=False)

    # Связь с логами парковок
    parking_logs = db.relationship(
        "ClientParking",
        back_populates="client",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return (
            f"<Client {self.id}: {self.name} {self.surname}, " f"car {self.car_number}>"
        )


class Parking(db.Model):  # type: ignore[name-defined]
    __tablename__ = "parking"

    id = db.Column(db.Integer, primary_key=True)
    address = db.Column(db.String(100), nullable=False)
    opened = db.Column(db.Boolean)
    count_places = db.Column(db.Integer, nullable=False)
    count_available_places = db.Column(db.Integer, nullable=False)

    parking_logs = db.relationship(
        "ClientParking",
        back_populates="parking",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return (
            f"<Parking {self.id}: {self.address}, "
            f"free {self.count_available_places}/{self.count_places}>"
        )


class ClientParking(db.Model):  # type: ignore[name-defined]
    """Лог визитов на парковку: одна запись - один визит."""

    __tablename__ = "client_parking"

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey("client.id"), nullable=False)
    parking_id = db.Column(db.Integer, db.ForeignKey("parking.id"), nullable=False)
    time_in = db.Column(db.DateTime, nullable=False)
    time_out = db.Column(db.DateTime, nullable=True)  # NULL, пока клиент на парковке

    client = db.relationship("Client", back_populates="parking_logs")
    parking = db.relationship("Parking", back_populates="parking_logs")

    # Тройной ключ: один клиент на одной парковке
    # не может дважды заехать в одно и то же время
    __table_args__ = (
        db.UniqueConstraint(
            "client_id",
            "parking_id",
            "time_in",
            name="unique_client_parking_visit",
        ),
    )

    def __repr__(self):
        return (
            f"<ClientParking {self.id}: client={self.client_id}, "
            f"parking={self.parking_id}, in={self.time_in}, out={self.time_out}>"
        )
