from pathlib import Path

import streamlit as st

from curioai.database import ArticleDatabase
from curioai.news import fetch_ai_news


st.set_page_config(page_title="CurioAI City", page_icon="AI", layout="wide")
st.title("CurioAI City")
st.caption("Discover, understand, and explore AI developments.")

database = ArticleDatabase(Path("curioai.db"))

col1, _ = st.columns([1, 4])
with col1:
    if st.button("Refresh AI news", type="primary"):
        try:
            articles = fetch_ai_news()
            inserted = database.save_articles(articles)
            st.success(f"Fetched {len(articles)} articles; added {inserted} new.")
        except Exception as error:
            st.error(str(error))

articles = database.list_articles()
st.subheader(f"Latest AI stories ({len(articles)})")

if not articles:
    st.info("No stories yet. Refresh to fetch the latest Hacker News items.")

for article in articles:
    st.markdown(f"### [{article.title}]({article.url or '#'})")
    st.caption(f"{article.source} · {article.published_at:%Y-%m-%d %H:%M}")
