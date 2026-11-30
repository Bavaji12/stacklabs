"""
Idempotent database seed script for local demonstration.
Run from backend/:
    python -m app.utils.seed
"""
from datetime import timedelta
from sqlalchemy import select

from app.database.connection import SessionLocal
from app.models.user import User, UserRole
from app.models.project import Project, ProjectStatus
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.notification import Notification
from app.models.activity import ActivityLog
from app.core.security import hash_password
from app.utils.datetime_utils import utcnow

DEMO_PASSWORD = "Password@123"


def seed() -> None:
    db = SessionLocal()
    try:
        # Check if admin already exists — idempotent guard
        existing_admin = db.scalar(select(User).where(User.email == "admin@stacklab.dev"))
        if existing_admin:
            print("Seed data already exists — skipping.")
            return

        # 1. Users: 1 Admin, 2 Managers, 3 Employees
        admin = User(
            full_name="Alice Admin",
            email="admin@stacklab.dev",
            hashed_password=hash_password(DEMO_PASSWORD),
            role=UserRole.ADMIN,
            is_active=True,
        )
        manager1 = User(
            full_name="Bob Manager",
            email="manager1@stacklab.dev",
            hashed_password=hash_password(DEMO_PASSWORD),
            role=UserRole.MANAGER,
            is_active=True,
        )
        manager2 = User(
            full_name="Carol Manager",
            email="manager2@stacklab.dev",
            hashed_password=hash_password(DEMO_PASSWORD),
            role=UserRole.MANAGER,
            is_active=True,
        )
        emp1 = User(
            full_name="David Employee",
            email="employee1@stacklab.dev",
            hashed_password=hash_password(DEMO_PASSWORD),
            role=UserRole.EMPLOYEE,
            is_active=True,
        )
        emp2 = User(
            full_name="Eva Employee",
            email="employee2@stacklab.dev",
            hashed_password=hash_password(DEMO_PASSWORD),
            role=UserRole.EMPLOYEE,
            is_active=True,
        )
        emp3 = User(
            full_name="Frank Employee",
            email="employee3@stacklab.dev",
            hashed_password=hash_password(DEMO_PASSWORD),
            role=UserRole.EMPLOYEE,
            is_active=True,
        )
        db.add_all([admin, manager1, manager2, emp1, emp2, emp3])
        db.flush()

        now = utcnow()

        # 2. Projects: 2 Active Projects
        proj1 = Project(
            name="Core Platform Redesign",
            description="Modernize the internal API gateway, authentication layer, and SaaS dashboard.",
            manager_id=manager1.id,
            start_date=(now - timedelta(days=20)).date(),
            end_date=(now + timedelta(days=40)).date(),
            status=ProjectStatus.ACTIVE,
        )
        proj2 = Project(
            name="Data Analytics Pipeline",
            description="Build real-time reporting, ETL jobs, and executive KPI visualizations.",
            manager_id=manager2.id,
            start_date=(now - timedelta(days=10)).date(),
            end_date=(now + timedelta(days=50)).date(),
            status=ProjectStatus.ACTIVE,
        )
        db.add_all([proj1, proj2])
        db.flush()

        # 3. Tasks: 9 Tasks across statuses, priorities, and deadlines (including overdue)
        tasks_data = [
            Task(
                title="Design JWT authentication flow",
                description="Implement BCrypt hashing and stateless JWT token verification.",
                project_id=proj1.id,
                assignee_id=emp1.id,
                created_by=manager1.id,
                deadline=now - timedelta(days=3),
                priority=TaskPriority.CRITICAL,
                status=TaskStatus.COMPLETED,
                completed_at=now - timedelta(days=4),
            ),
            Task(
                title="Build role-based access middleware",
                description="Enforce ADMIN, MANAGER, and EMPLOYEE permissions on all routes.",
                project_id=proj1.id,
                assignee_id=emp1.id,
                created_by=manager1.id,
                deadline=now + timedelta(days=4),
                priority=TaskPriority.HIGH,
                status=TaskStatus.IN_PROGRESS,
            ),
            Task(
                title="Implement optimistic locking for tasks",
                description="Prevent concurrent task overwrites using version column and 409 Conflict.",
                project_id=proj1.id,
                assignee_id=emp2.id,
                created_by=manager1.id,
                deadline=now - timedelta(days=1),  # overdue
                priority=TaskPriority.CRITICAL,
                status=TaskStatus.IN_PROGRESS,
            ),
            Task(
                title="Create responsive sidebar navigation",
                description="Build collapsible role-aware sidebar in React + Tailwind CSS.",
                project_id=proj1.id,
                assignee_id=emp2.id,
                created_by=manager1.id,
                deadline=now + timedelta(days=7),
                priority=TaskPriority.MEDIUM,
                status=TaskStatus.REVIEW,
            ),
            Task(
                title="Configure Docker Compose stack",
                description="Set up PostgreSQL, FastAPI, and Vite containers with healthchecks.",
                project_id=proj1.id,
                assignee_id=emp3.id,
                created_by=manager1.id,
                deadline=now + timedelta(days=10),
                priority=TaskPriority.LOW,
                status=TaskStatus.TODO,
            ),
            Task(
                title="Write analytics SQL aggregation queries",
                description="Aggregate tasks by status, priority, and employee completion rates.",
                project_id=proj2.id,
                assignee_id=emp1.id,
                created_by=manager2.id,
                deadline=now - timedelta(days=2),  # overdue
                priority=TaskPriority.HIGH,
                status=TaskStatus.TODO,
            ),
            Task(
                title="Build Recharts analytics charts",
                description="Implement BarChart and PieChart components for analytics page.",
                project_id=proj2.id,
                assignee_id=emp2.id,
                created_by=manager2.id,
                deadline=now + timedelta(days=6),
                priority=TaskPriority.MEDIUM,
                status=TaskStatus.COMPLETED,
                completed_at=now - timedelta(days=1),
            ),
            Task(
                title="Set up APScheduler overdue job",
                description="Periodically scan overdue tasks and emit idempotent notifications.",
                project_id=proj2.id,
                assignee_id=emp3.id,
                created_by=manager2.id,
                deadline=now + timedelta(days=5),
                priority=TaskPriority.HIGH,
                status=TaskStatus.IN_PROGRESS,
            ),
            Task(
                title="Prepare Postman collection and README",
                description="Document all API endpoints, scaling strategy, and setup commands.",
                project_id=proj2.id,
                assignee_id=emp3.id,
                created_by=manager2.id,
                deadline=now + timedelta(days=12),
                priority=TaskPriority.LOW,
                status=TaskStatus.REVIEW,
            ),
        ]
        db.add_all(tasks_data)
        db.flush()

        # 4. Notifications
        notifs = [
            Notification(
                user_id=emp1.id,
                title="New Task Assigned",
                message=f'You have been assigned "{tasks_data[1].title}".',
                notification_type="TASK_ASSIGNED",
                is_read=False,
            ),
            Notification(
                user_id=emp2.id,
                title="Task Overdue",
                message=f'Your task "{tasks_data[2].title}" is overdue. [task:{tasks_data[2].id}]',
                notification_type="TASK_OVERDUE",
                is_read=False,
            ),
            Notification(
                user_id=emp3.id,
                title="New Task Assigned",
                message=f'You have been assigned "{tasks_data[7].title}".',
                notification_type="TASK_ASSIGNED",
                is_read=True,
            ),
        ]
        db.add_all(notifs)

        # 5. Activity Logs
        logs = [
            ActivityLog(
                actor_id=manager1.id,
                task_id=tasks_data[0].id,
                project_id=proj1.id,
                action="TASK_CREATED",
                description=f'Task "{tasks_data[0].title}" created and assigned to {emp1.full_name}.',
                new_value={"status": "TODO"},
            ),
            ActivityLog(
                actor_id=emp1.id,
                task_id=tasks_data[0].id,
                project_id=proj1.id,
                action="TASK_STATUS_CHANGED",
                description=f'Task "{tasks_data[0].title}" marked COMPLETED.',
                old_value={"status": "REVIEW"},
                new_value={"status": "COMPLETED"},
            ),
            ActivityLog(
                actor_id=manager2.id,
                task_id=tasks_data[5].id,
                project_id=proj2.id,
                action="TASK_CREATED",
                description=f'Task "{tasks_data[5].title}" created and assigned to {emp1.full_name}.',
                new_value={"status": "TODO"},
            ),
        ]
        db.add_all(logs)
        db.commit()
        print("Database seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
