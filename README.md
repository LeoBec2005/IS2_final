# Catálogo

Aplicación modular para gestionar productos, categorías, clientes y pedidos. La API
está construida con Flask, usa SQLAlchemy ORM y PostgreSQL en Docker Compose. Para
desarrollo local, la base de datos predeterminada es SQLite (`catalogo.db`).

## Inicio rápido

### Docker Compose (PostgreSQL)

```bash
docker compose up --build
```

La aplicación estará disponible en <http://localhost:5000>. Para detenerla:

```bash
docker compose down
```

Los datos de PostgreSQL persisten en el volumen `catalogo_postgres`.

### Desarrollo local

Requiere Python 3.10 o superior.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m catalogo.web.app
```

Se puede configurar `DATABASE_URL`, por ejemplo:
`postgresql+psycopg://usuario:clave@localhost:5432/catalogo`.

### Pruebas

```bash
python -m unittest discover -s tests -v
```

## Interfaz

La interfaz web en `/` permite registrar y consultar productos, categorías y
clientes, además de crear pedidos de un producto. La API JSON está documentada en
[docs/API.md](docs/API.md).

## Estructura

- `src/catalogo/domain`: entidad de producto, errores y contratos.
- `src/catalogo/application`: casos de uso.
- `src/catalogo/infrastructure`: SQLAlchemy ORM y repositorios; se conserva el
  repositorio en memoria para pruebas.
- `src/catalogo/web`: controladores Flask por módulo, serialización, plantillas y
  recursos estáticos.
- `tests`: pruebas unitarias e integración.
