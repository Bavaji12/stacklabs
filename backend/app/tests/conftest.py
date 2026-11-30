import os
os.environ["ENABLE_SCHEDULER"] = "false"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.connection import get_db
from app.main import app
from app.models.user import User, UserRole
from app.core.security import hash_password, create_access_token


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def seed_users(db_session):
    admin = User(
        full_name="Test Admin",
        email="admin@test.dev",
        hashed_password=hash_password("Pass@1234"),
        role=UserRole.ADMIN,
        is_active=True,
    )
    manager = User(
        full_name="Test Manager",
        email="manager@test.dev",
        hashed_password=hash_password("Pass@1234"),
        role=UserRole.MANAGER,
        is_active=True,
    )
    emp1 = User(
        full_name="Test Emp1",
        email="emp1@test.dev",
        hashed_password=hash_password("Pass@1234"),
        role=UserRole.EMPLOYEE,
        is_active=True,
    )
    emp2 = User(
        full_name="Test Emp2",
        email="emp2@test.dev",
        hashed_password=hash_password("Pass@1234"),
        role=UserRole.EMPLOYEE,
        is_active=True,
    )
    db_session.add_all([admin, manager, emp1, emp2])
    db_session.commit()
    for u in (admin, manager, emp1, emp2):
        db_session.refresh(u)
    return {"admin": admin, "manager": manager, "emp1": emp1, "emp2": emp2}


def auth_headers(user: User) -> dict[str, str]:
    token = create_access_token(subject=user.id, role=user.role.value)
    return {"Authorization": f"Bearer {token}"}
