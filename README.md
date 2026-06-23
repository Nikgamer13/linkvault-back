# LinkVault Back

API de LinkVault para guardar, listar, editar, eliminar y clasificar enlaces.

## Ejecutar local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Docker

```bash
docker build -t linkvault-back:local .
docker run --rm -p 8000:8000 linkvault-back:local
```

## Endpoints

```text
GET    /health
GET    /links
POST   /links
GET    /links/{id}
PUT    /links/{id}
DELETE /links/{id}
```
