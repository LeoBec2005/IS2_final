from datetime import timezone
from decimal import Decimal

from sqlalchemy import select

from catalogo.domain.product import Product
from catalogo.infrastructure.models import (
    CategoryModel,
    CustomerModel,
    OrderItemModel,
    OrderModel,
    ProductModel,
)


class SQLAlchemyProductRepository:
    def __init__(self, sessions) -> None:
        self._sessions = sessions

    def save(self, product: Product) -> Product:
        with self._sessions() as session:
            row = ProductModel(name=product.name, price=product.price)
            session.add(row)
            session.commit()
            return Product(row.name, Decimal(row.price), row.id)

    def get_by_id(self, product_id: int) -> Product | None:
        with self._sessions() as session:
            row = session.get(ProductModel, product_id)
            return Product(row.name, Decimal(row.price), row.id) if row else None

    def get_all(self) -> list[Product]:
        with self._sessions() as session:
            rows = session.scalars(select(ProductModel).order_by(ProductModel.id)).all()
            return [Product(row.name, Decimal(row.price), row.id) for row in rows]


class CatalogRepository:
    def __init__(self, sessions) -> None:
        self._sessions = sessions

    def list_categories(self) -> list[dict]:
        with self._sessions() as session:
            rows = session.scalars(select(CategoryModel).order_by(CategoryModel.id)).all()
            return [{"id": row.id, "name": row.name, "description": row.description} for row in rows]

    def get_category(self, category_id: int) -> dict | None:
        with self._sessions() as session:
            row = session.get(CategoryModel, category_id)
            return (
                {"id": row.id, "name": row.name, "description": row.description}
                if row else None
            )

    def create_category(self, name: str, description: str) -> dict:
        with self._sessions() as session:
            row = CategoryModel(name=name, description=description)
            session.add(row)
            session.commit()
            return {"id": row.id, "name": row.name, "description": row.description}

    def list_customers(self) -> list[dict]:
        with self._sessions() as session:
            rows = session.scalars(select(CustomerModel).order_by(CustomerModel.id)).all()
            return [{"id": row.id, "name": row.name, "email": row.email} for row in rows]

    def get_customer(self, customer_id: int) -> dict | None:
        with self._sessions() as session:
            row = session.get(CustomerModel, customer_id)
            return {"id": row.id, "name": row.name, "email": row.email} if row else None

    def create_customer(self, name: str, email: str) -> dict:
        with self._sessions() as session:
            row = CustomerModel(name=name, email=email)
            session.add(row)
            session.commit()
            return {"id": row.id, "name": row.name, "email": row.email}

    def create_order(self, customer_id: int, items: list[dict]) -> dict | None:
        with self._sessions() as session:
            if session.get(CustomerModel, customer_id) is None:
                return None
            order = OrderModel(customer_id=customer_id)
            for item in items:
                product = session.get(ProductModel, item["product_id"])
                if product is None:
                    return None
                order.items.append(
                    OrderItemModel(
                        product_id=product.id,
                        quantity=item["quantity"],
                        unit_price=product.price,
                    )
                )
            session.add(order)
            session.commit()
            return self._order_dict(order)

    def list_orders(self) -> list[dict]:
        with self._sessions() as session:
            orders = session.scalars(select(OrderModel).order_by(OrderModel.id)).all()
            return [self._order_dict(order) for order in orders]

    def get_order(self, order_id: int) -> dict | None:
        with self._sessions() as session:
            order = session.get(OrderModel, order_id)
            return self._order_dict(order) if order else None

    @staticmethod
    def _order_dict(order: OrderModel) -> dict:
        created_at = order.created_at
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        items = [
            {
                "product_id": item.product_id,
                "quantity": item.quantity,
                "unit_price": str(item.unit_price),
                "subtotal": str(item.unit_price * item.quantity),
            }
            for item in order.items
        ]
        return {
            "id": order.id,
            "customer_id": order.customer_id,
            "created_at": created_at.isoformat(),
            "items": items,
            "total": str(sum((Decimal(item["subtotal"]) for item in items), Decimal("0"))),
        }
