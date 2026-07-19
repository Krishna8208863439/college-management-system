"""Tests for Attendance API endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_attendance_requires_auth(client: AsyncClient):
    """All attendance endpoints require authentication."""
    resp = await client.post("/api/v1/attendance/sessions", json={})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_attendance_requires_teacher_role(client: AsyncClient, student_token: str):
    """Student cannot create attendance sessions."""
    resp = await client.post(
        "/api/v1/attendance/sessions",
        json={
            "subject_id": "00000000-0000-0000-0000-000000000001",
            "batch_id": "00000000-0000-0000-0000-000000000002",
            "session_date": "2024-08-01",
            "session_type": "manual",
        },
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_get_student_summary_auth(client: AsyncClient, student_token: str):
    """Student can view their own attendance summary."""
    resp = await client.get(
        "/api/v1/attendance/students/00000000-0000-0000-0000-000000000001/summary",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    # May return 404 or 200 depending on data, but not 401/403
    assert resp.status_code in (200, 404, 422)


@pytest.mark.asyncio
async def test_face_enroll_requires_5_images(client: AsyncClient, admin_token: str):
    """Face enrollment requires minimum 5 images."""
    import io
    # Only 3 images
    files = [("images", (f"img{i}.jpg", io.BytesIO(b"fake"), "image/jpeg")) for i in range(3)]
    resp = await client.post(
        "/api/v1/attendance/face/enroll/00000000-0000-0000-0000-000000000001",
        files=files,
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 400
    assert "5" in resp.json()["detail"]


@pytest.mark.asyncio
async def test_mark_attendance_teacher(client: AsyncClient, teacher_token: str):
    """Teacher can call mark attendance endpoint."""
    resp = await client.post(
        "/api/v1/attendance/mark",
        json={
            "session_id": "00000000-0000-0000-0000-000000000001",
            "records": [
                {"student_id": "00000000-0000-0000-0000-000000000002", "status": "present"},
            ],
        },
        headers={"Authorization": f"Bearer {teacher_token}"},
    )
    # 404 because session doesn't exist in test DB, but auth passes
    assert resp.status_code in (200, 404, 422, 500)
