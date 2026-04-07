# src/state.py
# Defines the shared state that flows through the LangGraph agent.

from typing import TypedDict, List, Optional


class SearchResult(TypedDict):
    """A single web search result."""
    title: str
    url: str
    snippet: str


class ScrapedSource(TypedDict):
    """A scraped and cleaned web page."""
    url: str
    title: str
    content: str


class SummarizedSource(TypedDict):
    """A summarized version of a scraped source."""
    url: str
    title: str
    summary: str


class ResearchState(TypedDict):
    """
    The complete state of the research agent.
    Every node reads from and writes to this state.
    """
    # Input
    topic: str                              # original research topic

    # Rewriter output
    search_queries: List[str]               # generated search queries

    # Search output
    search_results: List[SearchResult]      # raw search results

    # Scraper output
    scraped_sources: List[ScrapedSource]    # scraped page content

    # Summarizer output
    summaries: List[SummarizedSource]       # per-source summaries

    # Final output
    final_report: Optional[str]             # compiled research report
    report_path: Optional[str]             # path to saved report file

    # Control
    error: Optional[str]                    # error message if any