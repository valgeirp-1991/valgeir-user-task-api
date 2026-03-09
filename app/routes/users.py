from fastapi import APIRouter, HTTPException
from app.db import get_connection
from app.schemas import (
    UserCreate,
    UserUpdate,
    UserOut,
    UserListOut,
    DeleteUserOut,
    UpdateUserOut,
)

router = APIRouter(tags=["Users"])


@router.get(
    "/users",
    response_model=list[UserListOut],
    summary="List all users",
    description="Returns all users with their total number of tasks and pending tasks.",
    responses={
        200: {"description": "Successful response"},
        404: {"description": "No users found"}
    }
)
def list_users():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT 
            users.id,
            users.name,
            users.age,
            COUNT(tasks.id) AS total_tasks,
            SUM(CASE WHEN tasks.done = 0 THEN 1 ELSE 0 END) AS pending_tasks
        FROM users
        LEFT JOIN tasks ON tasks.user_id = users.id
        GROUP BY users.id, users.name, users.age
        ORDER BY users.age ASC, users.name ASC
    """)

    rows = cur.fetchall()
    conn.close()

    result = []
    for r in rows:
        d = dict(r)
        d["pending_tasks"] = d["pending_tasks"] or 0
        d["total_tasks"] = d["total_tasks"] or 0
        result.append(d)

    return result


@router.post(
    "/users",
    status_code=201,
    response_model=UserOut,
    summary="Create a new user",
    description="Creates a new user with a name and age."
)
def create_user(payload: UserCreate):
    name = payload.name.strip()

    if name == "":
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    if not name.replace(" ", "").isalpha():
        raise HTTPException(status_code=400, detail="Name must contain only letters and spaces")
    if payload.age <= 0:
        raise HTTPException(status_code=400, detail="Age must be a positive integer")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("INSERT INTO users (name, age) VALUES (?, ?)", (name, payload.age))
    conn.commit()

    new_id = cur.lastrowid
    conn.close()

    return {"id": new_id, "name": name, "age": payload.age}


@router.get(
    "/users/{user_id}",
    response_model=UserOut,
    summary="Get one user by ID",
    description="Returns a single user by their unique ID."
)
def get_user(user_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, name, age FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="User not found")

    return dict(row)


@router.patch(
    "/users/{user_id}",
    response_model=UpdateUserOut,
    summary="Update a user's name or age",
    description="Updates an existing user's name or age. You may update one or both fields."
)
def update_user(user_id: int, payload: UserUpdate):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, name, age FROM users WHERE id = ?", (user_id,))
    user = cur.fetchone()

    if user is None:
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")

    new_name = user["name"]
    new_age = user["age"]

    if payload.name is not None:
        name = payload.name.strip()

        if name == "":
            conn.close()
            raise HTTPException(status_code=400, detail="Name cannot be empty")
        if not name.replace(" ", "").isalpha():
            conn.close()
            raise HTTPException(status_code=400, detail="Name must contain only letters and spaces")

        new_name = name

    if payload.age is not None:
        if payload.age <= 0:
            conn.close()
            raise HTTPException(status_code=400, detail="Age must be a positive integer")

        new_age = payload.age

    cur.execute(
        "UPDATE users SET name = ?, age = ? WHERE id = ?",
        (new_name, new_age, user_id)
    )
    conn.commit()

    cur.execute("SELECT id, name, age FROM users WHERE id = ?", (user_id,))
    updated_user = cur.fetchone()
    conn.close()

    return {
        "message": "User updated",
        "user": dict(updated_user)
    }


@router.delete(
    "/users/{user_id}",
    response_model=DeleteUserOut,
    summary="Delete a user",
    description="Deletes a user by ID. All tasks belonging to that user are deleted automatically."
)
def delete_user(user_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, name, age FROM users WHERE id = ?", (user_id,))
    user = cur.fetchone()

    if user is None:
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")

    cur.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

    return {
        "message": "User deleted",
        "deleted_user": dict(user)
    }