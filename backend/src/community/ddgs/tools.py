import json
from langchain.tools import tool
from ddgs import DDGS
from src.config import get_app_config

@tool("web_search", parse_docstring=True)
def web_search_tool(query: str) -> str:
    """Search the web using DuckDuckGo.

    Args:
        query: The query to search for.
    """
    config = get_app_config().get_tool_config("web_search")
    max_results = 5
    if config is not None and "max_results" in config.model_extra:
        max_results = config.model_extra.get("max_results")

    # DDGS search returns a generator or list of dicts
    # Each result has 'title', 'href', 'body'
    results = []
    try:
        with DDGS() as ddgs:
            # text() returns an iterator or list
            search_results = ddgs.text(query, max_results=max_results)
            for r in search_results:
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "snippet": r.get("body", "")
                })
    except Exception as e:
        return f"Error performing search: {str(e)}"

    json_results = json.dumps(results, indent=2, ensure_ascii=False)
    return json_results
