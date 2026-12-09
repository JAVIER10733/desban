# Desban

Sistema de gestión de casos de desbaneo de WhatsApp.

## Stack

- Python 3.12
- FastAPI + Pydantic v2
- SQLAlchemy 2.0 async + asyncpg
- PostgreSQL 16
- Alembic
- Jinja2
- cryptography (AES-GCM)
- pytest + coverage

## Arranque rápido

```bash
cp .env.example .env
# editar CRYPTO_KEY_HEX (64 hex) y CRYPTO_SALT
make install
docker compose up -d postgres redis
make migrate
make seed
make run
# http://localhost:8000/health
```

## Endpoints

- `POST /intake` (201 nuevo / 200 existente)
- `GET /casos`
- `GET /casos/{id}`
- `POST /casos/{id}/clasificar`
- `POST /casos/{id}/apelar`
- `POST /casos/{id}/reintentar`
- `POST /casos/{id}/cerrar`
- `GET /metricas`
- `GET /health`

## Tests

```bash
make test
```

## Docs

- `docs/playbook.md`
- `docs/semaforo.md`
- `docs/politicas.md`
- `docs/frases.md`
- `docs/privacidad.md`
