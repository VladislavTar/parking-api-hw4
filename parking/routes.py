from datetime import datetime

from flask import jsonify, request

from .models import Client, ClientParking, Parking, db

TARIFF_PER_HOUR = 100


def client_to_dict(client):
    return {
        "id": client.id,
        "name": client.name,
        "surname": client.surname,
        "credit_card": client.credit_card,
        "car_number": client.car_number,
    }


def get_clients():
    clients = Client.query.all()
    return jsonify([client_to_dict(c) for c in clients]), 200


def get_client(client_id):
    client = db.session.get(Client, client_id)
    if client is None:
        return jsonify({"error": "Клиент не найден"}), 404
    return jsonify({client_to_dict(c) for c in client}), 200


def create_client():
    data = request.json

    if not data.get("name") or not data.get("surname") or not data.get("car_number"):
        return jsonify(error="name, surname и car_number обязательны"), 400

    client = Client(
        name=data["name"],
        surname=data["surname"],
        credit_card=data.get("credit_card"),
        car_number=data["car_number"],
    )
    db.session.add(client)
    db.session.commit()

    return (
        jsonify(
            id=client.id,
            name=client.name,
            surname=client.surname,
            credit_card=client.credit_card,
            car_number=client.car_number,
        ),
        201,
    )


def create_parking():
    data = request.json or {}
    address, count_places = data.get("address"), data.get("count_places")

    if not address or not count_places:
        return jsonify({"error": "address и count_places обязательны"}), 400
    if not isinstance(count_places, int) or count_places <= 0:
        return jsonify({"error": "count_places должен быть целым числом больше 0"}), 400

    parking = Parking(
        address=address,
        count_places=count_places,
        count_available_places=count_places,
        opened=data.get("opened", True),
    )
    db.session.add(parking)
    db.session.commit()
    return (
        jsonify(
            {
                "id": parking.id,
                "address": parking.address,
                "count_places": parking.count_places,
                "count_available_places": parking.count_available_places,
                "opened": parking.opened,
            }
        ),
        201,
    )


def enter_parking():
    data = request.json or {}
    client_id, parking_id = data.get("client_id"), data.get("parking_id")

    if client_id is None or parking_id is None:
        return jsonify({"error": "client_id и parking_id обязательны"}), 400

    parking = db.session.get(Parking, parking_id)
    if parking is None:
        return jsonify({"error": "Парковка не найдена"}), 404
    if not parking.opened:
        return jsonify({"error": "Парковка закрыта"}), 403
    if parking.count_available_places <= 0:
        return jsonify({"error": "Нет свободных мест"}), 409

    client = db.session.get(Client, client_id)
    if client is None:
        return jsonify({"error": "Клиент не найден"}), 404

    active_visit = ClientParking.query.filter_by(
        client_id=client_id, parking_id=parking_id, time_out=None
    ).first()
    if active_visit is not None:
        return (
            jsonify({"error": "У клиента уже есть активная запись на этой парковке"}),
            409,
        )

    visit = ClientParking(
        client_id=client_id, parking_id=parking_id, time_in=datetime.utcnow()
    )
    db.session.add(visit)
    parking.count_available_places -= 1
    db.session.commit()

    return (
        jsonify(
            {
                "message": "Шлагбаум открыт",
                "visit_id": visit.id,
                "time_in": visit.time_in.isoformat(),
                "count_available_places": parking.count_available_places,
            }
        ),
        200,
    )


def exit_parking():
    data = request.json or {}
    client_id, parking_id = data.get("client_id"), data.get("parking_id")

    if client_id is None or parking_id is None:
        return jsonify({"error": "client_id и parking_id обязательны"}), 400

    parking = db.session.get(Parking, parking_id)
    if parking is None:
        return jsonify({"error": "Парковка не найдена"}), 404

    client = db.session.get(Client, client_id)
    if client is None:
        return jsonify({"error": "Клиент не найден"}), 404
    if not client.credit_card:
        return (
            jsonify({"error": "У клиента не привязана карта, оплата невозможна"}),
            402,
        )

    visit = ClientParking.query.filter_by(
        client_id=client_id, parking_id=parking_id, time_out=None
    ).first()
    if visit is None:
        return (
            jsonify({"error": "Нет активной записи: клиент не заезжал или уже выехал"}),
            404,
        )

    time_out = datetime.utcnow()
    duration_seconds = (time_out - visit.time_in).total_seconds()
    hours = max(1, (duration_seconds + 3599) // 3600)
    amount = int(hours) * TARIFF_PER_HOUR

    visit.time_out = time_out
    parking.count_available_places += 1
    db.session.commit()

    return (
        jsonify(
            {
                "message": "Клиент выехал, оплата прошла",
                "duration_seconds": duration_seconds,
                "amount_rub": amount,
                "card": client.credit_card[-4:],
                "count_available_places": parking.count_available_places,
            }
        ),
        200,
    )


def get_parkings():
    parkings = Parking.query.all()
    return (
        jsonify(
            [
                {
                    "id": p.id,
                    "address": p.address,
                    "opened": p.opened,
                    "count_places": p.count_places,
                    "count_available_places": p.count_available_places,
                }
                for p in parkings
            ]
        ),
        200,
    )
