from pydantic import BaseModel, Field
from typing import Optional


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, example="Valgeir")
    age: int = Field(..., gt=0, example=35)


class UserOut(BaseModel):
    id: int
    name: str
    age: int


class UserListOut(BaseModel):
    id: int
    name: str
    age: int
    total_tasks: int
    pending_tasks: int


class DeleteUserOut(BaseModel):
    message: str
    deleted_user: UserOut


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, example="Buy milk")
    user_id: int = Field(..., gt=0, example=1)


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200, example="Buy bread")
    user_id: Optional[int] = Field(None, gt=0, example=2)


class TaskOut(BaseModel):
    id: int
    title: str
    user_id: int
    done: int


class TaskListOut(BaseModel):
    id: int
    title: str
    done: int
    user: str


class TaskUserOut(BaseModel):
    id: int
    title: str
    done: int


class DeleteTaskOut(BaseModel):
    deleted_task_id: int


class ToggleTaskOut(BaseModel):
    task_id: int
    done: int


class UpdateTaskOut(BaseModel):
    message: str
    task: TaskOut
        
        
class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100, example="Sandra")
    age: Optional[int] = Field(None, gt=0, example=37)


class UpdateUserOut(BaseModel):
    message: str
    user: UserOut