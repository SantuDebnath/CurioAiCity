import json
import math
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from curioai.models import Article


EMBEDDING_MODEL = "models/gemini-embedding-001"
DEFAULT_INDEX_PATH = Path("data") / "curioai_vectors.db"


def get_vector_database_path() -> Path:
    return Path(os.getenv("CURIOAI_VECTOR_DB", str(DEFAULT_INDEX_PATH)))


class KnowledgeIndex:
    """Local SQLite-backed vector index for article headline metadata."""

    def __init__(
        self,
        database_path: str | Path | None = None,
        embeddings: Embeddings | None = None,
        api_key: str | None = None,
    ) -> None:
        self.database_path = (
            Path(database_path) if database_path else get_vector_database_path()
        )
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._embeddings = embeddings
        self._api_key = api_key
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.database_path)

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS vector_documents (
                    article_id TEXT PRIMARY KEY,
                    page_content TEXT NOT NULL,
                    metadata TEXT NOT NULL,
                    embedding TEXT NOT NULL,
                    indexed_at TEXT NOT NULL
                )
                """
            )

    def _embedding_model(self) -> Embeddings:
        if self._embeddings is None:
            api_key = self._api_key or os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError(
                    "Add GEMINI_API_KEY to .env before indexing or searching the vector archive"
                )
            self._embeddings = GoogleGenerativeAIEmbeddings(
                model=EMBEDDING_MODEL,
                api_key=api_key,
            )
        return self._embeddings

    def count(self) -> int:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) FROM vector_documents"
            ).fetchone()
        return int(row[0])

    def sync_articles(self, articles: list[Article]) -> int:
        records: list[tuple[Article, str, dict[str, str]]] = []
        with self._connect() as connection:
            existing = {
                row[0]: row[1]
                for row in connection.execute(
                    "SELECT article_id, page_content FROM vector_documents"
                ).fetchall()
            }

        for article in articles:
            content = (
                f"Headline: {article.title}\n"
                f"URL: {article.url}\n"
                f"Source: {article.source}\n"
                f"Published: {article.published_at.isoformat()}"
            )
            if existing.get(article.id) == content:
                continue
            metadata = {
                "article_id": article.id,
                "title": article.title,
                "url": article.url,
                "source": article.source,
                "published_at": article.published_at.isoformat(),
            }
            records.append((article, content, metadata))

        if not records:
            return 0

        vectors = self._embedding_model().embed_documents(
            [content for _, content, _ in records]
        )
        if len(vectors) != len(records):
            raise RuntimeError("Embedding provider returned an unexpected result count")

        indexed_at = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            connection.executemany(
                """
                INSERT INTO vector_documents
                    (article_id, page_content, metadata, embedding, indexed_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(article_id) DO UPDATE SET
                    page_content = excluded.page_content,
                    metadata = excluded.metadata,
                    embedding = excluded.embedding,
                    indexed_at = excluded.indexed_at
                """,
                [
                    (
                        article.id,
                        content,
                        json.dumps(metadata),
                        json.dumps(vector),
                        indexed_at,
                    )
                    for (article, content, metadata), vector in zip(records, vectors)
                ],
            )
        return len(records)

    def search(self, query: str, limit: int = 5) -> list[Document]:
        if not query.strip():
            raise ValueError("Enter a search query")
        if limit < 1 or limit > 20:
            raise ValueError("Search limit must be between 1 and 20")

        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT page_content, metadata, embedding
                FROM vector_documents
                """
            ).fetchall()
        if not rows:
            return []

        query_vector = self._embedding_model().embed_query(query.strip())
        ranked: list[tuple[float, Document]] = []
        for page_content, raw_metadata, raw_vector in rows:
            vector = json.loads(raw_vector)
            score = _cosine_similarity(query_vector, vector)
            ranked.append(
                (
                    score,
                    Document(
                        page_content=page_content,
                        metadata=json.loads(raw_metadata),
                    ),
                )
            )

        ranked.sort(key=lambda result: result[0], reverse=True)
        return [document for _, document in ranked[:limit]]


def _cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError(
            "Stored embedding dimensions do not match the query; rebuild the vector index"
        )
    left_norm = math.sqrt(sum(value * value for value in left))
    right_norm = math.sqrt(sum(value * value for value in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return sum(a * b for a, b in zip(left, right)) / (left_norm * right_norm)


def get_article_database_path() -> Path:
    return Path(os.getenv("CURIOAI_ARTICLE_DB", "curioai.db"))
