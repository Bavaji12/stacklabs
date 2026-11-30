from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

from app.models.task import TaskPriority, TaskStatus
from app.schemas.user import UserSummary
from app.schemas.project import ProjectResponse


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    description: Optional[str] = None
    project_id: int
    assignee_id: Optional[int] = None
    deadline: Optional[datetime] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    status: TaskStatus = TaskStatus.TODO


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=200)
    description: Optional[str] = None
    assignee_id: Optional[int] = None
    deadline: Optional[datetime] = None
    priority: Optional[TaskPriority] = None
    status: Optional[TaskStatus] = None
    version: int = Field(..., description="Current task version for optimistic locking")


class TaskStatusUpdate(BaseModel):
    status: TaskStatus
    version: int = Field(..., description="Current task version for optimistic locking")


class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    project_id: int
    assignee_id: Optional[int]
    created_by: int
    deadline: Optional[datetime]
    priority: TaskPriority
    status: TaskStatus
    completed_at: Optional[datetime]
    version: int
    is_overdue: bool = False
    created_at: datetime
    updated_at: datetime
    assignee: Optional[UserSummary] = None
    creator: Optional[UserSummary] = None

    model_config = {"from_attributes": True}
