from typing import Optional
from fastapi import APIRouter, Query, HTTPException, status

from app.core.dependencies import CurrentUser, DBSession
from app.core.permissions import require_admin, require_manager_or_admin
from app.models.user import UserRole
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.utils.pagination import PaginatedResponse, compute_total_pages
from app.services import user_service

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=PaginatedResponse[UserResponse])
def list_users(
    db: DBSession,
    current_user: CurrentUser,
    role: Optional[UserRole] = None,
    is_active: Optional[bool] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    require_manager_or_admin(current_user)
    skip = (page - 1) * page_size
    users, total = user_service.list_users(db, role, is_active, search, skip, page_size)
    return PaginatedResponse(
        items=users,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=compute_total_pages(total, page_size),
    )


@router.post("", response_model=UserResponse, status_code=201)
def create_user(data: UserCreate, db: DBSession, current_user: CurrentUser):
    require_admin(current_user)
    return user_service.create_user(db, data)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: DBSession, current_user: CurrentUser):
    if current_user.role == UserRole.EMPLOYEE and current_user.id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return user_service.get_user_or_404(db, user_id)


@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, data: UserUpdate, db: DBSession, current_user: CurrentUser):
    require_admin(current_user)
    return user_service.update_user(db, user_id, data)


@router.patch("/{user_id}/deactivate", response_model=UserResponse)
def deactivate_user(user_id: int, db: DBSession, current_user: CurrentUser):
    require_admin(current_user)
    if current_user.id == user_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot deactivate yourself")
    return user_service.deactivate_user(db, user_id)
