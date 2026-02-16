from __future__ import annotations

import logging
from collections.abc import AsyncGenerator

import httpx
from llama_index.core.llms import ChatMessage as LIChatMessage
from llama_index.llms.ollama import Ollama

from app.config import OllamaSettings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "あなたは社内ナレッジベースを参照して質問に回答するAIアシスタントです。\n"
    "提供されたコンテキスト情報のみに基づいて回答してください。\n"
    "コンテキストに情報がない場合は、その旨を正直に伝えてください。\n"
    "回答は簡潔で正確にしてください。日本語で回答してください。"
)


class OllamaLLMService:
    def __init__(self, settings: OllamaSettings) -> None:
        self._settings = settings
        self._llm: Ollama | None = None
        self._fallback_llm: Ollama | None = None

    def _get_llm(self) -> Ollama:
        if self._llm is None:
            self._llm = Ollama(
                model=self._settings.model,
                base_url=self._settings.base_url,
                request_timeout=120.0,
            )
        return self._llm

    def _get_fallback_llm(self) -> Ollama:
        if self._fallback_llm is None:
            self._fallback_llm = Ollama(
                model=self._settings.fallback_model,
                base_url=self._settings.base_url,
                request_timeout=120.0,
            )
        return self._fallback_llm

    async def generate_response(
        self,
        query: str,
        context: str,
    ) -> AsyncGenerator[str, None]:
        messages = [
            LIChatMessage(role="system", content=SYSTEM_PROMPT),
            LIChatMessage(
                role="user",
                content=f"コンテキスト情報:\n{context}\n\n質問: {query}",
            ),
        ]

        try:
            llm = self._get_llm()
            response = await llm.astream_chat(messages)
            async for chunk in response:
                yield chunk.delta
        except Exception:
            logger.warning(
                "Primary model failed, falling back to %s",
                self._settings.fallback_model,
            )
            fallback = self._get_fallback_llm()
            response = await fallback.astream_chat(messages)
            async for chunk in response:
                yield chunk.delta

    async def check_health(self) -> bool:
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(
                    f"{self._settings.base_url}/api/tags",
                    timeout=5.0,
                )
                return resp.status_code == 200
        except Exception:
            return False
