from typing import Optional
from fastapi import APIRouter, Query

from app.core.dependencies import CurrentUser, DBSession
from app.core.permissions import require_manager_or_admin
from app.models.task import TaskStatus
from app.schemas.task import TaskCreate, TaskUpdate, TaskStatusUpdate, TaskResponse
from app.utils.pagination import PaginatedResponse, compute_total_pages
from app.services import task_service, notification_service
from app.models.user import User

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def _notify_assignment(db, task, assignee: User, actor: User):
    notification_service.create_notification(
        db=db,
        user_id=assignee.id,
        title="New Task Assigned",
        message=f'You have been assigned task "{task.title}".',
        notification_type="TASK_ASSIGNED",
    )
    notification_service.log_activity(
        db=db,
        actor_id=actor.id,
        action="TASK_CREATED",
        description=f'Task "{task.title}" created and assigned to {assignee.full_name}.',
        task_id=task.id,
        project_id=task.project_id,
        new_value={"title": task.title, "assignee_id": task.assignee_id},
    )


@router.get("", response_model=PaginatedResponse[TaskResponse])
def list_tasks(
    db: DBSession,
    current_user: CurrentUser,
    project_id: Optional[int] = None,
    status: Optional[TaskStatus] = None,
    assignee_id: Optional[int] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    skip = (page - 1) * page_size
    tasks, total = task_service.list_tasks(db, current_user, project_id, status, assignee_id, search, skip, page_size)
    return PaginatedResponse(
        items=tasks,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=compute_total_pages(total, page_size),
    )


@router.post("", response_model=TaskResponse, status_code=201)
def create_task(data: TaskCreate, db: DBSession, current_user: CurrentUser):
    require_manager_or_admin(current_user)
    task = task_service.create_task(db, data, current_user)

    if task.assignee_id:
        assignee = db.get(User, task.assignee_id)
        if assignee:
            _notify_assignment(db, task, assignee, current_user)
    else:
        notification_service.log_activity(
            db=db,
            actor_id=current_user.id,
            action="TASK_CREATED",
            description=f'Task "{task.title}" created (unassigned).',
            task_id=task.id,
            project_id=task.project_id,
            new_value={"title": task.title},
        )

    db.commit()
    db.refresh(task)
    task_service.enrich_task(task)
    return task


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: DBSession, current_user: CurrentUser):
    task = task_service.get_task_or_404(db, task_id)
    from app.models.user import UserRole
    if current_user.role == UserRole.EMPLOYEE and task.assignee_id != current_user.id:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return task


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, data: TaskUpdate, db: DBSession, current_user: CurrentUser):
    old_task = task_service.get_task_or_404(db, task_id)
    old_status = old_task.status.value

    task = task_service.update_task_with_lock(db, task_id, data, current_user)

    notification_service.log_activity(
        db=db,
        actor_id=current_user.id,
        action="TASK_UPDATED",
        description=f'Task "{task.title}" updated.',
        task_id=task.id,
        project_id=task.project_id,
        old_value={"status": old_status},
        new_value={"status": task.status.value},
    )
    db.commit()
    return task


@router.patch("/{task_id}/status", response_model=TaskResponse)
def update_task_status(task_id: int, data: TaskStatusUpdate, db: DBSession, current_user: CurrentUser):
    old_task = task_service.get_task_or_404(db, task_id)
    old_status = old_task.status.value

    task = task_service.update_task_status_with_lock(db, task_id, data, current_user)

    notification_service.log_activity(
        db=db,
        actor_id=current_user.id,
        action="TASK_STATUS_CHANGED",
        description=f'Task "{task.title}" status changed from {old_status} to {task.status.value}.',
        task_id=task.id,
        project_id=task.project_id,
        old_value={"status": old_status},
        new_value={"status": task.status.value},
    )
    db.commit()
    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, db: DBSession, current_user: CurrentUser):
    task_service.delete_task(db, task_id, current_user)


@router.get("/{task_id}/activity")
def get_task_activity(
    task_id: int,
    db: DBSession,
    current_user: CurrentUser,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    from sqlalchemy import select
    from app.models.activity import ActivityLog
    from app.schemas.activity import ActivityLogResponse
    from app.utils.pagination import compute_total_pages
    from sqlalchemy import func

    skip = (page - 1) * page_size
    stmt = select(ActivityLog).where(ActivityLog.task_id == task_id).order_by(ActivityLog.created_at.desc())
    count_stmt = select(func.count()).select_from(ActivityLog).where(ActivityLog.task_id == task_id)
    total = db.scalar(count_stmt) or 0
    logs = list(db.scalars(stmt.offset(skip).limit(page_size)))
    from app.utils.pagination import PaginatedResponse, compute_total_pages
    return PaginatedResponse(
        items=logs,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=compute_total_pages(total, page_size),
    )
