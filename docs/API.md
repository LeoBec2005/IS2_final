# API HTTP

La API devuelve y recibe JSON, salvo `GET /`, que entrega la interfaz HTML. Las rutas
de recursos aceptan y producen `application/json`.

## Convenciones y esquemas

- Los identificadores y las cantidades son enteros positivos.
- Los precios se representan como cadenas decimales para evitar pérdida de precisión.
- Los errores tienen el esquema `{"error": "descripción"}`.
- Los campos no indicados como opcionales son obligatorios.

### Product

```json
{"id": 1, "name": "Café", "price": "3.50"}
```

Entrada de creación: `{"name": "Café", "price": "3.50"}`.
`name` es texto no vacío; `price` debe convertirse a un decimal finito mayor que cero.

### Category

```json
{"id": 1, "name": "Bebidas", "description": "Bebidas calientes"}
```

Entrada de creación: `{"name": "Bebidas", "description": "Bebidas calientes"}`.
`name` es texto no vacío y único; `description` es texto opcional (por defecto `""`).

### Customer

```json
{"id": 1, "name": "Ada", "email": "ada@example.com"}
```

Entrada de creación: `{"name": "Ada", "email": "ada@example.com"}`.
El nombre debe ser texto no vacío; el email debe contener `@` y ser único. Se guarda
en minúsculas.

### Order

```json
{
  "id": 1,
  "customer_id": 1,
  "created_at": "2026-01-01T12:00:00+00:00",
  "items": [
    {"product_id": 1, "quantity": 2, "unit_price": "3.50", "subtotal": "7.00"}
  ],
  "total": "7.00"
}
```

Entrada de creación:
`{"customer_id": 1, "items": [{"product_id": 1, "quantity": 2}]}`.
Se requiere al menos un item y cantidades enteras positivas. El precio unitario se
captura del producto al crear el pedido; `subtotal` y `total` son calculados.

## Endpoints

| Método | Ruta | Parámetros | Cuerpo | Respuesta y códigos |
|---|---|---|---|---|
| `GET` | `/` | Ninguno | Ninguno | `200`: interfaz HTML |
| `GET` | `/health` | Ninguno | Ninguno | `200`: `{"status":"ok"}` |
| `GET` | `/products` | Ninguno | Ninguno | `200`: lista de `Product` |
| `POST` | `/products` | Ninguno | Entrada de `Product` | `201`: `Product`; `400`: datos inválidos; `409`: conflicto de persistencia |
| `GET` | `/products/{product_id}` | `product_id`: entero de ruta | Ninguno | `200`: `Product`; `404`: producto inexistente |
| `GET` | `/categories` | Ninguno | Ninguno | `200`: lista de `Category` |
| `POST` | `/categories` | Ninguno | Entrada de `Category` | `201`: `Category`; `400`: datos inválidos; `409`: nombre duplicado |
| `GET` | `/categories/{category_id}` | `category_id`: entero de ruta | Ninguno | `200`: `Category`; `404`: categoría inexistente |
| `GET` | `/customers` | Ninguno | Ninguno | `200`: lista de `Customer` |
| `POST` | `/customers` | Ninguno | Entrada de `Customer` | `201`: `Customer`; `400`: datos inválidos; `409`: email duplicado |
| `GET` | `/customers/{customer_id}` | `customer_id`: entero de ruta | Ninguno | `200`: `Customer`; `404`: cliente inexistente |
| `GET` | `/orders` | Ninguno | Ninguno | `200`: lista de `Order` |
| `POST` | `/orders` | Ninguno | Entrada de `Order` | `201`: `Order`; `400`: estructura o cantidades inválidas; `404`: cliente o producto inexistente |
| `GET` | `/orders/{order_id}` | `order_id`: entero de ruta | Ninguno | `200`: `Order`; `404`: pedido inexistente |

`{product_id}`, `{category_id}`, `{customer_id}` y `{order_id}` son segmentos de
ruta dinámicos; todos los endpoints devuelven `404` cuando la ruta no existe.

## Métodos de aplicación

`ProductService` expone `create_product(name, price)`, `get_product(product_id)` y
`list_products()`. Crear recibe el nombre y un `Decimal`; obtener devuelve el
producto o lanza `ProductNotFoundError`.

`SQLAlchemyProductRepository` implementa `save(product)`, `get_by_id(product_id)` y
`get_all()`. Cada método usa una sesión ORM acotada a la operación. `CatalogRepository`
implementa las operaciones de listado, creación y consulta de categorías y clientes,
y creación/listado/consulta de pedidos; sus métodos devuelven esquemas serializables o
`None` si no existe el recurso requerido.
