"""MCP server exposing DocMind document-search tools.

Run with: python -m mcp_server.server
"""

from mcp.server.fastmcp import FastMCP

from app.services.knowledge_base import get_knowledge_base

mcp = FastMCP("DocMind")


@mcp.tool()
def list_indexed_documents() -> list[str]:
    """List PDF filenames currently indexed by DocMind."""
    return get_knowledge_base().list_documents()


@mcp.tool()
def search_documents(question: str, top_k: int = 5) -> list[dict]:
    """Search indexed PDFs and return passages with their page references."""
    if not question.strip():
        return []
    if not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20")
    return get_knowledge_base().search(question, top_k)


if __name__ == "__main__":
    mcp.run()
