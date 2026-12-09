import unittest

from catalogo.web.app import create_app


class SQLAlchemyApiTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(database_url="sqlite:///:memory:")
        self.client = self.app.test_client()

    def tearDown(self):
        self.app.extensions["catalogo_engine"].dispose()

    def test_default_orm_repository_persists_products(self):
        created = self.client.post(
            "/products", json={"name": "Café", "price": "3.50"}
        )

        self.assertEqual(created.status_code, 201)
        self.assertEqual(self.client.get("/products").get_json(), [created.get_json()])
        self.assertEqual(self.client.get("/products/1").get_json(), created.get_json())

    def test_category_customer_and_order_flow(self):
        category = self.client.post(
            "/categories",
            json={"name": "Bebidas", "description": "Bebidas calientes"},
        )
        customer = self.client.post(
            "/customers", json={"name": "Ada", "email": "ADA@example.com"}
        )
        product = self.client.post(
            "/products", json={"name": "Café", "price": "3.50"}
        )

        self.assertEqual(category.status_code, 201)
        self.assertEqual(customer.get_json()["email"], "ada@example.com")
        order = self.client.post(
            "/orders",
            json={
                "customer_id": customer.get_json()["id"],
                "items": [{"product_id": product.get_json()["id"], "quantity": 2}],
            },
        )

        self.assertEqual(order.status_code, 201)
        self.assertEqual(order.get_json()["total"], "7.00")
        self.assertEqual(
            self.client.get(f"/orders/{order.get_json()['id']}").get_json(),
            order.get_json(),
        )
        self.assertEqual(len(self.client.get("/orders").get_json()), 1)

    def test_rejects_duplicate_category_and_invalid_order(self):
        payload = {"name": "Bebidas"}
        self.assertEqual(self.client.post("/categories", json=payload).status_code, 201)
        self.assertEqual(self.client.post("/categories", json=payload).status_code, 409)
        self.assertEqual(
            self.client.post(
                "/orders",
                json={"customer_id": 1, "items": [{"product_id": 1, "quantity": 0}]},
            ).status_code,
            400,
        )

    def test_serves_frontend(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Cat\xc3\xa1logo", response.data)


if __name__ == "__main__":
    unittest.main()
