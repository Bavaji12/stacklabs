from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, Field

from app.models.project import ProjectStatus
from app.schemas.user import UserSummary


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=160)
    description: Optional[str] = None
    manager_id: int
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=160)
    description: Optional[str] = None
    manager_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[ProjectStatus] = None


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    manager_id: int
    manager: Optional[UserSummary] = None
    start_date: Optional[date]
    end_date: Optional[date]
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
