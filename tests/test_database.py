from datetime import datetime, timezone

from curioai.database import ArticleDatabase
from curioai.models import Article


def test_database_saves_and_deduplicates_articles(tmp_path) -> None:
    database = ArticleDatabase(tmp_path / "test.db")
    article = Article(
        id="123",
        title="A useful AI story",
        url="https://example.com/story",
        source="Hacker News",
        published_at=datetime.now(timezone.utc),
    )

    assert database.save_articles([article]) == 1
    assert database.save_articles([article]) == 0
    assert database.list_articles()[0].title == "A useful AI story"
