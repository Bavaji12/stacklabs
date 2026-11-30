from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, func, update as sql_update
from fastapi import HTTPException, status

from app.models.task import Task, TaskStatus
from app.models.project import Project
from app.models.user import User, UserRole
from app.schemas.task import TaskCreate, TaskUpdate, TaskStatusUpdate
from app.utils.datetime_utils import utcnow
from app.core.exceptions import ConflictException


def _check_task_access(task: Task, current_user: User) -> None:
    """Ensure the user has permission to modify this task."""
    if current_user.role == UserRole.EMPLOYEE:
        if task.assignee_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only modify your own tasks",
            )


def _is_overdue(task: Task) -> bool:
    if task.status == TaskStatus.COMPLETED or task.deadline is None:
        return False
    deadline = task.deadline
    now = utcnow()
    # Normalize to UTC if deadline is naive
    if deadline.tzinfo is None:
        from datetime import timezone
        deadline = deadline.replace(tzinfo=timezone.utc)
    return deadline < now


def enrich_task(task: Task) -> Task:
    """Attach computed is_overdue field to task object."""
    task.is_overdue = _is_overdue(task)
    return task


def list_tasks(
    db: Session,
    current_user: User,
    project_id: Optional[int] = None,
    status_filter: Optional[TaskStatus] = None,
    assignee_id: Optional[int] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[Task], int]:
    stmt = select(Task)
    count_stmt = select(func.count()).select_from(Task)

    if current_user.role == UserRole.EMPLOYEE:
        stmt = stmt.where(Task.assignee_id == current_user.id)
        count_stmt = count_stmt.where(Task.assignee_id == current_user.id)
    elif current_user.role == UserRole.MANAGER:
        sub = select(Project.id).where(Project.manager_id == current_user.id).scalar_subquery()
        stmt = stmt.where(Task.project_id.in_(sub))
        count_stmt = count_stmt.where(Task.project_id.in_(sub))

    if project_id:
        stmt = stmt.where(Task.project_id == project_id)
        count_stmt = count_stmt.where(Task.project_id == project_id)
    if status_filter:
        stmt = stmt.where(Task.status == status_filter)
        count_stmt = count_stmt.where(Task.status == status_filter)
    if assignee_id:
        stmt = stmt.where(Task.assignee_id == assignee_id)
        count_stmt = count_stmt.where(Task.assignee_id == assignee_id)
    if search:
        like = f"%{search}%"
        stmt = stmt.where(Task.title.ilike(like))
        count_stmt = count_stmt.where(Task.title.ilike(like))

    total = db.scalar(count_stmt) or 0
    tasks = list(db.scalars(stmt.offset(skip).limit(limit)))
    for t in tasks:
        enrich_task(t)
    return tasks, total


def get_task_or_404(db: Session, task_id: int) -> Task:
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    enrich_task(task)
    return task


def create_task(db: Session, data: TaskCreate, current_user: User) -> Task:
    # Validate project exists
    project = db.get(Project, data.project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if current_user.role == UserRole.MANAGER and project.manager_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your project")

    task = Task(
        title=data.title,
        description=data.description,
        project_id=data.project_id,
        assignee_id=data.assignee_id,
        created_by=current_user.id,
        deadline=data.deadline,
        priority=data.priority,
        status=data.status,
        version=1,
    )
    db.add(task)
    db.flush()  # get task.id before commit
    return task


def update_task_with_lock(db: Session, task_id: int, data: TaskUpdate, current_user: User) -> Task:
    """Update task with optimistic locking. Raises 409 on stale version."""
    task = get_task_or_404(db, task_id)
    _check_task_access(task, current_user)

    if data.version != task.version:
        raise ConflictException()

    updates = data.model_dump(exclude_unset=True, exclude={"version"})
    new_version = task.version + 1

    # Atomic update checking version hasn't changed in DB
    result = db.execute(
        sql_update(Task)
        .where(Task.id == task_id, Task.version == data.version)
        .values(**updates, version=new_version)
        .returning(Task)
    )
    updated = result.scalar_one_or_none()
    if updated is None:
        db.rollback()
        raise ConflictException()

    # Handle completion timestamp
    if updates.get("status") == TaskStatus.COMPLETED and task.completed_at is None:
        db.execute(
            sql_update(Task).where(Task.id == task_id).values(completed_at=utcnow())
        )

    db.commit()
    db.refresh(task)
    enrich_task(task)
    return task


def update_task_status_with_lock(db: Session, task_id: int, data: TaskStatusUpdate, current_user: User) -> Task:
    """Patch task status with optimistic locking."""
    task = get_task_or_404(db, task_id)
    _check_task_access(task, current_user)

    if data.version != task.version:
        raise ConflictException()

    new_version = task.version + 1
    extra = {}
    if data.status == TaskStatus.COMPLETED:
        extra["completed_at"] = utcnow()

    result = db.execute(
        sql_update(Task)
        .where(Task.id == task_id, Task.version == data.version)
        .values(status=data.status, version=new_version, **extra)
        .returning(Task)
    )
    updated = result.scalar_one_or_none()
    if updated is None:
        db.rollback()
        raise ConflictException()

    db.commit()
    db.refresh(task)
    enrich_task(task)
    return task


def delete_task(db: Session, task_id: int, current_user: User) -> None:
    task = get_task_or_404(db, task_id)
    if current_user.role == UserRole.EMPLOYEE:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Employees cannot delete tasks")
    db.delete(task)
    db.commit()
