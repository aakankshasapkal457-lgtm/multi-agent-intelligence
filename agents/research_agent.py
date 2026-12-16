
import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from urllib.parse import urlparse


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/131.0 Safari/537.36"
    )
}

MAX_RESULTS = 5
MAX_TEXT_LENGTH = 4000
TIMEOUT = 12


def clean_text(text: str) -> str:
    """Remove excess whitespace from extracted text."""
    return " ".join(text.split())


def fetch_page(result: dict) -> dict:
    """Fetch a search result page and extract its readable text."""

    url = result.get("href") or result.get("url") or ""
    title = result.get("title") or "Untitled page"
    snippet = result.get("body") or result.get("snippet") or ""

    if not url.startswith(("http://", "https://")):
        return {
            "title": title,
            "url": url,
            "snippet": snippet,
            "content": "",
            "domain": "",
            "fetch_status": "skipped_invalid_url",
        }

    domain = urlparse(url).netloc

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=TIMEOUT,
            allow_redirects=True,
        )
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")
        if "html" not in content_type.lower():
            return {
                "title": title,
                "url": url,
                "snippet": snippet,
                "content": "",
                "domain": domain,
                "fetch_status": "non_html",
            }

        soup = BeautifulSoup(response.text, "html.parser")

        for element in soup(
            ["script", "style", "nav", "footer", "header", "noscript"]
        ):
            element.decompose()

        page_title = soup.title.get_text(" ", strip=True) if soup.title else title
        main = soup.find("main") or soup.find("article") or soup.body

        content = clean_text(main.get_text(" ", strip=True)) if main else ""
        content = content[:MAX_TEXT_LENGTH]

        return {
            "title": page_title or title,
            "url": response.url,
            "snippet": snippet,
            "content": content,
            "domain": domain,
            "fetch_status": "success" if content else "empty_content",
        }

    except requests.RequestException as error:
        return {
            "title": title,
            "url": url,
            "snippet": snippet,
            "content": "",
            "domain": domain,
            "fetch_status": "fetch_failed",
            "fetch_error": str(error)[:250],
        }


def research_topic(question: str) -> dict:
    """
    Search the web, retrieve available pages, and return source details.
    """

    question = question.strip()

    if not question:
        return {
            "status": "error",
            "message": "Please enter a research question.",
            "results": [],
        }

    try:
        with DDGS() as search_engine:
            search_results = list(
                search_engine.text(
                    question,
                    max_results=MAX_RESULTS,
                )
            )

    except Exception as error:
        return {
            "status": "error",
            "question": question,
            "message": (
                "Web search failed. Check your internet connection "
                "or whether the search provider is available."
            ),
            "details": str(error)[:300],
            "results": [],
        }

    if not search_results:
        return {
            "status": "success",
            "question": question,
            "results": [],
            "result_count": 0,
            "message": "The search provider returned no results.",
        }

    fetched_results = []

    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [
            executor.submit(fetch_page, item)
            for item in search_results
        ]

        for future in as_completed(futures):
            try:
                fetched_results.append(future.result())
            except Exception:
                continue

    # Preserve search ranking rather than network completion order.
    result_by_url = {item["url"]: item for item in fetched_results}
    ordered_results = []

    for item in search_results:
        url = item.get("href") or item.get("url") or ""
        page = result_by_url.get(url)

        if page is None:
            page = {
                "title": item.get("title") or "Untitled page",
                "url": url,
                "snippet": item.get("body") or "",
                "content": "",
                "domain": urlparse(url).netloc,
                "fetch_status": "not_fetched",
            }

        ordered_results.append(page)

    return {
        "status": "success",
        "question": question,
        "searched_at": datetime.now(timezone.utc).isoformat(),
        "result_count": len(ordered_results),
        "sources_with_content": sum(
            1 for item in ordered_results if item.get("content")
        ),
        "results": ordered_results,
        "notice": (
            "Search snippets and page content are unverified source material. "
            "Websites may block access or provide incomplete text. "
            "Verify important claims against the original sources."
        ),
    }
