import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import SessionLocal
from app.models.user import User


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def clean_test_user():
    db = SessionLocal()
    db.query(User).filter(User.email == "autotest@example.com").delete()
    db.commit()
    db.close()
    yield
    db = SessionLocal()
    db.query(User).filter(User.email == "autotest@example.com").delete()
    db.commit()
    db.close()


def test_register_success(client):
    payload = {
        "full_name": "Automation Tester",
        "email": "autotest@example.com",
        "password": "SecurePassword123!",
        "role": "SALES_USER",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "autotest@example.com"
    assert data["full_name"] == "Automation Tester"
    assert data["role"] == "SALES_USER"
    assert data["is_active"] is True
    assert "id" in data
    assert "hashed_password" not in data


def test_register_duplicate_email(client):
    payload = {
        "full_name": "Automation Tester",
        "email": "autotest@example.com",
        "password": "SecurePassword123!",
        "role": "SALES_USER",
    }
    # Register once
    res1 = client.post("/api/v1/auth/register", json=payload)
    assert res1.status_code == 201

    # Attempt to register again
    res2 = client.post("/api/v1/auth/register", json=payload)
    assert res2.status_code == 400
    assert res2.json()["detail"] == "Email already registered"


def test_login_json_success(client):
    # Register user first
    payload = {
        "full_name": "Automation Tester",
        "email": "autotest@example.com",
        "password": "SecurePassword123!",
        "role": "SALES_USER",
    }
    client.post("/api/v1/auth/register", json=payload)

    # Login via JSON
    login_payload = {
        "email": "autotest@example.com",
        "password": "SecurePassword123!",
    }
    response = client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_password(client):
    # Register user first
    payload = {
        "full_name": "Automation Tester",
        "email": "autotest@example.com",
        "password": "SecurePassword123!",
        "role": "SALES_USER",
    }
    client.post("/api/v1/auth/register", json=payload)

    # Login with bad password
    login_payload = {
        "email": "autotest@example.com",
        "password": "WrongPassword999!",
    }
    response = client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_nonexistent_user(client):
    login_payload = {
        "email": "nonexistent@example.com",
        "password": "SomePassword123!",
    }
    response = client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_oauth2_form_token(client):
    # Register user first
    payload = {
        "full_name": "Automation Tester",
        "email": "autotest@example.com",
        "password": "SecurePassword123!",
        "role": "SALES_USER",
    }
    client.post("/api/v1/auth/register", json=payload)

    # Login via OAuth2 form
    response = client.post(
        "/api/v1/auth/token",
        data={
            "username": "autotest@example.com",
            "password": "SecurePassword123!",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
