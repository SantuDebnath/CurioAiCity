import os
from pathlib import Path

from dotenv import load_dotenv

from curioai.briefing import generate_briefing
from curioai.database import ArticleDatabase
from curioai.emailer import send_email
from curioai.news import fetch_ai_news


def run() -> None:
    load_dotenv()
    database = ArticleDatabase(Path("curioai.db"))
    articles = fetch_ai_news()
    database.save_articles(articles)

    report = generate_briefing(articles)
    Path("daily_report.md").write_text(report, encoding="utf-8")

    sender = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_PASSWORD")
    receiver = os.getenv("EMAIL_RECEIVER")
    if all([sender, password, receiver]):
        send_email(report, sender, password, receiver)

    print(f"Stored {len(articles)} articles and generated a briefing.")


if __name__ == "__main__":
    run()
