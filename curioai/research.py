import os
from typing import Protocol, TypedDict

from langchain_core.documents import Document
from langchain_core.language_models import BaseChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph

from curioai.knowledge import DEFAULT_INDEX_PATH
from curioai.mcp_client import MCPVectorSearch


class VectorSearch(Protocol):
    def search(self, query: str, limit: int = 5) -> list[Document]: ...


class ResearchState(TypedDict, total=False):
    question: str
    skill_level: str
    documents: list[Document]
    sources: list[dict[str, str]]
    analysis: str
    verification: str
    answer: str
    trace: list[str]


def build_research_workflow(
    index: VectorSearch,
    model: BaseChatModel,
    top_k: int = 5,
):
    analysis_chain = (
        ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are the Analysis Agent. Analyze the provided retrieved "
                    "headline records only. Identify what they directly support, "
                    "relevant AI concepts, and uncertainties. Do not invent article "
                    "details. Cite records using their [number].",
                ),
                ("human", "Question: {question}\n\nEvidence:\n{evidence}"),
            ]
        )
        | model
        | StrOutputParser()
    )
    verification_chain = (
        ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are the Verification Agent. Compare each factual claim in "
                    "the analysis to the supplied headline evidence. Keep supported "
                    "claims, qualify or remove unsupported ones, and state that "
                    "headlines are not full article evidence. Do not browse or claim "
                    "independent verification.",
                ),
                ("human", "Analysis:\n{analysis}\n\nEvidence:\n{evidence}"),
            ]
        )
        | model
        | StrOutputParser()
    )
    learning_chain = (
        ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are the Learning Agent. Explain the verified research "
                    "clearly at the learner's requested skill level. Separate facts "
                    "from uncertainty, include useful concepts and one practical "
                    "next step, and cite evidence as [1], [2].",
                ),
                (
                    "human",
                    "Skill level: {skill_level}\nQuestion: {question}\n"
                    "Verified notes:\n{verification}\nEvidence:\n{evidence}",
                ),
            ]
        )
        | model
        | StrOutputParser()
    )

    def discovery_agent(state: ResearchState) -> dict:
        documents = index.search(state["question"], limit=top_k)
        sources = [
            {
                "article_id": str(document.metadata.get("article_id", "")),
                "title": str(document.metadata.get("title", "Untitled headline")),
                "url": str(document.metadata.get("url", "")),
            }
            for document in documents
        ]
        return {
            "documents": documents,
            "sources": sources,
            "trace": ["Discovery Agent: retrieved relevant vector-index records."],
        }

    def analysis_agent(state: ResearchState) -> dict:
        analysis = analysis_chain.invoke(
            {
                "question": state["question"],
                "evidence": _format_evidence(state.get("documents", [])),
            }
        )
        return {
            "analysis": analysis,
            "trace": [*state.get("trace", []), "Analysis Agent: summarized the retrieved evidence."],
        }

    def verification_agent(state: ResearchState) -> dict:
        verification = verification_chain.invoke(
            {
                "analysis": state.get("analysis", ""),
                "evidence": _format_evidence(state.get("documents", [])),
            }
        )
        return {
            "verification": verification,
            "trace": [
                *state.get("trace", []),
                "Verification Agent: checked claims against indexed headlines.",
            ],
        }

    def learning_agent(state: ResearchState) -> dict:
        answer = learning_chain.invoke(
            {
                "skill_level": state.get("skill_level", "Beginner"),
                "question": state["question"],
                "verification": state.get("verification", ""),
                "evidence": _format_evidence(state.get("documents", [])),
            }
        )
        return {
            "answer": answer,
            "trace": [*state.get("trace", []), "Learning Agent: prepared the learner-focused response."],
        }

    def no_evidence(state: ResearchState) -> dict:
        return {
            "answer": (
                "I could not find relevant indexed headlines for that question. "
                "Sync your news archive or try different terms."
            ),
            "sources": [],
            "trace": ["Discovery Agent: no relevant records were found; stopped the workflow."],
        }

    graph = StateGraph(ResearchState)
    graph.add_node("discovery", discovery_agent)
    graph.add_node("analysis", analysis_agent)
    graph.add_node("verification", verification_agent)
    graph.add_node("learning", learning_agent)
    graph.add_node("no_evidence", no_evidence)
    graph.add_edge(START, "discovery")
    graph.add_conditional_edges(
        "discovery",
        lambda state: "analysis" if state.get("documents") else "no_evidence",
        {"analysis": "analysis", "no_evidence": "no_evidence"},
    )
    graph.add_edge("analysis", "verification")
    graph.add_edge("verification", "learning")
    graph.add_edge("learning", END)
    graph.add_edge("no_evidence", END)
    return graph.compile()


def run_research_workflow(
    question: str,
    skill_level: str = "Beginner",
    api_key: str | None = None,
    index_path: str = str(DEFAULT_INDEX_PATH),
    top_k: int = 5,
) -> dict:
    if not question.strip():
        raise ValueError("Enter a research question")
    if skill_level not in {"Beginner", "Intermediate", "Advanced"}:
        raise ValueError("Choose a supported skill level")
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("Add GEMINI_API_KEY to .env to run the research workflow")

    index = MCPVectorSearch(api_key=key, index_path=index_path)
    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        api_key=key,
        temperature=0,
    )
    workflow = build_research_workflow(index, model, top_k=top_k)
    result = workflow.invoke(
        {
            "question": question.strip(),
            "skill_level": skill_level,
            "trace": [],
        }
    )
    return {
        "answer": result.get("answer", ""),
        "sources": result.get("sources", []),
        "trace": result.get("trace", []),
    }


def _format_evidence(documents: list[Document]) -> str:
    if not documents:
        return "No matching records."
    lines = []
    for index, document in enumerate(documents, start=1):
        title = document.metadata.get("title", "Untitled headline")
        url = document.metadata.get("url", "No URL")
        lines.append(
            f"[{index}] {title} ({url})\n"
            f"{document.page_content}"
        )
    return "\n\n".join(lines)
