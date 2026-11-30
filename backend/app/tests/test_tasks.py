from datetime import datetime, timedelta, timezone
from app.tests.conftest import auth_headers


def test_task_lifecycle_and_notifications(client, seed_users):
    mgr_headers = auth_headers(seed_users["manager"])
    emp_headers = auth_headers(seed_users["emp1"])

    proj = client.post("/api/projects", headers=mgr_headers, json={
        "name": "Task Test Project",
        "manager_id": seed_users["manager"].id,
    }).json()

    deadline = (datetime.now(timezone.utc) + timedelta(days=3)).isoformat()
    task_res = client.post("/api/tasks", headers=mgr_headers, json={
        "title": "Build endpoint",
        "project_id": proj["id"],
        "assignee_id": seed_users["emp1"].id,
        "priority": "HIGH",
        "deadline": deadline,
    })
    assert task_res.status_code == 201
    task = task_res.json()
    assert task["version"] == 1
    assert task["status"] == "TODO"

    # Employee receives assignment notification
    notifs = client.get("/api/notifications", headers=emp_headers).json()
    assert notifs["total"] >= 1

    # Employee transitions status to COMPLETED
    comp = client.patch(f"/api/tasks/{task['id']}/status", headers=emp_headers, json={
        "status": "COMPLETED",
        "version": 1,
    })
    assert comp.status_code == 200
    assert comp.json()["status"] == "COMPLETED"
    assert comp.json()["completed_at"] is not None
    assert comp.json()["version"] == 2


def test_invalid_task_status_rejected(client, seed_users):
    mgr_headers = auth_headers(seed_users["manager"])
    proj = client.post("/api/projects", headers=mgr_headers, json={
        "name": "Validation Project",
        "manager_id": seed_users["manager"].id,
    }).json()
    task = client.post("/api/tasks", headers=mgr_headers, json={
        "title": "Validate status",
        "project_id": proj["id"],
    }).json()
    res = client.patch(f"/api/tasks/{task['id']}/status", headers=mgr_headers, json={
        "status": "INVALID_STATUS",
        "version": 1,
    })
    assert res.status_code == 422
