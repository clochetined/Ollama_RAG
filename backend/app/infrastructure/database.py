from __future__ import annotations

import json
import uuid
from datetime import datetime

import aiosqlite

from app.domain.entities import ChatMessage, MessageRole, SourceReference, SourceType

CREATE_SESSIONS_TABLE = """
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
)
"""

CREATE_MESSAGES_TABLE = """
CREATE TABLE IF NOT EXISTS messages (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    sources TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    FOREIGN KEY (session_id) REFERENCES sessions(id)
)
"""


class ChatDatabase:
    def __init__(self, db_path: str) -> None:
        self._db_path = db_path

    async def init(self) -> None:
        async with aiosqlite.connect(self._db_path) as db:
            await db.execute(CREATE_SESSIONS_TABLE)
            await db.execute(CREATE_MESSAGES_TABLE)
            await db.commit()

    async def create_session(self, title: str = "") -> str:
        session_id = str(uuid.uuid4())
        now = datetime.now().isoformat()
        async with aiosqlite.connect(self._db_path) as db:
            await db.execute(
                "INSERT INTO sessions (id, title, created_at) VALUES (?, ?, ?)",
                (session_id, title, now),
            )
            await db.commit()
        return session_id

    async def save_message(self, message: ChatMessage) -> None:
        sources_json = json.dumps(
            [
                {
                    "title": s.title,
                    "url": s.url,
                    "source_type": s.source_type.value,
                    "score": s.score,
                    "snippet": s.snippet,
                }
                for s in message.sources
            ]
        )
        async with aiosqlite.connect(self._db_path) as db:
            await db.execute(
                "INSERT INTO messages (id, session_id, role, content, sources, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    message.id,
                    message.session_id,
                    message.role.value,
                    message.content,
                    sources_json,
                    message.created_at.isoformat(),
                ),
            )
            await db.commit()

    async def get_session_messages(self, session_id: str) -> list[ChatMessage]:
        async with aiosqlite.connect(self._db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM messages WHERE session_id = ? ORDER BY created_at",
                (session_id,),
            )
            rows = await cursor.fetchall()

        messages: list[ChatMessage] = []
        for row in rows:
            sources_data = json.loads(row["sources"])
            sources = [
                SourceReference(
                    title=s["title"],
                    url=s["url"],
                    source_type=SourceType(s["source_type"]),
                    score=s.get("score", 0.0),
                    snippet=s.get("snippet", ""),
                )
                for s in sources_data
            ]
            messages.append(
                ChatMessage(
                    id=row["id"],
                    session_id=row["session_id"],
                    role=MessageRole(row["role"]),
                    content=row["content"],
                    sources=sources,
                    created_at=datetime.fromisoformat(row["created_at"]),
                )
            )
        return messages

    async def get_sessions(self) -> list[dict]:
        async with aiosqlite.connect(self._db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM sessions ORDER BY created_at DESC"
            )
            rows = await cursor.fetchall()
        return [dict(row) for row in rows]
