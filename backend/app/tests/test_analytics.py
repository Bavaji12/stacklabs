from datetime import datetime, timedelta, timezone
from app.tests.conftest import auth_headers


def test_analytics_reflects_real_database_counts(client, seed_users):
    mgr_headers = auth_headers(seed_users["manager"])
    proj = client.post("/api/projects", headers=mgr_headers, json={
        "name": "Analytics Project",
        "manager_id": seed_users["manager"].id,
    }).json()

    past = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
    future = (datetime.now(timezone.utc) + timedelta(days=5)).isoformat()

    t1 = client.post("/api/tasks", headers=mgr_headers, json={
        "title": "Completed Task",
        "project_id": proj["id"],
        "assignee_id": seed_users["emp1"].id,
        "priority": "HIGH",
        "deadline": future,
    }).json()
    client.patch(f"/api/tasks/{t1['id']}/status", headers=mgr_headers, json={
        "status": "COMPLETED", "version": 1,
    })

    # Overdue task
    client.post("/api/tasks", headers=mgr_headers, json={
        "title": "Overdue Task",
        "project_id": proj["id"],
        "assignee_id": seed_users["emp2"].id,
        "priority": "CRITICAL",
        "deadline": past,
    })

    overview = client.get("/api/analytics/overview", headers=mgr_headers).json()
    assert overview["total_projects"] == 1
    assert overview["total_tasks"] == 2
    assert overview["completed_tasks"] == 1
    assert overview["pending_tasks"] == 1
    assert overview["overdue_tasks"] == 1

    overdue = client.get("/api/analytics/overdue-tasks", headers=mgr_headers).json()
    assert len(overdue) == 1
    assert overdue[0]["title"] == "Overdue Task"
