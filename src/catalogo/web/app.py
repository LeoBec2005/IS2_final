import os

from flask import Flask, jsonify, render_template, request
from sqlalchemy.exc import IntegrityError

from catalogo.application.product_service import ProductService
from catalogo.domain.errors import InvalidProductError, ProductNotFoundError
from catalogo.domain.repositories import ProductRepository
from catalogo.infrastructure.database import create_database
from catalogo.infrastructure import models  # noqa: F401
from catalogo.infrastructure.sqlalchemy_repository import (
    CatalogRepository,
    SQLAlchemyProductRepository,
)
from catalogo.web.categories import create_categories_blueprint
from catalogo.web.customers import create_customers_blueprint
from catalogo.web.orders import create_orders_blueprint
from catalogo.web.payloads import parse_product_payload
from catalogo.web.serializers import product_to_dict


def create_app(
    repository: ProductRepository | None = None, database_url: str | None = None
) -> Flask:
    app = Flask(__name__)
    database_url = database_url or os.environ.get(
        "DATABASE_URL",
        "sqlite:///catalogo.db" if repository is None else "sqlite:///:memory:",
    )
    sessions = create_database(database_url)
    app.extensions["catalogo_engine"] = sessions.kw["bind"]
    product_repository = (
        repository if repository is not None else SQLAlchemyProductRepository(sessions)
    )
    catalog_repository = CatalogRepository(sessions)
    service = ProductService(product_repository)
    app.register_blueprint(create_categories_blueprint(catalog_repository))
    app.register_blueprint(create_customers_blueprint(catalog_repository))
    app.register_blueprint(create_orders_blueprint(catalog_repository))

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    @app.get("/products")
    def list_products():
        return jsonify([product_to_dict(product) for product in service.list_products()])

    @app.post("/products")
    def create_product():
        try:
            name, price = parse_product_payload(request.get_json(silent=True))
            product = service.create_product(name, price)
        except InvalidProductError as error:
            return jsonify({"error": str(error)}), 400
        except IntegrityError:
            return jsonify({"error": "No se pudo guardar el producto."}), 409
        return jsonify(product_to_dict(product)), 201

    @app.get("/products/<int:product_id>")
    def get_product(product_id: int):
        try:
            product = service.get_product(product_id)
        except ProductNotFoundError as error:
            return jsonify({"error": str(error)}), 404
        return jsonify(product_to_dict(product))

    return app


if __name__ == "__main__":
    create_app().run(
        host="0.0.0.0",
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
