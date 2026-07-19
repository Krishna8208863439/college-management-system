"""Chatbot service: MongoDB session management."""
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorDatabase


async def get_session_history(db: AsyncIOMotorDatabase, session_id: str) -> list[dict]:
    """Retrieve the last 20 messages for a session."""
    doc = await db.chat_sessions.find_one({"session_id": session_id})
    if doc:
        return doc.get("messages", [])[-20:]
    return []


async def save_chat_message(
    db: AsyncIOMotorDatabase, session_id: str, role: str, content: str
) -> None:
    """Append a message to the session history."""
    message = {
        "role": role,
        "content": content,
        "timestamp": datetime.now(timezone.utc),
    }
    await db.chat_sessions.update_one(
        {"session_id": session_id},
        {
            "$push": {"messages": message},
            "$set": {"last_active": datetime.now(timezone.utc)},
            "$setOnInsert": {
                "session_id": session_id,
                "started_at": datetime.now(timezone.utc),
            },
        },
        upsert=True,
    )


async def clear_session(db: AsyncIOMotorDatabase, session_id: str) -> None:
    """Delete a chat session."""
    await db.chat_sessions.delete_one({"session_id": session_id})
