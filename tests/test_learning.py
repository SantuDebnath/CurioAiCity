from datetime import datetime, timezone

import pytest

from curioai.learning import retrieve_articles, run_playground
from curioai.models import Article


def make_article(identifier: str, title: str) -> Article:
    return Article(
        id=identifier,
        title=title,
        url=f"https://example.com/{identifier}",
        source="Hacker News",
        published_at=datetime.now(timezone.utc),
    )


def test_retrieve_articles_ranks_matching_headlines() -> None:
    relevant = make_article("1", "Open AI models arrive")
    unrelated = make_article("2", "A guide to web design")

    matches = retrieve_articles("open models", [unrelated, relevant])

    assert matches == [relevant]


def test_retrieve_articles_returns_empty_for_no_keyword_match() -> None:
    article = make_article("1", "A guide to web design")

    assert retrieve_articles("transformer embeddings", [article]) == []


def test_playground_rejects_unsupported_upload_before_calling_model() -> None:
    with pytest.raises(ValueError, match="PNG, JPEG, WebP image, or PDF"):
        run_playground(
            "Describe this file",
            api_key="test-key",
            attachment=(b"content", "application/octet-stream"),
        )
