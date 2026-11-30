from fastapi import APIRouter

from app.core.dependencies import CurrentUser, DBSession
from app.core.permissions import require_manager_or_admin
from app.schemas.analytics import (
    OverviewResponse,
    TasksByStatus,
    TasksByPriority,
    TasksByEmployee,
    EmployeePerformance,
)
from app.schemas.task import TaskResponse
from app.services import analytics_service
from app.services.task_service import enrich_task

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=OverviewResponse)
def overview(db: DBSession, current_user: CurrentUser):
    require_manager_or_admin(current_user)
    return analytics_service.get_overview(db)


@router.get("/tasks-by-status", response_model=list[TasksByStatus])
def tasks_by_status(db: DBSession, current_user: CurrentUser):
    require_manager_or_admin(current_user)
    return analytics_service.get_tasks_by_status(db)


@router.get("/tasks-by-priority", response_model=list[TasksByPriority])
def tasks_by_priority(db: DBSession, current_user: CurrentUser):
    require_manager_or_admin(current_user)
    return analytics_service.get_tasks_by_priority(db)


@router.get("/tasks-by-employee", response_model=list[TasksByEmployee])
def tasks_by_employee(db: DBSession, current_user: CurrentUser):
    require_manager_or_admin(current_user)
    return analytics_service.get_tasks_by_employee(db)


@router.get("/employee-performance", response_model=list[EmployeePerformance])
def employee_performance(db: DBSession, current_user: CurrentUser):
    require_manager_or_admin(current_user)
    return analytics_service.get_employee_performance(db)


@router.get("/overdue-tasks", response_model=list[TaskResponse])
def overdue_tasks(db: DBSession, current_user: CurrentUser):
    require_manager_or_admin(current_user)
    tasks = analytics_service.get_overdue_tasks(db)
    for t in tasks:
        enrich_task(t)
    return tasks
