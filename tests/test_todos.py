import pytest
from fastapi.testclient import TestClient
from src.main import app
import src.database as db_module
import tempfile
from pathlib import Path


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    """Cada test usa una BD SQLite temporal e independiente."""
    db_file = tmp_path / "test_todos.db"
    monkeypatch.setattr(db_module, "DB_PATH", db_file)
    db_module.init_db()
    yield


@pytest.fixture
def client():
    return TestClient(app)


# ---------------------------------------------------------------------------
# GET /api/todos
# ---------------------------------------------------------------------------

def test_list_todos_empty(client):
    resp = client.get("/api/todos")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_todos_returns_created(client):
    client.post("/api/todos", json={"title": "Comprar pan"})
    resp = client.get("/api/todos")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["title"] == "Comprar pan"
    assert data[0]["status"] == "pending"


def test_list_todos_filter_by_status(client):
    client.post("/api/todos", json={"title": "Tarea pendiente"})
    r = client.post("/api/todos", json={"title": "Tarea hecha"})
    todo_id = r.json()["id"]
    client.patch(f"/api/todos/{todo_id}", json={"status": "done"})

    pending = client.get("/api/todos?status=pending").json()
    done = client.get("/api/todos?status=done").json()

    assert all(t["status"] == "pending" for t in pending)
    assert all(t["status"] == "done" for t in done)


def test_list_todos_invalid_status(client):
    resp = client.get("/api/todos?status=invalid")
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# GET /api/todos/{id}
# ---------------------------------------------------------------------------

def test_get_todo_existing(client):
    created = client.post("/api/todos", json={"title": "Leer libro", "description": "Capítulo 3"}).json()
    resp = client.get(f"/api/todos/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Leer libro"
    assert resp.json()["description"] == "Capítulo 3"


def test_get_todo_not_found(client):
    resp = client.get("/api/todos/9999")
    assert resp.status_code == 404
    assert "no encontrada" in resp.json()["detail"]


# ---------------------------------------------------------------------------
# POST /api/todos
# ---------------------------------------------------------------------------

def test_create_todo_minimal(client):
    resp = client.post("/api/todos", json={"title": "Nueva tarea"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["title"] == "Nueva tarea"
    assert body["description"] is None
    assert body["status"] == "pending"
    assert "id" in body


def test_create_todo_with_description(client):
    resp = client.post("/api/todos", json={"title": "Estudiar", "description": "FastAPI docs"})
    assert resp.status_code == 201
    assert resp.json()["description"] == "FastAPI docs"


def test_create_todo_missing_title(client):
    resp = client.post("/api/todos", json={"description": "Sin título"})
    assert resp.status_code == 422


def test_create_todo_empty_title(client):
    resp = client.post("/api/todos", json={"title": "   "})
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# PATCH /api/todos/{id}
# ---------------------------------------------------------------------------

def test_update_todo_title(client):
    created = client.post("/api/todos", json={"title": "Viejo título"}).json()
    resp = client.patch(f"/api/todos/{created['id']}", json={"title": "Nuevo título"})
    assert resp.status_code == 200
    assert resp.json()["title"] == "Nuevo título"


def test_update_todo_status_to_done(client):
    created = client.post("/api/todos", json={"title": "Hacer ejercicio"}).json()
    resp = client.patch(f"/api/todos/{created['id']}", json={"status": "done"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"


def test_update_todo_description(client):
    created = client.post("/api/todos", json={"title": "Tarea", "description": "Descripción original"}).json()
    resp = client.patch(f"/api/todos/{created['id']}", json={"description": "Descripción actualizada"})
    assert resp.status_code == 200
    assert resp.json()["description"] == "Descripción actualizada"


def test_update_todo_not_found(client):
    resp = client.patch("/api/todos/9999", json={"title": "No existe"})
    assert resp.status_code == 404


def test_update_todo_invalid_status(client):
    created = client.post("/api/todos", json={"title": "Tarea"}).json()
    resp = client.patch(f"/api/todos/{created['id']}", json={"status": "invalido"})
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# DELETE /api/todos/{id}
# ---------------------------------------------------------------------------

def test_delete_todo_existing(client):
    created = client.post("/api/todos", json={"title": "Borrar esto"}).json()
    resp = client.delete(f"/api/todos/{created['id']}")
    assert resp.status_code == 204
    assert client.get(f"/api/todos/{created['id']}").status_code == 404


def test_delete_todo_not_found(client):
    resp = client.delete("/api/todos/9999")
    assert resp.status_code == 404


def test_delete_removes_from_list(client):
    c1 = client.post("/api/todos", json={"title": "Quedar"}).json()
    c2 = client.post("/api/todos", json={"title": "Borrar"}).json()
    client.delete(f"/api/todos/{c2['id']}")
    ids = [t["id"] for t in client.get("/api/todos").json()]
    assert c1["id"] in ids
    assert c2["id"] not in ids
