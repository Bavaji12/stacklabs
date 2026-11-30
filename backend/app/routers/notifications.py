from fastapi import APIRouter, Query
from sqlalchemy import select, func

from app.core.dependencies import CurrentUser, DBSession
from app.models.notification import Notification
from app.schemas.notification import NotificationResponse
from app.utils.pagination import PaginatedResponse, compute_total_pages

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=PaginatedResponse[NotificationResponse])
def list_notifications(
    db: DBSession,
    current_user: CurrentUser,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    skip = (page - 1) * page_size
    stmt = (
        select(Notification)
        .where(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
    )
    count_stmt = select(func.count()).select_from(Notification).where(Notification.user_id == current_user.id)
    total = db.scalar(count_stmt) or 0
    items = list(db.scalars(stmt.offset(skip).limit(page_size)))
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=compute_total_pages(total, page_size),
    )


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
def mark_read(notification_id: int, db: DBSession, current_user: CurrentUser):
    from fastapi import HTTPException, status
    notif = db.get(Notification, notification_id)
    if not notif or notif.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    notif.is_read = True
    db.commit()
    db.refresh(notif)
    return notif


@router.patch("/read-all", status_code=204)
def mark_all_read(db: DBSession, current_user: CurrentUser):
    from sqlalchemy import update
    db.execute(
        update(Notification)
        .where(Notification.user_id == current_user.id, Notification.is_read == False)
        .values(is_read=True)
    )
    db.commit()
