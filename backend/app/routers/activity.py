from fastapi import APIRouter, Query
from sqlalchemy import select, func

from app.core.dependencies import CurrentUser, DBSession
from app.models.activity import ActivityLog
from app.schemas.activity import ActivityLogResponse
from app.utils.pagination import PaginatedResponse, compute_total_pages

router = APIRouter(prefix="/activity", tags=["Activity"])


@router.get("", response_model=PaginatedResponse[ActivityLogResponse])
def list_activity(
    db: DBSession,
    current_user: CurrentUser,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    skip = (page - 1) * page_size
    stmt = select(ActivityLog).order_by(ActivityLog.created_at.desc())
    count_stmt = select(func.count()).select_from(ActivityLog)

    from app.models.user import UserRole
    if current_user.role == UserRole.EMPLOYEE:
        stmt = stmt.where(ActivityLog.actor_id == current_user.id)
        count_stmt = count_stmt.where(ActivityLog.actor_id == current_user.id)

    total = db.scalar(count_stmt) or 0
    items = list(db.scalars(stmt.offset(skip).limit(page_size)))
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=compute_total_pages(total, page_size),
    )
