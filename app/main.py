from fastapi import FastAPI
from app.db import setup_tables
from app.routes import users, tasks, stats

app = FastAPI(
    title="Valgeir Users & Tasks API",
    description="""
A simple REST API built with FastAPI and SQLite.

Features:
- User CRUD
- Task CRUD
- Task toggle status
- User and task statistics
- Automatic interactive API documentation
""",
    version="1.0.0"
)

setup_tables()

app.include_router(users.router)
app.include_router(tasks.router)
app.include_router(stats.router)


@app.get(
    "/health",
    tags=["Health"],
    summary="Check API status",
    description="Simple endpoint used to verify that the API is running."
)
def health():
    return {"status": "API running"}