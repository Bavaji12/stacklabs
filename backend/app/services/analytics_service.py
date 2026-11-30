from sqlalchemy.orm import Session
from sqlalchemy import select, func, case, extract, and_
from datetime import timezone

from app.models.task import Task, TaskStatus, TaskPriority
from app.models.project import Project, ProjectStatus
from app.models.user import User, UserRole
from app.schemas.analytics import (
    OverviewResponse,
    TasksByStatus,
    TasksByPriority,
    TasksByEmployee,
    EmployeePerformance,
)
from app.utils.datetime_utils import utcnow


def _overdue_condition():
    now = utcnow()
    return and_(Task.deadline < now, Task.status != TaskStatus.COMPLETED)


def get_overview(db: Session) -> OverviewResponse:
    total_tasks = db.scalar(select(func.count()).select_from(Task)) or 0
    completed_tasks = db.scalar(select(func.count()).select_from(Task).where(Task.status == TaskStatus.COMPLETED)) or 0
    pending_tasks = total_tasks - completed_tasks
    overdue_tasks = db.scalar(select(func.count()).select_from(Task).where(_overdue_condition())) or 0
    total_projects = db.scalar(select(func.count()).select_from(Project)) or 0
    active_projects = db.scalar(select(func.count()).select_from(Project).where(Project.status == ProjectStatus.ACTIVE)) or 0
    total_users = db.scalar(select(func.count()).select_from(User)) or 0
    active_employees = db.scalar(
        select(func.count()).select_from(User).where(User.role == UserRole.EMPLOYEE, User.is_active == True)
    ) or 0
    return OverviewResponse(
        total_projects=total_projects,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        overdue_tasks=overdue_tasks,
        active_projects=active_projects,
        total_users=total_users,
        active_employees=active_employees,
    )


def get_tasks_by_status(db: Session) -> list[TasksByStatus]:
    rows = db.execute(
        select(Task.status, func.count().label("count")).group_by(Task.status)
    ).all()
    return [TasksByStatus(status=r.status.value, count=r.count) for r in rows]


def get_tasks_by_priority(db: Session) -> list[TasksByPriority]:
    rows = db.execute(
        select(Task.priority, func.count().label("count")).group_by(Task.priority)
    ).all()
    return [TasksByPriority(priority=r.priority.value, count=r.count) for r in rows]


def get_tasks_by_employee(db: Session) -> list[TasksByEmployee]:
    now = utcnow()
    rows = db.execute(
        select(
            User.id,
            User.full_name,
            func.count(Task.id).label("total"),
            func.sum(case((Task.status == TaskStatus.COMPLETED, 1), else_=0)).label("completed"),
            func.sum(case((Task.status == TaskStatus.IN_PROGRESS, 1), else_=0)).label("in_progress"),
            func.sum(case(
                (and_(Task.deadline < now, Task.status != TaskStatus.COMPLETED), 1),
                else_=0
            )).label("overdue"),
        )
        .join(Task, Task.assignee_id == User.id, isouter=True)
        .where(User.role == UserRole.EMPLOYEE)
        .group_by(User.id, User.full_name)
    ).all()
    return [
        TasksByEmployee(
            employee_id=r.id,
            employee_name=r.full_name,
            total=r.total or 0,
            completed=r.completed or 0,
            in_progress=r.in_progress or 0,
            overdue=r.overdue or 0,
        )
        for r in rows
    ]


def get_employee_performance(db: Session) -> list[EmployeePerformance]:
    rows = db.execute(
        select(
            User.id,
            User.full_name,
            func.count(Task.id).label("total"),
            func.sum(case((Task.status == TaskStatus.COMPLETED, 1), else_=0)).label("completed"),
        )
        .join(Task, Task.assignee_id == User.id, isouter=True)
        .where(User.role == UserRole.EMPLOYEE)
        .group_by(User.id, User.full_name)
    ).all()

    result = []
    for r in rows:
        total = r.total or 0
        completed = r.completed or 0
        rate = round(completed / total * 100, 1) if total > 0 else 0.0
        result.append(EmployeePerformance(
            employee_id=r.id,
            employee_name=r.full_name,
            completed_tasks=completed,
            total_tasks=total,
            completion_rate=rate,
        ))
    return result


def get_overdue_tasks(db: Session) -> list[Task]:
    tasks = list(db.scalars(select(Task).where(_overdue_condition())))
    return tasks
