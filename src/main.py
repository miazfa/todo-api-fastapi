from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query
from typing import Literal
from src.database import get_connection, init_db
from src.models import TodoCreate, TodoUpdate, TodoResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Todo API", lifespan=lifespan)


@app.get("/api/todos", response_model=list[TodoResponse])
def list_todos(status: Literal["pending", "done"] | None = Query(default=None)):
    with get_connection() as conn:
        if status:
            rows = conn.execute(
                "SELECT * FROM todos WHERE status = ?", (status,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM todos").fetchall()
    return [dict(row) for row in rows]


@app.get("/api/todos/{todo_id}", response_model=TodoResponse)
def get_todo(todo_id: int):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    return dict(row)


@app.post("/api/todos", response_model=TodoResponse, status_code=201)
def create_todo(payload: TodoCreate):
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO todos (title, description) VALUES (?, ?)",
            (payload.title, payload.description),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return dict(row)


@app.patch("/api/todos/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, payload: TodoUpdate):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Tarea no encontrada")

        current = dict(row)
        new_title = payload.title if payload.title is not None else current["title"]
        new_description = payload.description if payload.description is not None else current["description"]
        new_status = payload.status if payload.status is not None else current["status"]

        conn.execute(
            "UPDATE todos SET title = ?, description = ?, status = ? WHERE id = ?",
            (new_title, new_description, new_status, todo_id),
        )
        conn.commit()
        updated = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
    return dict(updated)


@app.delete("/api/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Tarea no encontrada")
        conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        conn.commit()
