import os
import random
import time

from google import genai
from google.genai import errors

from curioai.models import Article


MODELS = ["gemini-2.5-flash-lite", "gemini-2.5-flash"]
RETRYABLE_CODES = {429, 500, 502, 503, 504}


def create_prompt(articles: list[Article]) -> str:
    news_text = "\n".join(
        f"- {article.title} | {article.url}" for article in articles
    )
    return f"""
You are an AI technology analyst.

Analyze the following AI-related headlines.

Include only:
- New AI products
- New AI models
- New AI agents
- Major AI company announcements
- New developer tools
- Important open-source releases

Generate:
1. Top 5 AI news stories
2. New AI tools worth trying
3. Impact on software engineers
4. Importance score (1-10)

Rules:
- Do not invent news.
- Include source URLs where available.
- Keep the report under 500 words.

HEADLINES:
{news_text}
"""


def generate_briefing(
    articles: list[Article],
    api_key: str | None = None,
    max_attempts: int = 2,
) -> str:
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("GEMINI_API_KEY is missing")

    client = genai.Client(api_key=key)
    prompt = create_prompt(articles)
    last_error: Exception | None = None

    for model_name in MODELS:
        for attempt in range(max_attempts):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                if response.text:
                    return response.text
            except errors.APIError as error:
                last_error = error
                status_code = getattr(error, "code", None)
                if status_code in (400, 401, 403):
                    raise
                if status_code not in RETRYABLE_CODES:
                    raise
                if attempt < max_attempts - 1:
                    time.sleep(10 + random.uniform(0, 3))

    raise RuntimeError("All Gemini models failed") from last_error
