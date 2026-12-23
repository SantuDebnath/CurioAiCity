import json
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
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS saved_articles (
                    article_id TEXT PRIMARY KEY,
                    saved_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS learner_profile (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS completed_learning_topics (
                    topic TEXT PRIMARY KEY,
                    completed_at TEXT NOT NULL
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

    def save_article(self, article_id: str) -> bool:
        with self._connect() as connection:
            result = connection.execute(
                """
                INSERT OR IGNORE INTO saved_articles (article_id, saved_at)
                SELECT id, ? FROM articles WHERE id = ?
                """,
                (datetime.now(timezone.utc).isoformat(), article_id),
            )
        return result.rowcount > 0

    def remove_saved_article(self, article_id: str) -> None:
        with self._connect() as connection:
            connection.execute(
                "DELETE FROM saved_articles WHERE article_id = ?",
                (article_id,),
            )

    def list_saved_articles(self) -> list[Article]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT a.id, a.title, a.url, a.source, a.published_at
                FROM articles AS a
                JOIN saved_articles AS s ON s.article_id = a.id
                ORDER BY s.saved_at DESC
                """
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

    def is_article_saved(self, article_id: str) -> bool:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT 1 FROM saved_articles WHERE article_id = ?",
                (article_id,),
            ).fetchone()
        return row is not None

    def get_learner_profile(self) -> dict[str, str]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT key, value FROM learner_profile"
            ).fetchall()
        return dict(rows)

    def save_learner_profile(
        self,
        display_name: str,
        skill_level: str,
        learning_goal: str,
        interests: list[str],
        briefing_frequency: str = "Daily",
    ) -> None:
        if skill_level not in {"Beginner", "Intermediate", "Advanced"}:
            raise ValueError("Choose a supported skill level")
        if briefing_frequency not in {"Daily", "Weekly"}:
            raise ValueError("Briefing frequency must be Daily or Weekly")
        values = {
            "display_name": display_name.strip(),
            "skill_level": skill_level,
            "learning_goal": learning_goal.strip(),
            "interests": json.dumps(interests),
            "briefing_frequency": briefing_frequency,
        }
        with self._connect() as connection:
            connection.executemany(
                """
                INSERT INTO learner_profile (key, value) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                values.items(),
            )

    def mark_topic_completed(self, topic: str) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR IGNORE INTO completed_learning_topics (topic, completed_at)
                VALUES (?, ?)
                """,
                (topic, datetime.now(timezone.utc).isoformat()),
            )

    def list_completed_topics(self) -> set[str]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT topic FROM completed_learning_topics"
            ).fetchall()
        return {row[0] for row in rows}
