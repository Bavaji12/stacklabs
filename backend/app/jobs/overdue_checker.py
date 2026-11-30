import logging
from datetime import datetime, timezone
from sqlalchemy import select, and_
from sqlalchemy.orm import Session

from app.database.connection import SessionLocal
from app.models.task import Task, TaskStatus
from app.models.notification import Notification
from app.services.notification_service import create_notification, log_activity

logger = logging.getLogger(__name__)


def check_overdue_tasks() -> None:
    """
    Scheduled job: finds tasks past their deadline (non-completed) and creates
    a single overdue notification per task (idempotent — skips if already sent).
    """
    db: Session = SessionLocal()
    try:
        now = datetime.now(timezone.utc)

        overdue_tasks = list(
            db.scalars(
                select(Task).where(
                    and_(
                        Task.deadline < now,
                        Task.status != TaskStatus.COMPLETED,
                        Task.assignee_id.is_not(None),
                    )
                )
            )
        )

        for task in overdue_tasks:
            # Idempotency: check if an overdue notification already exists for this task
            existing = db.scalar(
                select(Notification).where(
                    and_(
                        Notification.user_id == task.assignee_id,
                        Notification.notification_type == "TASK_OVERDUE",
                        Notification.message.contains(f"[task:{task.id}]"),
                    )
                )
            )
            if existing:
                continue

            create_notification(
                db=db,
                user_id=task.assignee_id,
                title="Task Overdue",
                message=f'Your task "{task.title}" is overdue. [task:{task.id}]',
                notification_type="TASK_OVERDUE",
            )
            log_activity(
                db=db,
                actor_id=None,
                action="TASK_OVERDUE",
                description=f'Task "{task.title}" (id={task.id}) is overdue.',
                task_id=task.id,
                project_id=task.project_id,
            )

        if overdue_tasks:
            db.commit()
            logger.info(f"Overdue check: processed {len(overdue_tasks)} overdue tasks.")
        else:
            logger.debug("Overdue check: no overdue tasks found.")
    except Exception as exc:
        logger.exception(f"Error in overdue task checker: {exc}")
        db.rollback()
    finally:
        db.close()
