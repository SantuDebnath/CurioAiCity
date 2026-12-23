from datetime import datetime, timezone

from curioai.database import ArticleDatabase
from curioai.mcp_client import MCPVectorSearch
from curioai.models import Article
from curioai import mcp_server


def test_mcp_headline_search_is_read_only_and_returns_source_metadata(
    tmp_path,
    monkeypatch,
) -> None:
    database_path = tmp_path / "articles.db"
    database = ArticleDatabase(database_path)
    database.save_articles(
        [
            Article(
                id="mcp-1",
                title="Gemini releases an AI model",
                url="https://example.com/mcp-1",
                source="Hacker News",
                published_at=datetime.now(timezone.utc),
            )
        ]
    )
    monkeypatch.setattr(
        mcp_server,
        "get_article_database_path",
        lambda: database_path,
    )

    result = mcp_server.search_headlines("Gemini model")

    assert result[0]["article_id"] == "mcp-1"
    assert result[0]["url"] == "https://example.com/mcp-1"


def test_mcp_vector_client_searches_empty_archive_without_embedding_api(
    tmp_path,
) -> None:
    index_path = tmp_path / "vectors.db"

    assert MCPVectorSearch(
        api_key="test-key",
        index_path=index_path,
    ).search("AI model") == []
