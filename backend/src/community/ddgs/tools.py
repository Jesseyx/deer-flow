import json
from typing import Literal

from ddgs import DDGS
from langchain.tools import tool

from src.config import get_app_config


@tool("web_search", parse_docstring=True)
def web_search_tool(query: str, search_type: Literal["text", "news", "images", "videos"] = "text") -> str:
    """Search the web using DuckDuckGo.

    Args:
        query: The query to search for.
        search_type: Search mode ("text", "news", "images", "videos"). Defaults to "text".
    """
    config = get_app_config().get_tool_config("web_search")
    max_results = 5
    if config is not None and "max_results" in config.model_extra:
        max_results = config.model_extra.get("max_results")

    # DDGS search returns a generator or list of dicts
    results = []
    try:
        # Increase timeout to 20 seconds to avoid timeouts with slow engines
        with DDGS(timeout=20) as ddgs:
            if search_type == "text":
                # text() returns {'title', 'href', 'body'}
                search_results = ddgs.text(query, max_results=max_results)
                for r in search_results:
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("href", ""),
                        "snippet": r.get("body", "")
                    })
            elif search_type == "news":
                # news() returns {'date', 'title', 'body', 'url', 'image', 'source'}
                search_results = ddgs.news(query, max_results=max_results)
                for r in search_results:
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("url", ""),
                        "snippet": r.get("body", ""),
                        "date": r.get("date", ""),
                        "source": r.get("source", "")
                    })
            elif search_type == "images":
                # images() returns {'title', 'image', 'thumbnail', 'url', 'height', 'width', 'source'}
                search_results = ddgs.images(query, max_results=max_results)
                for r in search_results:
                    results.append({
                        "title": r.get("title", ""),
                        "image_url": r.get("image", ""),
                        "source_url": r.get("url", ""),
                        "thumbnail": r.get("thumbnail", ""),
                        "source": r.get("source", "")
                    })
            elif search_type == "videos":
                # videos() returns {'title', 'content', 'description', 'duration', 'embed_url', 'publisher', ...}
                search_results = ddgs.videos(query, max_results=max_results)
                for r in search_results:
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("content", ""),  # Using content as main URL
                        "snippet": r.get("description", ""),
                        "duration": r.get("duration", ""),
                        "publisher": r.get("publisher", ""),
                        "embed_url": r.get("embed_url", "")
                    })
            else:
                return f"Error: Unsupported search_type '{search_type}'"

    except Exception as e:
        return f"Error performing search: {str(e)}"

    json_results = json.dumps(results, indent=2, ensure_ascii=False)
    return json_results
