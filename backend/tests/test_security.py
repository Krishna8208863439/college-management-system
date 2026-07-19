"""Tests for security utilities."""
import pytest
from jose import JWTError
from app.core.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token,
    decode_token, has_permission,
)


def test_hash_password_not_plaintext():
    hashed = hash_password("MySecureP@ss123")
    assert hashed != "MySecureP@ss123"
    assert len(hashed) > 20


def test_verify_password_correct():
    hashed = hash_password("CorrectPassword@1")
    assert verify_password("CorrectPassword@1", hashed) is True


def test_verify_password_wrong():
    hashed = hash_password("CorrectPassword@1")
    assert verify_password("WrongPassword@1", hashed) is False


def test_verify_password_empty():
    hashed = hash_password("SomePassword@1")
    assert verify_password("", hashed) is False


def test_create_access_token_structure():
    token = create_access_token(subject="user-123", role="student")
    assert isinstance(token, str)
    assert len(token.split(".")) == 3  # JWT has 3 parts


def test_decode_access_token():
    token = create_access_token(subject="user-abc", role="teacher")
    payload = decode_token(token)
    assert payload["sub"] == "user-abc"
    assert payload["role"] == "teacher"
    assert payload["type"] == "access"


def test_create_refresh_token():
    token = create_refresh_token(subject="user-xyz")
    payload = decode_token(token)
    assert payload["sub"] == "user-xyz"
    assert payload["type"] == "refresh"


def test_decode_invalid_token_raises():
    with pytest.raises(JWTError):
        decode_token("not.a.valid.token")


def test_decode_tampered_token_raises():
    token = create_access_token(subject="user-1", role="admin")
    tampered = token[:-5] + "xxxxx"
    with pytest.raises(JWTError):
        decode_token(tampered)


def test_admin_has_all_permissions():
    assert has_permission("admin", "attendance:read") is True
    assert has_permission("admin", "marks:write") is True
    assert has_permission("admin", "anything") is True


def test_student_limited_permissions():
    assert has_permission("student", "own_data:read") is True
    assert has_permission("student", "chatbot:use") is True
    assert has_permission("student", "marks:write") is False
    assert has_permission("student", "users:delete") is False


def test_teacher_permissions():
    assert has_permission("teacher", "attendance:write") is True
    assert has_permission("teacher", "marks:write") is True
    assert has_permission("teacher", "students:read") is True
    assert has_permission("teacher", "fee:delete") is False


def test_parent_permissions():
    assert has_permission("parent", "child_data:read") is True
    assert has_permission("parent", "marks:write") is False
    assert has_permission("parent", "attendance:write") is False


def test_unknown_role_no_permissions():
    assert has_permission("hacker", "everything") is False
    assert has_permission("", "read") is False
