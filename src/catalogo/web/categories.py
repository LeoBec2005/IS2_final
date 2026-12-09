from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError


def create_categories_blueprint(repository) -> Blueprint:
    blueprint = Blueprint("categories", __name__)

    @blueprint.get("/categories")
    def list_categories():
        return jsonify(repository.list_categories())

    @blueprint.post("/categories")
    def create_category():
        data = request.get_json(silent=True)
        if (
            not isinstance(data, dict)
            or not isinstance(data.get("name"), str)
            or not data["name"].strip()
            or not isinstance(data.get("description", ""), str)
        ):
            return jsonify({"error": "Se requiere name y description debe ser texto."}), 400
        try:
            category = repository.create_category(
                data["name"].strip(), data.get("description", "").strip()
            )
        except IntegrityError:
            return jsonify({"error": "Ya existe una categoría con ese nombre."}), 409
        return jsonify(category), 201

    @blueprint.get("/categories/<int:category_id>")
    def get_category(category_id: int):
        category = repository.get_category(category_id)
        if category is None:
            return jsonify({"error": "Categoría no encontrada."}), 404
        return jsonify(category)

    return blueprint
