from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError


def create_customers_blueprint(repository) -> Blueprint:
    blueprint = Blueprint("customers", __name__)

    @blueprint.get("/customers")
    def list_customers():
        return jsonify(repository.list_customers())

    @blueprint.post("/customers")
    def create_customer():
        data = request.get_json(silent=True)
        if (
            not isinstance(data, dict)
            or not isinstance(data.get("name"), str)
            or not data["name"].strip()
            or not isinstance(data.get("email"), str)
            or "@" not in data["email"]
        ):
            return jsonify({"error": "Se requieren name y un email válido."}), 400
        try:
            customer = repository.create_customer(
                data["name"].strip(), data["email"].strip().lower()
            )
        except IntegrityError:
            return jsonify({"error": "Ya existe un cliente con ese email."}), 409
        return jsonify(customer), 201

    @blueprint.get("/customers/<int:customer_id>")
    def get_customer(customer_id: int):
        customer = repository.get_customer(customer_id)
        if customer is None:
            return jsonify({"error": "Cliente no encontrado."}), 404
        return jsonify(customer)

    return blueprint
