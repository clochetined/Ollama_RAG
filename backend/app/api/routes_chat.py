from __future__ import annotations

import json
import logging

from fastapi import APIRouter, Depends
from sse_starlette.sse import EventSourceResponse

from app.api.dependencies import get_chat_usecase, get_database
from app.domain.schemas import ChatRequest
from app.infrastructure.database import ChatDatabase
from app.usecases.chat import ChatWithDocsUseCase

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat")
async def chat(
    request: ChatRequest,
    usecase: ChatWithDocsUseCase = Depends(get_chat_usecase),
):
    async def event_generator():
        try:
            async for event in usecase.execute(
                query=request.message,
                session_id=request.session_id,
                filters=request.filters,
            ):
                event_type = event["type"]
                data = event["data"]

                if event_type == "token":
                    yield {"event": "token", "data": data}
                elif event_type == "sources":
                    yield {"event": "sources", "data": json.dumps(data)}
                elif event_type == "session_id":
                    yield {"event": "session_id", "data": data}
        except Exception as e:
            logger.exception("Chat error")
            yield {"event": "error", "data": str(e)}

    return EventSourceResponse(event_generator())


@router.get("/sessions")
async def list_sessions(
    database: ChatDatabase = Depends(get_database),
):
    sessions = await database.get_sessions()
    return {"sessions": sessions}


@router.get("/sessions/{session_id}/messages")
async def get_session_messages(
    session_id: str,
    database: ChatDatabase = Depends(get_database),
):
    messages = await database.get_session_messages(session_id)
    return {
        "messages": [
            {
                "id": m.id,
                "role": m.role.value,
                "content": m.content,
                "sources": [
                    {
                        "title": s.title,
                        "url": s.url,
                        "source_type": s.source_type.value,
                        "score": s.score,
                        "snippet": s.snippet,
                    }
                    for s in m.sources
                ],
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ]
    }
