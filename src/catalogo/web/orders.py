from flask import Blueprint, jsonify, request


def create_orders_blueprint(repository) -> Blueprint:
    blueprint = Blueprint("orders", __name__)

    @blueprint.get("/orders")
    def list_orders():
        return jsonify(repository.list_orders())

    @blueprint.post("/orders")
    def create_order():
        data = request.get_json(silent=True)
        if (
            not isinstance(data, dict)
            or type(data.get("customer_id")) is not int
            or data["customer_id"] <= 0
            or not isinstance(data.get("items"), list)
            or not data["items"]
        ):
            return jsonify({"error": "Se requieren customer_id e items no vacíos."}), 400
        items = []
        for item in data["items"]:
            if (
                not isinstance(item, dict)
                or type(item.get("product_id")) is not int
                or item["product_id"] <= 0
                or type(item.get("quantity")) is not int
                or item["quantity"] <= 0
            ):
                return jsonify(
                    {"error": "Cada item requiere product_id y quantity enteros positivos."}
                ), 400
            items.append(
                {"product_id": item["product_id"], "quantity": item["quantity"]}
            )
        order = repository.create_order(data["customer_id"], items)
        if order is None:
            return jsonify({"error": "Cliente o producto del pedido no encontrado."}), 404
        return jsonify(order), 201

    @blueprint.get("/orders/<int:order_id>")
    def get_order(order_id: int):
        order = repository.get_order(order_id)
        if order is None:
            return jsonify({"error": "Pedido no encontrado."}), 404
        return jsonify(order)

    return blueprint
