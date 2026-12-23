from datetime import datetime, timezone

from langchain_core.embeddings import Embeddings

from curioai.knowledge import KnowledgeIndex
from curioai.models import Article


class KeywordEmbeddings(Embeddings):
    vocabulary = ["transformer", "health", "agent", "model"]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_query(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        normalized = text.casefold()
        return [float(word in normalized) for word in self.vocabulary]


def make_article(identifier: str, title: str) -> Article:
    return Article(
        id=identifier,
        title=title,
        url=f"https://example.com/{identifier}",
        source="Hacker News",
        published_at=datetime.now(timezone.utc),
    )


def test_sqlite_vector_index_syncs_once_and_retrieves_relevant_headline(tmp_path) -> None:
    index = KnowledgeIndex(
        tmp_path / "vectors.db",
        embeddings=KeywordEmbeddings(),
    )
    transformer = make_article("1", "Transformer model changes AI research")
    healthcare = make_article("2", "Healthcare company launches new system")

    assert index.sync_articles([transformer, healthcare]) == 2
    assert index.sync_articles([transformer, healthcare]) == 0
    assert index.count() == 2

    matches = index.search("transformer model", limit=1)

    assert matches[0].metadata["article_id"] == "1"
    assert matches[0].metadata["url"] == transformer.url


def test_vector_index_requires_key_before_embedding(tmp_path, monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    index = KnowledgeIndex(tmp_path / "vectors.db")
    article = make_article("1", "A new AI model")

    try:
        index.sync_articles([article])
    except ValueError as error:
        assert "GEMINI_API_KEY" in str(error)
    else:
        raise AssertionError("Embedding without an API key should fail")
