"""Library management endpoints."""
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/library", tags=["Library"])


class BookCreate(BaseModel):
    isbn: str | None = None
    title: str
    author: str | None = None
    publisher: str | None = None
    edition: str | None = None
    category: str | None = None
    total_copies: int = 1
    location: str | None = None


class BookIssueRequest(BaseModel):
    book_id: uuid.UUID
    student_id: uuid.UUID


@router.post("/books", status_code=201)
async def add_book(
    body: BookCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.library_service import add_book
    return await add_book(db, body)


@router.get("/books")
async def search_books(
    db: Annotated[AsyncSession, Depends(get_db)],
    query: str | None = Query(default=None),
    category: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, le=100),
    current_user=Depends(get_current_user),
):
    from app.services.library_service import search_books
    return await search_books(db, query, category, page, limit)


@router.post("/issue")
async def issue_book(
    body: BookIssueRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.library_service import issue_book
    return await issue_book(db, body.book_id, body.student_id, current_user.id)


@router.post("/return/{issue_id}")
async def return_book(
    issue_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.library_service import return_book
    return await return_book(db, issue_id)


@router.get("/student/{student_id}/history")
async def student_book_history(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    from app.services.library_service import get_student_book_history
    return await get_student_book_history(db, student_id)
