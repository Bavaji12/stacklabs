from datetime import datetime, timedelta, timezone
from sqlalchemy import select, func

from app.models.project import Project
from app.models.task import Task, TaskStatus, TaskPriority
from app.models.notification import Notification
from app.jobs import overdue_checker


def test_overdue_checker_creates_single_notification_and_ignores_completed(db_session, seed_users, monkeypatch):
    monkeypatch.setattr(overdue_checker, "SessionLocal", lambda: db_session)
    # Prevent overdue_checker.finally from closing our test session prematurely
    monkeypatch.setattr(db_session, "close", lambda: None)

    proj = Project(name="Auto Proj", manager_id=seed_users["manager"].id)
    db_session.add(proj)
    db_session.flush()

    past = datetime.now(timezone.utc) - timedelta(days=1)
    t_overdue = Task(
        title="Overdue One",
        project_id=proj.id,
        assignee_id=seed_users["emp1"].id,
        created_by=seed_users["manager"].id,
        deadline=past,
        priority=TaskPriority.HIGH,
        status=TaskStatus.IN_PROGRESS,
    )
    t_completed = Task(
        title="Completed Past",
        project_id=proj.id,
        assignee_id=seed_users["emp1"].id,
        created_by=seed_users["manager"].id,
        deadline=past,
        priority=TaskPriority.LOW,
        status=TaskStatus.COMPLETED,
    )
    db_session.add_all([t_overdue, t_completed])
    db_session.commit()

    # Run job twice
    overdue_checker.check_overdue_tasks()
    overdue_checker.check_overdue_tasks()

    count = db_session.scalar(
        select(func.count()).select_from(Notification).where(Notification.notification_type == "TASK_OVERDUE")
    )
    assert count == 1
