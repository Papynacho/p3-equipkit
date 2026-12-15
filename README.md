# EquipIT

EquipIT is a Django web application for consulting and lending IT equipment. It provides a REST API for equipment listing and lending operations, plus a simple web page (served at `/`) that consumes this API: equipment list, borrow form, return button, and a French / English switch.

## Prerequisites

- Python 3.14+
- uv
- PostgreSQL 18 for the target environment

SQLite is used automatically for local development when `DATABASE_URL` is not defined.

## Installation

```bash
uv sync
cp .env.example .env        # PowerShell: Copy-Item .env.example .env
uv run python manage.py migrate
```

The `.env` file is never committed. `createsuperuser` is only needed to use the Django admin (`/admin/`):

```bash
uv run python manage.py createsuperuser
```

### Demo data

The local database (`db.sqlite3`) is not versioned, so a fresh clone starts empty. This command creates four sample items (it can be run several times without creating duplicates) and prints `4`:

```bash
uv run python manage.py shell -c "from equipment.models import Equipment; [Equipment.objects.get_or_create(name=n, defaults={'category': c}) for n, c in [('Chariot','Vehicle'),('Perceuse','Tool'),('Portable Dell','Laptop'),('Projecteur','Audiovisual')]]; print(Equipment.objects.count())"
```

## Run

```bash
uv run python manage.py runserver
```

| Address | Content |
|---|---|
| `/` | Web page: list, borrow, return, FR / EN |
| `/docs/` | Swagger UI (try every endpoint) |
| `/schema/` | OpenAPI schema |
| `/api/equipment/` | Equipment list as JSON |
| `/admin/` | Django admin |

If the web page answers "CSRF Failed", log out of `/admin/` in the same browser.

## API

| Endpoint | Success | Errors |
|---|---|---|
| `GET /api/equipment/` | 200, JSON array | none expected |
| `PUT /api/equipment/<id>/borrow/` | 200, updated item | 400 invalid body (error per field) or item already borrowed, 404 unknown id |
| `PUT /api/equipment/<id>/return/` | 200, updated item | 400 item already available, 404 unknown id |

Business errors answer 400 with `{"detail": "..."}` and an unknown id answers 404 with `{"detail": "Équipement introuvable"}`. The full contract (body, fields, real examples, error bodies) is in `equipment/Documentation_API.md`.

## Project structure

- `config/`: Django project configuration and root URLs (API, Swagger, home page)
- `equipment/models.py`: persistence model
- `equipment/services.py`: business operations and business exceptions (no HTTP)
- `equipment/serializers.py`: API input validation and output format
- `equipment/views.py`: HTTP API layer (translates service results and exceptions into responses)
- `equipment/composition.py`: builds the service used by the views
- `equipment/urls.py`: API routes
- `equipment/tests/`: automated tests (services, composition, API, home page)
- `templates/equipment/index.html`: web page consuming the API

A request goes through: URL → router → view → input serializer → composition → service → ORM → output serializer → response.

## Documentation

Written in French:

- `equipment/Documentation_API.md`: API contract
- `equipment/Documentation_Structure.md`: application layers, design choices, SOLID reading
- `equipment/Documentation_emprunt_retour.md`: borrow and return rules (exercise 1)

## Tests and quality

```bash
uv run pytest
uv run ruff check .
```

## License

This project is distributed under the MIT License.
