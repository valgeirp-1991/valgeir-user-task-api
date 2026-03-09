from fastapi import APIRouter, HTTPException
from app.db import get_connection
from app.schemas import (
    TaskCreate,
    TaskUpdate,
    TaskOut,
    TaskListOut,
    TaskUserOut,
    DeleteTaskOut,
    ToggleTaskOut,
    UpdateTaskOut,
)
router = APIRouter(tags=["Tasks"])


@router.post(
    "/tasks",
    status_code=201,
    response_model=TaskOut,
    summary="Create a new task",
    description="Creates a new task and assigns it to a specific user."
)
def create_task(payload: TaskCreate):
    title = payload.title.strip()

    if title == "":
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    if payload.user_id <= 0:
        raise HTTPException(status_code=400, detail="user_id must be a positive integer")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM users WHERE id = ?", (payload.user_id,))
    if cur.fetchone() is None:
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")

    cur.execute(
        "INSERT INTO tasks (title, user_id, done) VALUES (?, ?, 0)",
        (title, payload.user_id),
    )

    conn.commit()
    new_id = cur.lastrowid
    conn.close()

    return {"id": new_id, "title": title, "user_id": payload.user_id, "done": 0}


@router.get(
    "/tasks",
    response_model=list[TaskListOut],
    summary="List all tasks",
    description="Returns all tasks with their status and the user who owns them."
)
def list_tasks():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT tasks.id, tasks.title, tasks.done, users.name AS user
        FROM tasks
        JOIN users ON tasks.user_id = users.id
        ORDER BY tasks.done ASC, tasks.id ASC
    """)

    rows = cur.fetchall()
    conn.close()

    return [dict(r) for r in rows]


@router.get(
    "/users/{user_id}/tasks",
    response_model=list[TaskUserOut],
    summary="List tasks for one user",
    description="Returns all tasks that belong to a specific user."
)
def tasks_for_user(user_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM users WHERE id = ?", (user_id,))
    user = cur.fetchone()

    if user is None:
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")

    cur.execute("""
        SELECT id, title, done
        FROM tasks
        WHERE user_id = ?
        ORDER BY done ASC, id ASC
    """, (user_id,))

    rows = cur.fetchall()
    conn.close()

    return [dict(r) for r in rows]


@router.patch(
    "/tasks/{task_id}",
    response_model=UpdateTaskOut,
    summary="Update a task",
    description="Updates a task title or moves the task to another user."
)
def update_task(task_id: int, payload: TaskUpdate):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, title, user_id, done FROM tasks WHERE id = ?", (task_id,))
    task = cur.fetchone()

    if task is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")

    new_title = task["title"]
    new_user_id = task["user_id"]

    if payload.title is not None:
        title = payload.title.strip()
        if title == "":
            conn.close()
            raise HTTPException(status_code=400, detail="Title cannot be empty")
        new_title = title

    if payload.user_id is not None:
        cur.execute("SELECT id FROM users WHERE id = ?", (payload.user_id,))
        user = cur.fetchone()

        if user is None:
            conn.close()
            raise HTTPException(status_code=404, detail="New user not found")

        new_user_id = payload.user_id

    cur.execute(
        "UPDATE tasks SET title = ?, user_id = ? WHERE id = ?",
        (new_title, new_user_id, task_id)
    )
    conn.commit()

    cur.execute("SELECT id, title, user_id, done FROM tasks WHERE id = ?", (task_id,))
    updated_task = cur.fetchone()
    conn.close()

    return {
        "message": "Task updated",
        "task": dict(updated_task)
    }
@router.patch(
    "/tasks/{task_id}/toggle",
    response_model=ToggleTaskOut,
    summary="Toggle task done status",
    description="Toggles a task between done and not done."
)
def toggle_task(task_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT done FROM tasks WHERE id = ?", (task_id,))
    task = cur.fetchone()

    if task is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")

    new_done = 0 if task["done"] == 1 else 1

    cur.execute(
        "UPDATE tasks SET done = ? WHERE id = ?",
        (new_done, task_id)
    )

    conn.commit()
    conn.close()

    return {"task_id": task_id, "done": new_done}


@router.delete(
    "/tasks/{task_id}",
    response_model=DeleteTaskOut,
    summary="Delete a task",
    description="Deletes a task by its ID."
)
def delete_task(task_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()

    deleted = cur.rowcount
    conn.close()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"deleted_task_id": task_id}