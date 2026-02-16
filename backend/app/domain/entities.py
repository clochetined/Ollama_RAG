from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class SourceType(str, Enum):
    JIRA = "jira"
    CONFLUENCE = "confluence"


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


@dataclass
class Document:
    content: str
    source_type: SourceType
    title: str = ""
    url: str = ""
    metadata: dict = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class SourceReference:
    title: str
    url: str
    source_type: SourceType
    score: float = 0.0
    snippet: str = ""


@dataclass
class ChatMessage:
    role: MessageRole
    content: str
    session_id: str = ""
    sources: list[SourceReference] = field(default_factory=list)
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
