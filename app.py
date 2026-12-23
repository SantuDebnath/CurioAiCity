import json
import os
import sqlite3
import smtplib
from datetime import datetime
from html import escape
from pathlib import Path
from urllib.parse import urlparse

import requests
import streamlit as st
from dotenv import load_dotenv
from google.genai import errors

from curioai.briefing import articles_for_period, generate_briefing
from curioai.database import ArticleDatabase
from curioai.emailer import send_email
from curioai.learning import (
    explain_concept,
    explain_story,
    mentor_reply,
    retrieve_articles,
    run_playground,
)
from curioai.knowledge import KnowledgeIndex
from curioai.news import fetch_ai_news
from curioai.research import run_research_workflow

load_dotenv()

st.set_page_config(
    page_title="CurioAI City | AI, made understandable",
    page_icon="✳",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --ink: #17233c;
        --muted: #71809a;
        --blue: #2563eb;
        --line: #e9edf5;
        --paper: #f7f8fc;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        color: var(--ink);
    }
    .stApp { background: var(--paper); }
    [data-testid="stSidebar"] {
        border-right: 1px solid var(--line);
        background: #fff;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        border-radius: 10px;
        padding: 5px 8px;
    }
    .block-container {
        max-width: 1180px;
        padding: 2rem 2rem 4rem;
    }
    #MainMenu, footer, [data-testid="stHeader"] { visibility: hidden; }
    [data-testid="stToolbar"] { right: 1rem; }

    .brand-row {
        display: flex;
        align-items: center;
        gap: 12px;
        margin: 0 0 1.4rem;
    }
    .brand-mark {
        width: 42px;
        height: 42px;
        display: grid;
        place-items: center;
        border-radius: 14px;
        color: white;
        font: 800 21px 'Manrope', sans-serif;
        background: linear-gradient(145deg, #60a5fa, #1d4ed8);
        box-shadow: 0 8px 18px #2563eb33;
    }
    .brand-mark svg { width: 26px; height: 26px; }
    .brand-name {
        font: 800 18px 'Manrope', sans-serif;
        letter-spacing: -0.5px;
        color: var(--ink);
    }
    .brand-name span { color: var(--blue); }
    .brand-tagline {
        margin-top: 1px;
        font-size: 11px;
        color: var(--muted);
        letter-spacing: .3px;
    }
    .hero {
        position: relative;
        overflow: hidden;
        padding: 36px 40px;
        margin: 0 0 24px;
        border-radius: 24px;
        color: white;
        background:
            radial-gradient(ellipse at 87% 20%, #60a5fa88 0, transparent 33%),
            radial-gradient(ellipse at 68% 115%, #38bdf866 0, transparent 42%),
            linear-gradient(115deg, #102a56 0%, #1e40af 58%, #2563eb 100%);
        box-shadow: 0 18px 40px #3332601a;
    }
    .hero-eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 11px;
        border: 1px solid #ffffff35;
        border-radius: 30px;
        background: #ffffff12;
        color: #eaf3ff;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
    }
    .hero h1 {
        margin: 17px 0 8px;
        color: #fff;
        font: 800 clamp(30px, 4vw, 46px)/1.12 'Manrope', sans-serif;
        letter-spacing: -1.6px;
    }
    .hero p {
        max-width: 580px;
        margin: 0;
        color: #d7d8f2;
        font-size: 15px;
        line-height: 1.65;
    }
    .section-heading {
        margin: 1.7rem 0 .2rem;
        color: var(--ink);
        font: 750 20px 'Manrope', sans-serif;
        letter-spacing: -.5px;
    }
    .section-subtitle {
        margin: 0 0 1rem;
        color: var(--muted);
        font-size: 13px;
    }
    [data-testid="stMetric"] {
        padding: 15px 18px;
        border: 1px solid var(--line);
        border-radius: 16px;
        background: #fff;
        box-shadow: 0 4px 14px #25365a08;
    }
    [data-testid="stMetricLabel"] p {
        color: var(--muted);
        font-size: 12px;
        font-weight: 600;
    }
    [data-testid="stMetricValue"] {
        color: var(--ink);
        font: 750 23px 'Manrope', sans-serif;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: var(--line) !important;
        border-radius: 16px !important;
        background: white;
        box-shadow: 0 5px 16px #25365a08;
    }
    div.stButton > button {
        min-height: 42px;
        border: 0;
        border-radius: 12px;
        color: white;
        background: linear-gradient(120deg, #3b82f6, #1d4ed8);
        font-weight: 700;
        box-shadow: 0 7px 15px #2563eb33;
    }
    div.stButton > button:hover {
        color: white;
        border: 0;
        background: #1d4ed8;
    }
    div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {
        border-color: var(--line);
        border-radius: 11px;
        background: white;
    }
    .story-title {
        margin: 0 0 7px;
        color: var(--ink);
        font: 700 16px/1.45 'Manrope', sans-serif;
        letter-spacing: -.2px;
    }
    .story-meta {
        color: var(--muted);
        font-size: 12px;
    }
    .story-tag {
        display: inline-block;
        margin-bottom: 8px;
        padding: 4px 9px;
        border-radius: 20px;
        color: #1d4ed8;
        background: #eff6ff;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: .45px;
        text-transform: uppercase;
    }
    .story-link {
        display: inline-block;
        padding: 8px 12px;
        border-radius: 10px;
        color: #1d4ed8 !important;
        background: #eff6ff;
        font-size: 12px;
        font-weight: 700;
        text-decoration: none !important;
        white-space: nowrap;
    }
    .story-link:hover { background: #dbeafe; }
    .empty-state {
        padding: 30px 24px;
        border: 1px dashed #d9deeb;
        border-radius: 16px;
        color: var(--muted);
        background: #fff;
        text-align: center;
    }
    .footer-note {
        margin-top: 2.5rem;
        padding-top: 1rem;
        border-top: 1px solid var(--line);
        color: #8a96aa;
        font-size: 11px;
        text-align: center;
    }
    @media (max-width: 700px) {
        .block-container { padding: 1.2rem 1rem 3rem; }
        .hero { padding: 27px 24px; border-radius: 19px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="brand-row">
        <div class="brand-mark" aria-hidden="true">
            <svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M4 27V15h7v12M11 27V7h9v20M20 27V12h8v15"
                    stroke="white" stroke-width="2.2" stroke-linecap="round"
                    stroke-linejoin="round"/>
                <path d="M14 12h3M14 17h3M14 22h3M23 17h2M23 22h2M7 19h1M7 23h1"
                    stroke="white" stroke-width="1.7" stroke-linecap="round"/>
            </svg>
        </div>
        <div>
            <div class="brand-name">Curio<span>AI</span> City</div>
            <div class="brand-tagline">YOUR WINDOW INTO WHAT'S NEXT</div>
        </div>
    </div>
    <section class="hero">
        <div class="hero-eyebrow">Your gateway to the AI world</div>
        <h1>Discover AI.<br>Understand it. Experiment with it.</h1>
        <p>News, learning, research, and hands-on experiments in one welcoming place.
        Follow your curiosity from a new discovery to what you can do with it.</p>
    </section>
    """,
    unsafe_allow_html=True,
)

load_dotenv()
database = ArticleDatabase(Path("curioai.db"))
articles = database.list_articles()
profile = database.get_learner_profile()
try:
    saved_interests = json.loads(profile.get("interests", "[]"))
except json.JSONDecodeError:
    saved_interests = []
if not isinstance(saved_interests, list) or not all(
    isinstance(item, str) for item in saved_interests
):
    saved_interests = []

TOPICS = [
    "Machine learning",
    "Neural networks",
    "Transformers",
    "LLMs",
    "Embeddings",
    "RAG",
    "Fine-tuning",
    "AI agents",
    "Multi-agent AI",
    "Evaluation",
    "Responsible AI",
]
INTEREST_OPTIONS = [
    "AI tools",
    "AI models",
    "AI research",
    "Healthcare",
    "Education",
    "Software development",
    "Business",
    "Creative AI",
]
LEARNING_GOALS = {
    "Machine learning": "Training, testing, and generalization",
    "Neural networks": "Learned representations and layers",
    "Transformers": "Attention mechanisms and architecture",
    "LLMs": "Tokens, inference, and context windows",
    "Embeddings": "Vector representations and similarity",
    "RAG": "Retrieval versus model knowledge",
    "Fine-tuning": "When and why to adapt models",
    "AI agents": "Tool selection and iterative execution",
    "Multi-agent AI": "Collaboration and orchestration",
    "Evaluation": "Accuracy, reliability, cost, and latency",
    "Responsible AI": "Privacy, safety, hallucinations, and security",
}
DISCOVERY_CATEGORIES = {
    "Tools & products": ("tool", "platform", "launch", "app", "product", "github"),
    "Models & research": ("model", "research", "paper", "benchmark", "llm", "arxiv"),
    "Agents & automation": ("agent", "automation", "workflow", "mcp"),
    "Industry & policy": ("company", "business", "industry", "policy", "regulation"),
}
RADAR_INDUSTRIES = {
    "Health & life sciences": ("health", "medical", "medicine", "drug", "biotech"),
    "Work & productivity": ("work", "workplace", "productivity", "jobs", "business"),
    "Education & research": ("education", "school", "student", "learning", "research"),
    "Software & developers": ("software", "developer", "coding", "code", "github", "agent"),
    "Creative & media": ("image", "video", "music", "art", "creator", "media"),
}


def article_category(title: str) -> str:
    normalized = title.casefold()
    for category, keywords in DISCOVERY_CATEGORIES.items():
        if any(keyword in normalized for keyword in keywords):
            return category
    return "Other AI developments"


def render_article(article, explain: bool = False) -> None:
    with st.container(border=True):
        story_cols = st.columns([5, 1, 1, 1] if explain else [5, 1, 1])
        with story_cols[0]:
            st.markdown(
                f'<span class="story-tag">{escape(article.source)}</span>'
                f'<div class="story-title">{escape(article.title)}</div>'
                f'<div class="story-meta">Published '
                f'{escape(article.published_at.strftime("%b %d, %Y · %H:%M"))}</div>',
                unsafe_allow_html=True,
            )
        with story_cols[1]:
            parsed_url = urlparse(article.url)
            if parsed_url.scheme in {"http", "https"} and parsed_url.netloc:
                st.markdown(
                    f'<a class="story-link" href="{escape(article.url, quote=True)}" '
                    'target="_blank" rel="noopener noreferrer">Read ↗</a>',
                    unsafe_allow_html=True,
                )
        with story_cols[2]:
            saved = database.is_article_saved(article.id)
            if st.button(
                "Saved" if saved else "Save",
                key=f"save_{article.id}",
                help="Keep this story in My Curio",
            ):
                if saved:
                    database.remove_saved_article(article.id)
                else:
                    database.save_article(article.id)
                st.rerun()
        if explain:
            with story_cols[3]:
                if st.button("Understand", key=f"understand_{article.id}"):
                    try:
                        explanations = st.session_state.setdefault(
                            "story_explanations", {}
                        )
                        explanations[article.id] = explain_story(
                            article.title,
                            article.url,
                            profile.get("skill_level", "Beginner"),
                        )
                    except (ValueError, RuntimeError, errors.APIError) as error:
                        st.error(f"Could not explain this story: {error}")
            explanation = st.session_state.get("story_explanations", {}).get(article.id)
            if explanation:
                st.divider()
                st.markdown("**Understand this story**")
                st.markdown(explanation)
                st.caption(
                    "This explanation is based on the headline and source link, not "
                    "the full article text."
                )


NAV_ITEMS = [
    "Overview",
    "AI Daily",
    "AI Academy",
    "AI Playground",
    "AI Mentor",
    "AI Discover",
    "AI Radar",
    "My Curio",
    "AI Briefings",
    "Product roadmap",
]
st.sidebar.markdown("### Explore CurioAI City")
st.sidebar.caption("Discover AI · Understand it · Experiment with it")
page = st.sidebar.radio("Platform", NAV_ITEMS, label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.caption(
    f"Learning level: {profile.get('skill_level', 'Beginner')}  \n"
    f"Saved stories: {len(database.list_saved_articles())}"
)

today = datetime.now().astimezone().date()
today_articles = [article for article in articles if article.published_at.date() == today]
completed_topics = database.list_completed_topics()

if page == "Overview":
    st.markdown("## Your gateway to the AI world")
    st.markdown(
        "Follow a story from **discovery** to **understanding**, **experimentation**, "
        "and what you can apply."
    )
    metric_cols = st.columns(4)
    metric_cols[0].metric("AI Daily", len(today_articles), "stories today")
    metric_cols[1].metric("In your archive", len(articles))
    metric_cols[2].metric("Saved to My Curio", len(database.list_saved_articles()))
    metric_cols[3].metric("Academy progress", f"{len(completed_topics)}/{len(TOPICS)}")

    st.info(
        "Start with AI Daily, explore a topic in AI Academy, then try it in the "
        "Playground. Your local profile can tailor the Mentor and Briefings."
    )
    st.markdown("### A few recent discoveries")
    if articles:
        for article in articles[:4]:
            render_article(article, explain=True)
    else:
        st.warning("Your news archive is empty. Open AI Daily and refresh it to begin.")
    st.caption(
        "Profile, saved stories, and progress are stored locally in curioai.db on this computer. "
        "This prototype has no account system or cloud sync."
    )

elif page == "AI Daily":
    st.markdown("## AI Daily")
    st.caption("Latest AI news and developments from Hacker News.")
    refresh_col, _ = st.columns([1, 4])
    with refresh_col:
        if st.button("↻ Refresh stories", use_container_width=True):
            try:
                fetched = fetch_ai_news()
                count = database.save_articles(fetched)
                st.toast(f"Added {count} new stories.", icon="✅")
                st.rerun()
            except (ValueError, requests.RequestException, sqlite3.Error) as error:
                st.error(f"Could not refresh stories: {error}")
    st.caption("News refresh is manual in this prototype; scheduled automation is not configured.")
    search = st.text_input("Search the AI news archive", placeholder="Search headlines...").casefold()
    filtered_articles = [item for item in articles if search in item.title.casefold()]
    st.caption(f"{len(filtered_articles)} stories")
    for article in filtered_articles:
        render_article(article, explain=True)

elif page == "AI Academy":
    st.markdown("## AI Academy")
    st.caption("Build your AI foundations with explanations tailored to your current level.")
    topics = list(LEARNING_GOALS)
    selected_topic = st.selectbox("Choose a topic", topics)
    skill_level = st.selectbox(
        "Explanation level",
        ["Beginner", "Intermediate", "Advanced"],
        index=["Beginner", "Intermediate", "Advanced"].index(
            profile.get("skill_level", "Beginner")
            if profile.get("skill_level", "Beginner") in {"Beginner", "Intermediate", "Advanced"}
            else "Beginner"
        ),
    )
    st.caption(LEARNING_GOALS[selected_topic])
    if st.button("Teach me this", type="primary"):
        try:
            st.session_state["academy_explanation"] = explain_concept(
                selected_topic,
                skill_level,
            )
            st.session_state["academy_topic"] = selected_topic
        except (ValueError, RuntimeError, errors.APIError) as error:
            st.error(f"Could not create the lesson: {error}")
    if st.session_state.get("academy_explanation"):
        st.markdown(st.session_state["academy_explanation"])
        lesson_topic = st.session_state.get("academy_topic", selected_topic)
        if st.button(
            "Mark lesson complete",
            key=f"complete_{lesson_topic}",
            disabled=lesson_topic in completed_topics,
        ):
            database.mark_topic_completed(lesson_topic)
            st.rerun()
    st.progress(len(completed_topics) / len(TOPICS))
    st.caption(f"{len(completed_topics)} of {len(TOPICS)} topics marked complete.")

elif page == "AI Playground":
    st.markdown("## AI Playground")
    st.caption(
        "Experiment with prompts, vector RAG, a LangGraph research workflow, "
        "images, and PDFs."
    )
    experiment_mode = st.selectbox(
        "Choose an experiment",
        [
            "Prompt laboratory",
            "RAG demo · ask the headline archive",
            "Agent planning · plan only, no tools run",
            "Multimodal · image or PDF",
        ],
    )
    prompt = st.text_area(
        "Your prompt",
        placeholder=(
            "Ask a question about recent AI stories..."
            if experiment_mode.startswith("RAG")
            else "Describe a task, prompt, or file..."
        ),
        key="playground_prompt",
    )
    upload = None
    if experiment_mode.startswith("Multimodal"):
        upload = st.file_uploader(
            "Optional image or PDF (maximum 10 MB)",
            type=["png", "jpg", "jpeg", "webp", "pdf"],
            key="playground_upload",
        )
    if experiment_mode.startswith("RAG"):
        vector_index = KnowledgeIndex()
        st.caption(
            f"Persistent SQLite vector index: {vector_index.count()} headlines indexed."
        )
        if st.button("Sync saved headlines to vector index"):
            try:
                indexed_count = vector_index.sync_articles(articles)
                st.success(f"Indexed {indexed_count} new or changed headlines.")
            except (ValueError, RuntimeError, sqlite3.Error, errors.APIError) as error:
                st.error(f"Could not sync the vector index: {error}")
    if upload is not None and upload.type and upload.type.startswith("image/"):
        st.image(upload, caption=upload.name, width=400)
    if st.button("Run experiment", type="primary"):
        st.session_state.pop("playground_response", None)
        st.session_state.pop("playground_sources", None)
        try:
            if experiment_mode.startswith("RAG"):
                result = run_research_workflow(
                    prompt,
                    skill_level=profile.get("skill_level", "Beginner"),
                )
                st.session_state["playground_sources"] = result["sources"]
                st.session_state["playground_trace"] = result["trace"]
                st.session_state["playground_response"] = result["answer"]
            else:
                experiment_prompt = prompt
                if experiment_mode.startswith("Agent planning"):
                    experiment_prompt = (
                        "Create a safe, step-by-step plan for this task. List which "
                        "tools an agent might need, but do not claim to call tools or "
                        "perform actions. Task: " + prompt
                    )
                attachment = (upload.getvalue(), upload.type) if upload else None
                st.session_state["playground_response"] = run_playground(
                    experiment_prompt,
                    attachment=attachment,
                )
            st.session_state["playground_result_mode"] = experiment_mode
        except (ValueError, RuntimeError, errors.APIError) as error:
            st.error(f"Could not run the experiment: {error}")
    if (
        st.session_state.get("playground_response")
        and st.session_state.get("playground_result_mode") == experiment_mode
    ):
        st.markdown("### Model response")
        st.markdown(st.session_state["playground_response"])
    if experiment_mode.startswith("RAG"):
        sources = st.session_state.get("playground_sources", [])
        if sources:
            st.markdown("#### Vector-retrieved sources")
            for source in sources:
                st.markdown(
                    f"- [{escape(source['title'])}]({escape(source['url'], quote=True)})"
                    if source.get("url")
                    else f"- {escape(source['title'])}"
                )
        trace = st.session_state.get("playground_trace", [])
        if trace:
            with st.expander("Research workflow trace"):
                for step in trace:
                    st.write(f"- {step}")
    st.caption(
        "RAG retrieves headline metadata only through the local MCP vector-search "
        "tool. LangGraph sequences specialist steps using one Gemini model; this is "
        "not independent autonomous agents or external fact-checking. Agent planning "
        "does not execute tools. Audio/video are not implemented, and uploaded files "
        "are not saved to the archive."
    )

elif page == "AI Mentor":
    st.markdown("## AI Mentor")
    st.caption("A learning companion that uses your local skill level, goal, and interests.")
    st.info(
        f"Current learner profile: {profile.get('skill_level', 'Beginner')} level · "
        f"goal: {profile.get('learning_goal') or 'not set'}"
    )
    mentor_history = st.session_state.setdefault("mentor_history", [])
    for role, message in mentor_history:
        with st.chat_message(role):
            st.markdown(message)
    with st.form("mentor_form", clear_on_submit=True):
        mentor_question = st.text_area(
            "Ask your mentor",
            placeholder="How should I start learning about RAG?",
            max_chars=4000,
        )
        mentor_submit = st.form_submit_button("Ask mentor", type="primary")
    if mentor_submit:
        try:
            response = mentor_reply(
                mentor_question,
                profile.get("skill_level", "Beginner"),
                profile.get("learning_goal", ""),
                saved_interests,
                history=mentor_history,
            )
            mentor_history.extend(
                [("user", mentor_question), ("assistant", response)]
            )
            st.rerun()
        except (ValueError, RuntimeError, errors.APIError) as error:
            st.error(f"The mentor could not respond: {error}")
    st.caption("Mentor conversation is kept in this browser session only.")

elif page == "AI Discover":
    st.markdown("## AI Discover")
    st.caption("Browse tools, models, research, agents, and industry developments.")
    category_options = ["All categories", *DISCOVERY_CATEGORIES, "Other AI developments"]
    category = st.selectbox("Explore a category", category_options)
    categorized = [
        article
        for article in articles
        if category == "All categories" or article_category(article.title) == category
    ]
    st.caption(
        "Categories are estimated from headline keywords; they are not editorially verified."
    )
    if not categorized:
        st.info("No saved headlines fit this category yet. Refresh AI Daily to discover more.")
    for article in categorized:
        render_article(article, explain=True)

elif page == "AI Radar":
    st.markdown("## AI Radar")
    st.caption("A lightweight view of where AI appears in your current news archive.")
    st.warning(
        "These are keyword mentions in stored headlines, not market research, sentiment, "
        "or a forecast. A real trend radar needs broader sources and validated analysis."
    )
    counts = {
        industry: sum(
            any(term in article.title.casefold() for term in keywords)
            for article in articles
        )
        for industry, keywords in RADAR_INDUSTRIES.items()
    }
    if articles:
        st.bar_chart(counts, horizontal=True)
        st.markdown("### Signals from the archive")
        for industry, count in sorted(counts.items(), key=lambda item: item[1], reverse=True):
            st.write(f"**{industry}:** {count} headline mentions")
    else:
        st.info("Refresh AI Daily to start collecting headlines for the radar.")

elif page == "My Curio":
    st.markdown("## My Curio")
    st.caption("Your preferences, saved stories, and learning progress on this device.")
    st.info(
        "This is a local single-user profile, not a secure account. Avoid entering "
        "sensitive personal information."
    )
    with st.form("profile_form"):
        display_name = st.text_input(
            "Name or nickname",
            value=profile.get("display_name", ""),
            max_chars=80,
        )
        profile_level = st.selectbox(
            "Current AI experience",
            ["Beginner", "Intermediate", "Advanced"],
            index=["Beginner", "Intermediate", "Advanced"].index(
                profile.get("skill_level", "Beginner")
                if profile.get("skill_level", "Beginner") in {"Beginner", "Intermediate", "Advanced"}
                else "Beginner"
            ),
        )
        learning_goal = st.text_input(
            "What do you want to achieve?",
            value=profile.get("learning_goal", ""),
            max_chars=240,
        )
        interests = st.multiselect(
            "Topics you care about",
            INTEREST_OPTIONS,
            default=[item for item in saved_interests if item in INTEREST_OPTIONS],
        )
        frequency = st.selectbox(
            "Briefing preference",
            ["Daily", "Weekly"],
            index=0 if profile.get("briefing_frequency", "Daily") == "Daily" else 1,
        )
        profile_submit = st.form_submit_button("Save my preferences", type="primary")
    if profile_submit:
        database.save_learner_profile(
            display_name,
            profile_level,
            learning_goal,
            interests,
            frequency,
        )
        st.success("Preferences saved locally.")
        st.rerun()

    st.markdown("### Learning progress")
    st.progress(len(completed_topics) / len(TOPICS))
    st.caption(f"{len(completed_topics)} of {len(TOPICS)} Academy topics completed.")
    st.markdown("### Recommended for you")
    if saved_interests:
        recommendations = retrieve_articles(
            " ".join(saved_interests),
            articles,
            limit=5,
        )
    else:
        recommendations = []
    if recommendations:
        for article in recommendations:
            render_article(article)
    else:
        st.caption(
            "Set interests in your profile to get headline-based recommendations."
        )
    st.markdown("### Saved knowledge")
    saved_articles = database.list_saved_articles()
    if saved_articles:
        for article in saved_articles:
            render_article(article)
    else:
        st.info("Save a story from AI Daily or AI Discover to keep it here.")

elif page == "AI Briefings":
    st.markdown("## AI Briefings")
    st.caption("Generate an AI news briefing focused on the topics you care about.")
    frequency = profile.get("briefing_frequency", "Daily")
    if frequency not in {"Daily", "Weekly"}:
        frequency = "Daily"
    st.write(
        f"Your preference: **{frequency}** · "
        f"Interests: {', '.join(saved_interests) or 'general AI news'}"
    )
    if not articles:
        st.warning("Refresh AI Daily before creating a briefing.")
    else:
        period_articles = articles_for_period(articles, frequency)
        st.caption(
            f"Using {len(period_articles)} archived stories from the last "
            f"{'24 hours' if frequency == 'Daily' else '7 days'}."
        )
        if not period_articles:
            st.info("No archived stories fall within this briefing period.")
        elif st.button("Generate personalized briefing", type="primary"):
            try:
                st.session_state["personalized_briefing"] = generate_briefing(
                    period_articles,
                    os.getenv("GEMINI_API_KEY"),
                    focus_areas=saved_interests,
                )
            except (ValueError, RuntimeError, errors.APIError) as error:
                st.error(f"Could not generate the briefing: {error}")
        report = st.session_state.get("personalized_briefing")
        if report:
            st.markdown("### Preview")
            st.markdown(report)
            sender = os.getenv("EMAIL_SENDER")
            password = os.getenv("EMAIL_PASSWORD")
            receiver = os.getenv("EMAIL_RECEIVER")
            if all([sender, password, receiver]):
                st.caption(f"Manual delivery is configured for {receiver}.")
                if st.button("Email this briefing now"):
                    try:
                        send_email(
                            report,
                            sender,
                            password,
                            receiver,
                            profile.get("briefing_frequency", "Daily"),
                        )
                        st.success("Briefing email sent.")
                    except (smtplib.SMTPException, OSError, ValueError) as error:
                        st.error(f"Could not send briefing email: {error}")
            else:
                st.caption(
                    "To email a briefing, set EMAIL_SENDER, EMAIL_PASSWORD, and "
                    "EMAIL_RECEIVER in .env."
                )
    st.info(
        "Briefings can be generated and manually emailed. Automatic daily/weekly "
        "delivery and audio summaries are planned, but are not configured in this app."
    )

elif page == "Product roadmap":
    st.markdown("## CurioAI City · Product roadmap")
    st.caption("From today's working prototypes to the long-term learning platform.")
    roadmap = [
        ("0 · Foundation", "Python architecture, APIs, tests, and CI/CD", "Complete"),
        ("1 · AI Daily", "News ingestion, SQLite, search, and automatic updates", "In progress; refresh is manual"),
        ("2 · AI Academy", "Beginner-to-advanced explanations", "Tutor prototype"),
        ("3 · Knowledge Engine", "Embeddings, vector search, and grounded research", "SQLite vector RAG prototype"),
        ("4 · Autonomous Agent", "Tool use, reasoning loops, and planning", "Planned"),
        ("5 · Agentic Workflows", "Conditional research, verification, and state", "LangGraph prototype"),
        ("6 · Multi-Agent System", "Discovery, analysis, verification, and learning agents", "Sequential specialist workflow prototype"),
        ("7 · Multimodal AI", "Text, image, audio, video, and documents", "Image/PDF prototype"),
        ("8 · Learning Platform", "Playground, mentor, and personalization", "Prompt/chat prototype"),
        ("9 · Business Pilot", "Accounts, analytics, security, and reliability", "Planned"),
    ]
    for start in range(0, len(roadmap), 2):
        columns = st.columns(2)
        for column, (phase, capability, status) in zip(columns, roadmap[start:start + 2]):
            with column:
                with st.container(border=True):
                    st.caption(status.upper())
                    st.markdown(f"**{phase}**")
                    st.write(capability)
    st.markdown("### Product principle")
    st.write(
        "Every AI news story should become an opportunity to discover what happened, "
        "understand the underlying concept, experiment safely, apply the idea, and save "
        "useful learning."
    )
    st.markdown("### Target audiences")
    st.write("Beginners · Students · Professionals · Developers · Businesses")
    st.markdown("### Long-term direction")
    st.write(
        "Validate whether people return, learn, and apply what they discover before "
        "considering subscriptions or paid infrastructure."
    )
    st.caption(
        "The current app is a portfolio prototype. No production accounts, subscription "
        "billing, cloud sync, deployed agent teams, or audio/video pipeline are active."
    )

st.markdown(
    '<div class="footer-note">CurioAI City · Discover AI. Understand it. Experiment with it.</div>',
    unsafe_allow_html=True,
)
