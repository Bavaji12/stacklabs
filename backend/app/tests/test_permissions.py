from app.tests.conftest import auth_headers


def test_employee_cannot_access_admin_apis(client, seed_users):
    emp_headers = auth_headers(seed_users["emp1"])
    assert client.post("/api/users", headers=emp_headers, json={
        "full_name": "New User", "email": "x@test.dev", "password": "Password@123"
    }).status_code == 403
    assert client.get("/api/analytics/overview", headers=emp_headers).status_code == 403


def test_manager_cannot_create_users(client, seed_users):
    mgr_headers = auth_headers(seed_users["manager"])
    res = client.post("/api/users", headers=mgr_headers, json={
        "full_name": "New User", "email": "x@test.dev", "password": "Password@123"
    })
    assert res.status_code == 403


def test_employee_cannot_access_other_employee_task(client, seed_users):
    mgr_headers = auth_headers(seed_users["manager"])
    emp2_headers = auth_headers(seed_users["emp2"])

    proj = client.post("/api/projects", headers=mgr_headers, json={
        "name": "Perm Project",
        "manager_id": seed_users["manager"].id,
    }).json()
    task = client.post("/api/tasks", headers=mgr_headers, json={
        "title": "Emp1 Only Task",
        "project_id": proj["id"],
        "assignee_id": seed_users["emp1"].id,
    }).json()

    assert client.get(f"/api/tasks/{task['id']}", headers=emp2_headers).status_code == 403
    assert client.patch(f"/api/tasks/{task['id']}/status", headers=emp2_headers, json={
        "status": "IN_PROGRESS",
        "version": 1,
    }).status_code == 403
