from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from curioai.database import ArticleDatabase
from curioai.learning import retrieve_articles
from curioai.knowledge import (
    KnowledgeIndex,
    get_article_database_path,
    get_vector_database_path,
)


load_dotenv()
mcp = FastMCP(
    "curioai-city",
    instructions=(
        "Read-only tools for searching CurioAI City's local AI-news archive. "
        "Search results contain headline metadata, not article text."
    ),
)


def search_headlines(query: str, limit: int = 5) -> list[dict[str, str]]:
    _validate_limit(limit)
    if not query.strip():
        raise ValueError("Enter a search query")
    articles = ArticleDatabase(get_article_database_path()).list_articles()
    matches = retrieve_articles(query, articles, limit=limit)
    return [
        {
            "article_id": article.id,
            "title": article.title,
            "url": article.url,
            "source": article.source,
            "published_at": article.published_at.isoformat(),
        }
        for article in matches
    ]


def search_vector_knowledge(query: str, limit: int = 5) -> list[dict[str, str]]:
    _validate_limit(limit)
    documents = KnowledgeIndex(database_path=get_vector_database_path()).search(
        query,
        limit=limit,
    )
    return [
        {
            "article_id": str(document.metadata.get("article_id", "")),
            "title": str(document.metadata.get("title", "")),
            "url": str(document.metadata.get("url", "")),
            "content": document.page_content,
        }
        for document in documents
    ]


def get_latest_headlines(limit: int = 10) -> list[dict[str, str]]:
    _validate_limit(limit)
    articles = ArticleDatabase(get_article_database_path()).list_articles(limit=limit)
    return [
        {
            "article_id": article.id,
            "title": article.title,
            "url": article.url,
            "source": article.source,
            "published_at": article.published_at.isoformat(),
        }
        for article in articles
    ]


def _validate_limit(limit: int) -> None:
    if limit < 1 or limit > 20:
        raise ValueError("Limit must be between 1 and 20")


@mcp.tool()
def search_ai_headlines(query: str, limit: int = 5) -> list[dict[str, str]]:
    """Search local AI news headlines using keyword matching."""
    return search_headlines(query, limit)


@mcp.tool()
def search_vector_archive(query: str, limit: int = 5) -> list[dict[str, str]]:
    """Search the synced local headline vector index using semantic similarity."""
    return search_vector_knowledge(query, limit)


@mcp.tool()
def get_latest_ai_headlines(limit: int = 10) -> list[dict[str, str]]:
    """List recent AI headlines stored in the local archive."""
    return get_latest_headlines(limit)


if __name__ == "__main__":
    mcp.run(transport="stdio")
