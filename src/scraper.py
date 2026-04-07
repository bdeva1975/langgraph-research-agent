# src/scraper.py
# Scrapes and cleans web pages from search results.

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from src.state import ResearchState, ScrapedSource


def scrape_pages(state: ResearchState, config: dict) -> ResearchState:
    """
    Node: Web Scraper
    Visits each search result URL, extracts the main
    content, and converts it to clean markdown text.
    """
    search_results = state["search_results"]
    max_chars = config["scraper"]["max_chars"]
    timeout = config["scraper"]["timeout"]
    scraped = []

    print(f"\n📄 Scraping {len(search_results)} pages...")

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    for result in search_results:
        url = result["url"]
        title = result["title"]
        try:
            response = requests.get(
                url,
                headers=headers,
                timeout=timeout
            )
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "lxml")

            # Remove noise elements
            for tag in soup(
                ["script", "style", "nav", "footer",
                 "header", "aside", "form", "iframe"]
            ):
                tag.decompose()

            # Extract main content
            main = (
                soup.find("main") or
                soup.find("article") or
                soup.find("div", {"id": "content"}) or
                soup.find("div", {"class": "content"}) or
                soup.body
            )

            if main:
                content = md(str(main))
                # Clean up excessive whitespace
                lines = [
                    line for line in content.split("\n")
                    if line.strip()
                ]
                content = "\n".join(lines)[:max_chars]
            else:
                content = result["snippet"]

            if content.strip():
                scraped.append(ScrapedSource(
                    url=url,
                    title=title,
                    content=content
                ))
                print(f"   ✅ Scraped: {title[:50]}...")
            else:
                print(f"   ⚠️  Empty content: {url[:50]}...")

        except Exception as e:
            print(f"   ⚠️  Could not scrape {url[:50]}: {e}")

    print(f"   ✅ Successfully scraped {len(scraped)} pages.")
    return {**state, "scraped_sources": scraped}