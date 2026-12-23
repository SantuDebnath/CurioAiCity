from datetime import datetime, timezone
import requests

from curioai.models import Article


HACKER_NEWS_SEARCH_URL = "https://hn.algolia.com/api/v1/search_by_date"


def fetch_ai_news(
    session: requests.Session | None = None,
    hits_per_page: int = 30,
) -> list[Article]:
    http = session or requests.Session()
    response = http.get(
        HACKER_NEWS_SEARCH_URL,
        params={"query": "AI", "tags": "story", "hitsPerPage": hits_per_page},
        timeout=30,
    )
    response.raise_for_status()

    articles: list[Article] = []
    for item in response.json().get("hits", []):
        title = item.get("title")
        if not title:
            continue

        created_at = item.get("created_at")
        try:
            published_at = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
        except (AttributeError, ValueError):
            published_at = datetime.now(timezone.utc)

        articles.append(
            Article(
                id=str(item["objectID"]),
                title=title.strip(),
                url=item.get("url") or "",
                source="Hacker News",
                published_at=published_at,
            )
        )

    if not articles:
        raise ValueError("No AI headlines were found")
    return articles

