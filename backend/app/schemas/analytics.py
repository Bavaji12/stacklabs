from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class TasksByStatus(BaseModel):
    status: str
    count: int


class TasksByPriority(BaseModel):
    priority: str
    count: int


class TasksByEmployee(BaseModel):
    employee_id: int
    employee_name: str
    total: int
    completed: int
    in_progress: int
    overdue: int


class OverviewResponse(BaseModel):
    total_projects: int
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    overdue_tasks: int
    active_projects: int
    total_users: int
    active_employees: int


class EmployeePerformance(BaseModel):
    employee_id: int
    employee_name: str
    completed_tasks: int
    total_tasks: int
    completion_rate: float
    avg_days_to_complete: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)
