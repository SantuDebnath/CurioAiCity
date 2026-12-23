from curioai.news import fetch_ai_news


class FakeResponse:
    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return {
            "hits": [
                {
                    "objectID": "1",
                    "title": "Open source AI model",
                    "url": "https://example.com",
                    "created_at": "2026-12-22T12:00:00Z",
                }
            ]
        }


class FakeSession:
    def get(self, *args, **kwargs) -> FakeResponse:
        return FakeResponse()


def test_fetch_ai_news_maps_hacker_news_items() -> None:
    articles = fetch_ai_news(session=FakeSession())

    assert len(articles) == 1
    assert articles[0].id == "1"
    assert articles[0].source == "Hacker News"
