import logging
import requests
from langchain.tools import tool
from src.utils.readability import ReadabilityExtractor

logger = logging.getLogger(__name__)

@tool("web_fetch", parse_docstring=True)
def web_fetch_tool(url: str) -> str:
    """Fetch the contents of a web page at a given URL.

    Args:
        url: The URL to fetch the contents of.
    """
    try:
        # User-Agent to avoid being blocked by some sites
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        html_content = response.text
        
        extractor = ReadabilityExtractor()
        article = extractor.extract_article(html_content)
        return article.to_markdown()[:4096]
        
    except Exception as e:
        logger.error(f"Failed to fetch {url}: {e}")
        return f"Error fetching URL: {str(e)}"
