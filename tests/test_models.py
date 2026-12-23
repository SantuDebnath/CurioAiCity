from datetime import datetime, timezone

import pytest

from curioai.models import Article


def test_article_requires_title() -> None:
    with pytest.raises(ValueError, match="title"):
        Article(
            id="1",
            title=" ",
            url="",
            source="Hacker News",
            published_at=datetime.now(timezone.utc),
        )
