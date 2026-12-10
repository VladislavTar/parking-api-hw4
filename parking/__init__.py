from flask import Flask

from . import routes
from .models import db


def create_app(config_object=None):
    app = Flask(__name__)
    app.json.ensure_ascii = False

    if config_object is not None:
        app.config.from_object(config_object)
    else:
        app.config.setdefault("SQLALCHEMY_DATABASE_URI", "sqlite:///parking.db")
        app.config.setdefault("SQLALCHEMY_TRACK_MODIFICATIONS", False)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    app.add_url_rule("/clients", view_func=routes.get_clients, methods=["GET"])
    app.add_url_rule(
        "/clients/<int:client_id>", view_func=routes.get_client, methods=["GET"]
    )
    app.add_url_rule("/clients", view_func=routes.create_client, methods=["POST"])
    app.add_url_rule("/parkings", view_func=routes.get_parkings, methods=["GET"])
    app.add_url_rule("/parkings", view_func=routes.create_parking, methods=["POST"])
    app.add_url_rule(
        "/client_parkings", view_func=routes.enter_parking, methods=["POST"]
    )
    app.add_url_rule(
        "/client_parkings", view_func=routes.exit_parking, methods=["DELETE"]
    )

    return app
