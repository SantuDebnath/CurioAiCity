import asyncio
import os
import sys
from pathlib import Path

from langchain_core.documents import Document
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from curioai.knowledge import DEFAULT_INDEX_PATH


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class MCPVectorSearch:
    """LangChain-compatible vector retriever backed by the local MCP server."""

    def __init__(
        self,
        api_key: str,
        index_path: str | Path = DEFAULT_INDEX_PATH,
    ) -> None:
        self.api_key = api_key
        self.index_path = Path(index_path)

    def search(self, query: str, limit: int = 5) -> list[Document]:
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(self._search(query, limit))
        raise RuntimeError(
            "MCP vector search must run outside an active asyncio event loop"
        )

    async def _search(self, query: str, limit: int) -> list[Document]:
        environment = os.environ.copy()
        environment["GEMINI_API_KEY"] = self.api_key
        environment["CURIOAI_VECTOR_DB"] = str(self.index_path.resolve())
        server = StdioServerParameters(
            command=sys.executable,
            args=["-m", "curioai.mcp_server"],
            env=environment,
            cwd=PROJECT_ROOT,
        )
        async with stdio_client(server) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                result = await session.call_tool(
                    "search_vector_archive",
                    {"query": query, "limit": limit},
                )

        if result.isError:
            messages = [
                item.text
                for item in result.content
                if getattr(item, "type", None) == "text"
            ]
            detail = "\n".join(messages) or "The MCP tool returned an error."
            raise RuntimeError(f"MCP vector search failed: {detail}")

        structured = result.structuredContent
        records = structured.get("result") if isinstance(structured, dict) else None
        if not isinstance(records, list):
            raise RuntimeError("MCP vector search returned an invalid response")

        documents = []
        for record in records:
            if not isinstance(record, dict) or not isinstance(
                record.get("content"), str
            ):
                raise RuntimeError("MCP vector search returned an invalid document")
            documents.append(
                Document(
                    page_content=record["content"],
                    metadata={
                        key: str(value)
                        for key, value in record.items()
                        if key != "content"
                    },
                )
            )
        return documents
