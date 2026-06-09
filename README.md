# Todo API

API REST de lista de tareas construida con Python 3.12, FastAPI y SQLite.

## Requisitos

- Python 3.12+

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

## Arrancar el servidor

```bash
uvicorn src.main:app --reload
```

La API queda disponible en `http://127.0.0.1:8000`.
Documentación interactiva en `http://127.0.0.1:8000/docs`.

## Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/api/todos` | Lista todas las tareas. Acepta `?status=pending\|done` |
| `GET` | `/api/todos/{id}` | Detalle de una tarea |
| `POST` | `/api/todos` | Crea una tarea |
| `PATCH` | `/api/todos/{id}` | Actualiza título, descripción o estado |
| `DELETE` | `/api/todos/{id}` | Elimina una tarea |

## Ejemplos

```bash
# Crear tarea
curl -X POST http://localhost:8000/api/todos \
  -H "Content-Type: application/json" \
  -d '{"title": "Comprar pan", "description": "Baguette integral"}'

# Listar tareas pendientes
curl http://localhost:8000/api/todos?status=pending

# Marcar como completada
curl -X PATCH http://localhost:8000/api/todos/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "done"}'

# Eliminar tarea
curl -X DELETE http://localhost:8000/api/todos/1
```

## Tests

```bash
pytest tests/ -v
```

18 tests cubren todos los endpoints, incluyendo casos de error (404, 422).
