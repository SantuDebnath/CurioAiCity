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


def test_database_persists_saved_articles_profile_and_learning_progress(tmp_path) -> None:
    database = ArticleDatabase(tmp_path / "curio.db")
    article = Article(
        id="saved-1",
        title="A story to keep",
        url="https://example.com/saved",
        source="Hacker News",
        published_at=datetime.now(timezone.utc),
    )
    database.save_articles([article])

    assert database.save_article(article.id)
    assert not database.save_article(article.id)
    assert [item.id for item in database.list_saved_articles()] == [article.id]

    database.save_learner_profile(
        "Curious reader",
        "Intermediate",
        "Learn practical RAG",
        ["AI research"],
        "Weekly",
    )
    assert database.get_learner_profile()["skill_level"] == "Intermediate"
    assert database.get_learner_profile()["briefing_frequency"] == "Weekly"

    database.mark_topic_completed("Embeddings")
    assert database.list_completed_topics() == {"Embeddings"}
    database.remove_saved_article(article.id)
    assert database.list_saved_articles() == []
