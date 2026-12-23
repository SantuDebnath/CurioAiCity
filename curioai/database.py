import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from curioai.models import Article


class ArticleDatabase:
    def __init__(self, database_path: str | Path = "curioai.db") -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.database_path)

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS articles (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    source TEXT NOT NULL,
                    published_at TEXT NOT NULL,
                    fetched_at TEXT NOT NULL
                )
                """
            )

    def save_articles(self, articles: list[Article]) -> int:
        inserted = 0
        fetched_at = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            for article in articles:
                result = connection.execute(
                    """
                    INSERT OR IGNORE INTO articles
                    (id, title, url, source, published_at, fetched_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        article.id,
                        article.title,
                        article.url,
                        article.source,
                        article.published_at.isoformat(),
                        fetched_at,
                    ),
                )
                inserted += result.rowcount
        return inserted

    def list_articles(self, limit: int = 100) -> list[Article]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, title, url, source, published_at
                FROM articles
                ORDER BY published_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [
            Article(
                id=row[0],
                title=row[1],
                url=row[2],
                source=row[3],
                published_at=datetime.fromisoformat(row[4]),
            )
            for row in rows
        ]
