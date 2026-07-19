"""Tests for authentication endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    resp = await client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    resp = await client.post("/api/v1/auth/register", json={
        "email": "newuser@test.com",
        "password": "NewUser@123",
        "role": "student",
        "full_name": "New User",
    })
    assert resp.status_code == 201
    assert "user_id" in resp.json()


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    payload = {
        "email": "dup@test.com",
        "password": "Dup@123",
        "role": "student",
        "full_name": "Dup User",
    }
    await client.post("/api/v1/auth/register", json=payload)
    resp = await client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 400
    assert "already registered" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    await client.post("/api/v1/auth/register", json={
        "email": "login@test.com",
        "password": "Login@123",
        "role": "student",
        "full_name": "Login User",
    })
    resp = await client.post("/api/v1/auth/login", data={
        "username": "login@test.com",
        "password": "Login@123",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["role"] == "student"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    await client.post("/api/v1/auth/register", json={
        "email": "wrongpwd@test.com",
        "password": "Correct@123",
        "role": "student",
        "full_name": "Wrong Pwd",
    })
    resp = await client.post("/api/v1/auth/login", data={
        "username": "wrongpwd@test.com",
        "password": "Wrong@123",
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    resp = await client.post("/api/v1/auth/login", data={
        "username": "nobody@test.com",
        "password": "Nobody@123",
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_get_me_authenticated(client: AsyncClient, student_token: str):
    resp = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "email" in data
    assert data["role"] == "student"


@pytest.mark.asyncio
async def test_get_me_unauthenticated(client: AsyncClient):
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_logout(client: AsyncClient, student_token: str):
    resp = await client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_forgot_password_returns_200(client: AsyncClient):
    """Forgot password always returns 200 to prevent email enumeration."""
    resp = await client.post("/api/v1/auth/forgot-password", json={
        "email": "nonexistent@test.com"
    })
    assert resp.status_code == 200
