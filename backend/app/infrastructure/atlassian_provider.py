from __future__ import annotations

import asyncio
import logging
import time

from atlassian import Confluence, Jira
from bs4 import BeautifulSoup

from app.config import AtlassianSettings
from app.domain.entities import Document, SourceType
from app.domain.repositories import IKnowledgeSource

logger = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_BACKOFF_BASE = 2


class AtlassianContentProvider(IKnowledgeSource):
    def __init__(self, settings: AtlassianSettings) -> None:
        self._settings = settings
        self._jira: Jira | None = None
        self._confluence: Confluence | None = None

    def _get_jira(self) -> Jira:
        if self._jira is None:
            self._jira = Jira(
                url=self._settings.base_url,
                username=self._settings.email,
                password=self._settings.api_token,
            )
        return self._jira

    def _get_confluence(self) -> Confluence:
        if self._confluence is None:
            self._confluence = Confluence(
                url=self._settings.base_url,
                username=self._settings.email,
                password=self._settings.api_token,
            )
        return self._confluence

    async def fetch_documents(self, **kwargs) -> list[Document]:
        source_type = kwargs.get("source_type", "jira")
        if source_type == "confluence":
            return await self.fetch_confluence_pages(
                space_key=kwargs["space_key"],
                limit=kwargs.get("limit", 50),
            )
        return await self.fetch_jira_issues(
            jql=kwargs["jql"],
            max_results=kwargs.get("max_results", 50),
        )

    async def fetch_jira_issues(
        self, jql: str, max_results: int = 50
    ) -> list[Document]:
        def _fetch():
            jira = self._get_jira()
            return self._retry(
                lambda: jira.jql(
                    jql,
                    limit=max_results,
                    fields="summary,status,priority,assignee,description,comment",
                )
            )

        result = await asyncio.to_thread(_fetch)
        documents: list[Document] = []

        for issue in result.get("issues", []):
            fields = issue.get("fields", {})
            key = issue.get("key", "")
            summary = fields.get("summary", "")
            status = (fields.get("status") or {}).get("name", "Unknown")
            priority = (fields.get("priority") or {}).get("name", "Unknown")

            assignee_data = fields.get("assignee")
            assignee = assignee_data.get("displayName", "Unassigned") if assignee_data else "Unassigned"

            description_raw = fields.get("description", "") or ""
            description = self._parse_adf(description_raw) if isinstance(description_raw, dict) else description_raw

            comments_data = (fields.get("comment") or {}).get("comments", [])
            comments_text = ""
            for c in comments_data[:5]:
                author = (c.get("author") or {}).get("displayName", "Unknown")
                body = c.get("body", "")
                if isinstance(body, dict):
                    body = self._parse_adf(body)
                comments_text += f"\n- {author}: {body}"

            content = (
                f"Jira Issue: {key}\n"
                f"Summary: {summary}\n"
                f"Status: {status}\n"
                f"Priority: {priority}\n"
                f"Assignee: {assignee}\n"
                f"Description:\n{description}\n"
            )
            if comments_text:
                content += f"Comments:{comments_text}\n"

            url = f"{self._settings.base_url}/browse/{key}"
            documents.append(
                Document(
                    content=content,
                    source_type=SourceType.JIRA,
                    title=f"{key}: {summary}",
                    url=url,
                    metadata={"key": key, "status": status, "priority": priority},
                )
            )

        logger.info("Fetched %d Jira issues", len(documents))
        return documents

    async def fetch_confluence_pages(
        self, space_key: str, limit: int = 50
    ) -> list[Document]:
        def _fetch():
            confluence = self._get_confluence()
            return self._retry(
                lambda: confluence.get_all_pages_from_space(
                    space_key,
                    start=0,
                    limit=limit,
                    expand="body.view",
                )
            )

        pages = await asyncio.to_thread(_fetch)
        documents: list[Document] = []

        for page in pages:
            page_id = page.get("id", "")
            title = page.get("title", "")
            body_html = (
                page.get("body", {}).get("view", {}).get("value", "")
            )
            content = self._parse_html(body_html)

            url = f"{self._settings.base_url}/wiki/spaces/{space_key}/pages/{page_id}"
            documents.append(
                Document(
                    content=f"Confluence Page: {title}\n\n{content}",
                    source_type=SourceType.CONFLUENCE,
                    title=title,
                    url=url,
                    metadata={"space_key": space_key, "page_id": page_id},
                )
            )

        logger.info("Fetched %d Confluence pages", len(documents))
        return documents

    @staticmethod
    def _parse_html(html: str) -> str:
        if not html:
            return ""
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        return soup.get_text(separator="\n", strip=True)

    @staticmethod
    def _parse_adf(adf: dict | str) -> str:
        if isinstance(adf, str):
            return adf
        if not isinstance(adf, dict):
            return str(adf)

        texts: list[str] = []

        def _extract(node):
            if isinstance(node, str):
                texts.append(node)
                return
            if isinstance(node, dict):
                if node.get("type") == "text":
                    texts.append(node.get("text", ""))
                for child in node.get("content", []):
                    _extract(child)

        _extract(adf)
        return " ".join(texts)

    @staticmethod
    def _retry(func, max_retries: int = MAX_RETRIES):
        for attempt in range(max_retries):
            try:
                return func()
            except Exception as e:
                error_str = str(e)
                if "401" in error_str:
                    raise
                if "429" in error_str and attempt < max_retries - 1:
                    wait = RETRY_BACKOFF_BASE ** attempt
                    logger.warning("Rate limited, retrying in %ds...", wait)
                    time.sleep(wait)
                    continue
                if attempt == max_retries - 1:
                    raise
        return None
