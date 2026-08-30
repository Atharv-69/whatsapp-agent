import pytest

def test_register_and_login_flow(client):
    # 1. Register User
    reg_resp = client.post("/api/v1/auth/register", json={
        "email": "owner@fitzonegym.com",
        "password": "strongpassword123",
        "full_name": "Vikram Malhotra",
        "business_name": "FitZone Gym Mumbai",
        "business_type_key": "gym"
    })
    assert reg_resp.status_code == 200, reg_resp.text
    data = reg_resp.json()
    assert "access_token" in data
    assert data["user"]["email"] == "owner@fitzonegym.com"
    assert data["business"]["name"] == "FitZone Gym Mumbai"

    # 2. Duplicate Registration Rejection
    dup_resp = client.post("/api/v1/auth/register", json={
        "email": "owner@fitzonegym.com",
        "password": "anotherpassword",
        "full_name": "Duplicate",
        "business_name": "Another Gym",
        "business_type_key": "gym"
    })
    assert dup_resp.status_code == 400

    # 3. Login
    login_resp = client.post("/api/v1/auth/login", json={
        "email": "owner@fitzonegym.com",
        "password": "strongpassword123"
    })
    assert login_resp.status_code == 200
    login_data = login_resp.json()
    token = login_data["access_token"]
    assert token

    # 4. Access Protected Route /me
    me_resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    me_data = me_resp.json()
    assert me_data["user"]["email"] == "owner@fitzonegym.com"
    assert me_data["role"] == "owner"
