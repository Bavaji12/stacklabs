from typing import Optional
from fastapi import APIRouter, Query

from app.core.dependencies import CurrentUser, DBSession
from app.core.permissions import require_manager_or_admin
from app.models.project import ProjectStatus
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.utils.pagination import PaginatedResponse, compute_total_pages
from app.services import project_service

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("", response_model=PaginatedResponse[ProjectResponse])
def list_projects(
    db: DBSession,
    current_user: CurrentUser,
    status: Optional[ProjectStatus] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    skip = (page - 1) * page_size
    projects, total = project_service.list_projects(db, current_user, status, search, skip, page_size)
    return PaginatedResponse(
        items=projects,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=compute_total_pages(total, page_size),
    )


@router.post("", response_model=ProjectResponse, status_code=201)
def create_project(data: ProjectCreate, db: DBSession, current_user: CurrentUser):
    require_manager_or_admin(current_user)
    return project_service.create_project(db, data, current_user)


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: DBSession, current_user: CurrentUser):
    return project_service.get_project_or_404(db, project_id)


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: int, data: ProjectUpdate, db: DBSession, current_user: CurrentUser):
    require_manager_or_admin(current_user)
    return project_service.update_project(db, project_id, data, current_user)


@router.patch("/{project_id}/archive", response_model=ProjectResponse)
def archive_project(project_id: int, db: DBSession, current_user: CurrentUser):
    require_manager_or_admin(current_user)
    return project_service.archive_project(db, project_id, current_user)
