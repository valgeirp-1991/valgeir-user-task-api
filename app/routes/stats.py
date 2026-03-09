from fastapi import APIRouter
from app.db import get_connection

router = APIRouter(tags=["Stats"])


@router.get(
    "/stats",
    summary="Get user and task statistics",
    description="Returns statistics about users and tasks including totals, averages and completed tasks."
)
def get_stats():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) AS total FROM users")
    total_users = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS adults FROM users WHERE age >= 18")
    adults = cur.fetchone()["adults"]

    cur.execute("SELECT MAX(age) AS oldest FROM users")
    oldest = cur.fetchone()["oldest"]

    cur.execute("SELECT MIN(age) AS youngest FROM users")
    youngest = cur.fetchone()["youngest"]

    cur.execute("SELECT AVG(age) AS avg_age FROM users")
    avg_age = cur.fetchone()["avg_age"]

    cur.execute("SELECT COUNT(*) AS total FROM tasks")
    total_tasks = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS done FROM tasks WHERE done = 1")
    done_tasks = cur.fetchone()["done"]

    cur.execute("SELECT COUNT(*) AS remaining FROM tasks WHERE done = 0")
    remaining_tasks = cur.fetchone()["remaining"]

    conn.close()

    return {
        "users": {
            "total": total_users,
            "adults": adults,
            "oldest": oldest,
            "youngest": youngest,
            "average_age": round(avg_age, 2) if avg_age else 0
        },
        "tasks": {
            "total": total_tasks,
            "done": done_tasks,
            "remaining": remaining_tasks
        }
    }