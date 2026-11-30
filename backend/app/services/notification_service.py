from typing import Optional, Any
from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.models.activity import ActivityLog


def create_notification(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    notification_type: str,
    commit: bool = False,
) -> Notification:
    notif = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type,
        is_read=False,
    )
    db.add(notif)
    if commit:
        db.commit()
        db.refresh(notif)
    return notif


def log_activity(
    db: Session,
    actor_id: Optional[int],
    action: str,
    description: str,
    task_id: Optional[int] = None,
    project_id: Optional[int] = None,
    old_value: Optional[Any] = None,
    new_value: Optional[Any] = None,
    commit: bool = False,
) -> ActivityLog:
    log = ActivityLog(
        actor_id=actor_id,
        action=action,
        description=description,
        task_id=task_id,
        project_id=project_id,
        old_value=old_value,
        new_value=new_value,
    )
    db.add(log)
    if commit:
        db.commit()
        db.refresh(log)
    return log
