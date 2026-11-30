from app.tests.conftest import auth_headers


def test_optimistic_locking_rejects_stale_version(client, seed_users):
    mgr_headers = auth_headers(seed_users["manager"])
    proj = client.post("/api/projects", headers=mgr_headers, json={
        "name": "Concurrency Project",
        "manager_id": seed_users["manager"].id,
    }).json()
    task = client.post("/api/tasks", headers=mgr_headers, json={
        "title": "Concurrent Task",
        "project_id": proj["id"],
        "assignee_id": seed_users["emp1"].id,
    }).json()
    assert task["version"] == 1

    # First update succeeds and bumps version to 2
    res1 = client.put(f"/api/tasks/{task['id']}", headers=mgr_headers, json={
        "title": "Updated by User A",
        "version": 1,
    })
    assert res1.status_code == 200
    assert res1.json()["version"] == 2
    assert res1.json()["title"] == "Updated by User A"

    # Second update with stale version=1 must fail with 409 Conflict
    res2 = client.put(f"/api/tasks/{task['id']}", headers=mgr_headers, json={
        "title": "Stale Overwrite by User B",
        "version": 1,
    })
    assert res2.status_code == 409

    # Confirm DB value was NOT overwritten
    fetched = client.get(f"/api/tasks/{task['id']}", headers=mgr_headers).json()
    assert fetched["title"] == "Updated by User A"
    assert fetched["version"] == 2
