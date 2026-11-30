from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel
from app.schemas.user import UserSummary


class ActivityLogResponse(BaseModel):
    id: int
    actor_id: Optional[int]
    task_id: Optional[int]
    project_id: Optional[int]
    action: str
    description: str
    old_value: Optional[Any] = None
    new_value: Optional[Any] = None
    created_at: datetime
    actor: Optional[UserSummary] = None

    model_config = {"from_attributes": True}
