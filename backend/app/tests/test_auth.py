def test_register_success(client):
    res = client.post("/api/auth/register", json={
        "full_name": "New User",
        "email": "newuser@test.dev",
        "password": "Password@123",
        "role": "EMPLOYEE",
    })
    assert res.status_code == 201
    data = res.json()
    assert data["email"] == "newuser@test.dev"
    assert "hashed_password" not in data


def test_register_duplicate_email_rejected(client, seed_users):
    res = client.post("/api/auth/register", json={
        "full_name": "Duplicate",
        "email": "admin@test.dev",
        "password": "Password@123",
        "role": "EMPLOYEE",
    })
    assert res.status_code == 409


def test_login_success(client, seed_users):
    res = client.post("/api/auth/login", json={
        "email": "admin@test.dev",
        "password": "Pass@1234",
    })
    assert res.status_code == 200
    assert "access_token" in res.json()


def test_login_wrong_password_rejected(client, seed_users):
    res = client.post("/api/auth/login", json={
        "email": "admin@test.dev",
        "password": "WrongPassword",
    })
    assert res.status_code == 401


def test_invalid_token_rejected(client):
    res = client.get("/api/auth/me", headers={"Authorization": "Bearer invalid.jwt.token"})
    assert res.status_code == 401
