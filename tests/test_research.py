from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from curioai.research import build_research_workflow


class FakeIndex:
    def __init__(self, documents: list[Document]) -> None:
        self.documents = documents

    def search(self, query: str, limit: int = 5) -> list[Document]:
        return self.documents[:limit]


def test_research_graph_stops_when_discovery_finds_no_evidence() -> None:
    model = RunnableLambda(lambda _: AIMessage(content="should not be called"))
    workflow = build_research_workflow(FakeIndex([]), model)

    result = workflow.invoke(
        {"question": "What is in this archive?", "skill_level": "Beginner"}
    )

    assert "could not find relevant indexed headlines" in result["answer"]
    assert result["trace"] == [
        "Discovery Agent: no relevant records were found; stopped the workflow."
    ]


def test_research_graph_runs_specialist_nodes_and_returns_citations() -> None:
    document = Document(
        page_content="Headline: A transformer model launch",
        metadata={
            "article_id": "42",
            "title": "A transformer model launch",
            "url": "https://example.com/42",
        },
    )
    model = RunnableLambda(lambda _: AIMessage(content="Grounded response [1]."))
    workflow = build_research_workflow(FakeIndex([document]), model)

    result = workflow.invoke(
        {
            "question": "What happened?",
            "skill_level": "Beginner",
            "trace": [],
        }
    )

    assert result["answer"] == "Grounded response [1]."
    assert result["sources"][0]["article_id"] == "42"
    assert [step.split(":")[0] for step in result["trace"]] == [
        "Discovery Agent",
        "Analysis Agent",
        "Verification Agent",
        "Learning Agent",
    ]
