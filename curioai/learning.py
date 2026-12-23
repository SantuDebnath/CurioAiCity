import os
import re
from collections import Counter

from google import genai
from google.genai import types

from curioai.models import Article


MODEL_NAME = "gemini-2.5-flash"
SUPPORTED_UPLOADS = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "application/pdf",
}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
STOP_WORDS = {
    "about", "after", "also", "and", "are", "for", "from", "how", "into",
    "latest", "more", "news", "that", "the", "their", "this", "what", "with",
}


def retrieve_articles(
    query: str,
    articles: list[Article],
    limit: int = 5,
) -> list[Article]:
    terms = {
        term
        for term in re.findall(r"[a-z0-9]+", query.casefold())
        if len(term) > 2 and term not in STOP_WORDS
    }
    if not terms:
        return []

    ranked: list[tuple[int, Article]] = []
    for article in articles:
        title_terms = re.findall(r"[a-z0-9]+", article.title.casefold())
        frequencies = Counter(title_terms)
        score = sum(frequencies[term] for term in terms)
        if score:
            ranked.append((score, article))

    ranked.sort(key=lambda result: (result[0], result[1].published_at), reverse=True)
    return [article for _, article in ranked[:limit]]


def explain_concept(
    topic: str,
    skill_level: str,
    api_key: str | None = None,
) -> str:
    if not topic.strip():
        raise ValueError("Enter an AI topic to explain")
    if skill_level not in {"Beginner", "Intermediate", "Advanced"}:
        raise ValueError("Choose a supported skill level")

    prompt = f"""
Teach the topic "{topic.strip()}" to a {skill_level.lower()} learner.
Use clear headings for:
1. What it is
2. Why it matters
3. A practical example
4. One question to check understanding
Avoid claiming the learner has completed a course or experiment.
"""
    return _generate(prompt, api_key)


def explain_story(
    title: str,
    url: str,
    skill_level: str,
    api_key: str | None = None,
) -> str:
    if not title.strip():
        raise ValueError("Choose a story to explain")
    if skill_level not in {"Beginner", "Intermediate", "Advanced"}:
        raise ValueError("Choose a supported skill level")

    prompt = f"""
Help a {skill_level.lower()} learner understand this AI news headline:
"{title.strip()}"
Source URL: {url or "Not provided"}

The only evidence supplied is the headline and URL. Do not claim details about the
article that are not present in the headline. Separate:
1. What the headline explicitly says
2. The AI concept that may help explain it
3. What to look for when reading the source
4. One practical question the learner could explore
"""
    return _generate(prompt, api_key)


def answer_research_question(
    question: str,
    articles: list[Article],
    api_key: str | None = None,
) -> str:
    if not question.strip():
        raise ValueError("Enter a research question")
    if not articles:
        raise ValueError("No matching headlines were found in the local archive")

    source_list = "\n".join(
        f"[{index}] {article.title} — {article.url or 'No article URL'}"
        for index, article in enumerate(articles, start=1)
    )
    prompt = f"""
Answer the user's question using only the supplied headlines and URLs.
The archive contains headline metadata, not article text. Be explicit about that
limitation, do not infer article details, and cite relevant sources as [1], [2].
If the headlines do not support an answer, say so.

Question: {question.strip()}

Available archive records:
{source_list}
"""
    return _generate(prompt, api_key)


def mentor_reply(
    question: str,
    skill_level: str,
    learning_goal: str,
    interests: list[str],
    history: list[tuple[str, str]] | None = None,
    api_key: str | None = None,
) -> str:
    if not question.strip():
        raise ValueError("Ask the AI Mentor a question")
    if len(question) > 4000:
        raise ValueError("Keep mentor questions under 4,000 characters")

    recent_history = (history or [])[-6:]
    conversation = "\n".join(
        f"{role}: {message}" for role, message in recent_history
    )
    prompt = f"""
You are the CurioAI City learning mentor. Help the learner understand AI and take
one practical next step. Do not claim to remember anything beyond the context below,
and do not claim to perform actions or save progress.

Learner preferences:
- Skill level: {skill_level}
- Learning goal: {learning_goal or "Not specified"}
- Interests: {", ".join(interests) or "Not specified"}

Recent conversation:
{conversation or "No earlier messages in this chat."}

Learner's question:
{question.strip()}

Use an encouraging, precise tone. Tailor the explanation to the stated level and
interests; distinguish facts from uncertainty.
"""
    return _generate(prompt, api_key)


def run_playground(
    prompt: str,
    api_key: str | None = None,
    attachment: tuple[bytes, str] | None = None,
) -> str:
    if not prompt.strip():
        raise ValueError("Enter a prompt")

    contents: str | list[str | types.Part] = prompt.strip()
    if attachment is not None:
        data, mime_type = attachment
        if mime_type not in SUPPORTED_UPLOADS:
            raise ValueError("Upload a PNG, JPEG, WebP image, or PDF")
        if not data or len(data) > MAX_UPLOAD_BYTES:
            raise ValueError("Files must be non-empty and no larger than 10 MB")
        contents = [
            prompt.strip(),
            types.Part.from_bytes(data=data, mime_type=mime_type),
        ]
    return _generate(contents, api_key)


def _generate(
    contents: str | list[str | types.Part],
    api_key: str | None,
) -> str:
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("Add GEMINI_API_KEY to your .env file to use AI features")

    client = genai.Client(api_key=key)
    response = client.models.generate_content(model=MODEL_NAME, contents=contents)
    if not response.text:
        raise RuntimeError("The AI model returned an empty response")
    return response.text
