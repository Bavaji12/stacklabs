from app.tests.conftest import auth_headers


def test_admin_can_list_and_create_users(client, seed_users):
    headers = auth_headers(seed_users["admin"])
    res = client.get("/api/users", headers=headers)
    assert res.status_code == 200
    assert res.json()["total"] == 4

    create_res = client.post("/api/users", headers=headers, json={
        "full_name": "Created User",
        "email": "created@test.dev",
        "password": "Password@123",
        "role": "EMPLOYEE",
    })
    assert create_res.status_code == 201
    uid = create_res.json()["id"]

    deact = client.patch(f"/api/users/{uid}/deactivate", headers=headers)
    assert deact.status_code == 200
    assert deact.json()["is_active"] is False


def test_employee_cannot_list_users(client, seed_users):
    headers = auth_headers(seed_users["emp1"])
    res = client.get("/api/users", headers=headers)
    assert res.status_code == 403
