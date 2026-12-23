from datetime import datetime, timedelta, timezone

from curioai.briefing import articles_for_period
from curioai.models import Article


def make_article(identifier: str, published_at: datetime) -> Article:
    return Article(
        id=identifier,
        title=f"AI story {identifier}",
        url="https://example.com",
        source="Hacker News",
        published_at=published_at,
    )


def test_articles_for_period_uses_daily_and_weekly_windows() -> None:
    now = datetime(2026, 12, 22, 12, tzinfo=timezone.utc)
    articles = [
        make_article("today", now - timedelta(hours=12)),
        make_article("six-days", now - timedelta(days=6)),
        make_article("old", now - timedelta(days=8)),
    ]

    assert [item.id for item in articles_for_period(articles, "Daily", now)] == ["today"]
    assert [item.id for item in articles_for_period(articles, "Weekly", now)] == [
        "today",
        "six-days",
    ]
