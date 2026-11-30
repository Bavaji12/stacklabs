from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from fastapi import HTTPException, status

from app.models.project import Project, ProjectStatus
from app.models.user import User, UserRole
from app.schemas.project import ProjectCreate, ProjectUpdate


def list_projects(
    db: Session,
    current_user: User,
    status_filter: Optional[ProjectStatus] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[Project], int]:
    stmt = select(Project)
    count_stmt = select(func.count()).select_from(Project)

    # Managers see only their own projects; Admins see all
    if current_user.role == UserRole.MANAGER:
        stmt = stmt.where(Project.manager_id == current_user.id)
        count_stmt = count_stmt.where(Project.manager_id == current_user.id)
    elif current_user.role == UserRole.EMPLOYEE:
        # Employees see projects that have tasks assigned to them
        from app.models.task import Task
        sub = select(Task.project_id).where(Task.assignee_id == current_user.id).scalar_subquery()
        stmt = stmt.where(Project.id.in_(sub))
        count_stmt = count_stmt.where(Project.id.in_(sub))

    if status_filter:
        stmt = stmt.where(Project.status == status_filter)
        count_stmt = count_stmt.where(Project.status == status_filter)
    if search:
        like = f"%{search}%"
        stmt = stmt.where(Project.name.ilike(like))
        count_stmt = count_stmt.where(Project.name.ilike(like))

    total = db.scalar(count_stmt) or 0
    projects = list(db.scalars(stmt.offset(skip).limit(limit)))
    return projects, total


def get_project_or_404(db: Session, project_id: int) -> Project:
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


def create_project(db: Session, data: ProjectCreate, current_user: User) -> Project:
    # Validate manager exists and has manager/admin role
    manager = db.get(User, data.manager_id)
    if not manager or manager.role not in (UserRole.MANAGER, UserRole.ADMIN):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid manager")
    project = Project(
        name=data.name,
        description=data.description,
        manager_id=data.manager_id,
        start_date=data.start_date,
        end_date=data.end_date,
        status=ProjectStatus.ACTIVE,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def update_project(db: Session, project_id: int, data: ProjectUpdate, current_user: User) -> Project:
    project = get_project_or_404(db, project_id)
    if current_user.role == UserRole.MANAGER and project.manager_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot modify another manager's project")
    updates = data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project


def archive_project(db: Session, project_id: int, current_user: User) -> Project:
    project = get_project_or_404(db, project_id)
    if current_user.role == UserRole.MANAGER and project.manager_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot archive another manager's project")
    project.status = ProjectStatus.ARCHIVED
    db.commit()
    db.refresh(project)
    return project
