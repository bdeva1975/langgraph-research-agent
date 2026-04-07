# src/search.py
# Performs web searches using Tavily Search API.

import os
from tavily import TavilyClient
from src.state import ResearchState, SearchResult


def search_web(state: ResearchState, config: dict) -> ResearchState:
    """
    Node: Web Searcher
    Runs each generated search query through Tavily
    and collects the top results.
    """
    queries = state["search_queries"]
    max_results = config["search"]["max_results"]
    all_results = []
    seen_urls = set()

    client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    print(f"\n🌐 Searching the web for {len(queries)} queries...")

    for query in queries:
        print(f"   Searching: {query[:60]}...")
        try:
            response = client.search(
                query=query,
                max_results=max_results,
                include_raw_content=False
            )
            results = response.get("results", [])
            for r in results:
                url = r.get("url", "")
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    all_results.append(SearchResult(
                        title=r.get("title", ""),
                        url=url,
                        snippet=r.get("content", "")
                    ))
            print(f"   ✅ Found {len(results)} results.")
        except Exception as e:
            print(f"   ⚠️  Search failed: {e}")

    print(f"   ✅ Found {len(all_results)} unique results total.")
    return {**state, "search_results": all_results}