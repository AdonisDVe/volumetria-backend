# Volumetria Backend
Backend API para el sistema de pruebas volumétricas.
## Responsabilidades
- Capa de persistencia (SQLite/PostgreSQL)
- Modelos de datos (SQLAlchemy)
- API REST para acceso a datos
## Endpoints
- `/api/v1/test-data` - CRUD de datos de test
- `/api/v1/scenarios` - CRUD de escenarios
- `/api/v1/results` - CRUD de resultados
- `/api/v1/environments` - CRUD de ambientes
- `/health` - Health check
## Setup
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
flask run --port 8000
