from app.tests.conftest import auth_headers


def test_create_and_archive_project(client, seed_users):
    headers = auth_headers(seed_users["manager"])
    res = client.post("/api/projects", headers=headers, json={
        "name": "Alpha Project",
        "description": "Test project",
        "manager_id": seed_users["manager"].id,
    })
    assert res.status_code == 201
    pid = res.json()["id"]
    assert res.json()["status"] == "ACTIVE"

    arch = client.patch(f"/api/projects/{pid}/archive", headers=headers)
    assert arch.status_code == 200
    assert arch.json()["status"] == "ARCHIVED"


def test_employee_cannot_create_project(client, seed_users):
    headers = auth_headers(seed_users["emp1"])
    res = client.post("/api/projects", headers=headers, json={
        "name": "Forbidden Project",
        "manager_id": seed_users["manager"].id,
    })
    assert res.status_code == 403
