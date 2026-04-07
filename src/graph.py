# src/graph.py
# Defines the LangGraph state machine that orchestrates all nodes.

from langgraph.graph import StateGraph, END
from src.state import ResearchState
from src.rewriter import rewrite_queries
from src.search import search_web
from src.scraper import scrape_pages
from src.summarizer import summarize_sources, compile_report


def build_graph(config: dict):
    """
    Builds and compiles the LangGraph research agent.

    Graph flow:
    rewrite → search → scrape → summarize → compile → END
    """

    # ── Wrap each node to inject config ───────────────────────────
    def node_rewrite(state: ResearchState) -> ResearchState:
        return rewrite_queries(state, config)

    def node_search(state: ResearchState) -> ResearchState:
        return search_web(state, config)

    def node_scrape(state: ResearchState) -> ResearchState:
        return scrape_pages(state, config)

    def node_summarize(state: ResearchState) -> ResearchState:
        return summarize_sources(state, config)

    def node_compile(state: ResearchState) -> ResearchState:
        return compile_report(state, config)

    # ── Conditional edge: skip compile if no summaries ─────────────
    def should_compile(state: ResearchState) -> str:
        if state.get("summaries") and len(state["summaries"]) > 0:
            return "compile"
        return "end"

    # ── Build the graph ────────────────────────────────────────────
    graph = StateGraph(ResearchState)

    # Add nodes
    graph.add_node("rewrite",   node_rewrite)
    graph.add_node("search",    node_search)
    graph.add_node("scrape",    node_scrape)
    graph.add_node("summarize", node_summarize)
    graph.add_node("compile",   node_compile)

    # Add edges
    graph.set_entry_point("rewrite")
    graph.add_edge("rewrite",   "search")
    graph.add_edge("search",    "scrape")
    graph.add_edge("scrape",    "summarize")

    # Conditional edge after summarize
    graph.add_conditional_edges(
        "summarize",
        should_compile,
        {
            "compile": "compile",
            "end": END
        }
    )
    graph.add_edge("compile", END)

    return graph.compile()


def visualize_graph(app):
    """Print a simple text representation of the graph flow."""
    print("\n📊 Graph Structure:")
    print("─" * 45)
    print("  START")
    print("    ↓")
    print("  [rewrite]   — Generate search queries")
    print("    ↓")
    print("  [search]    — Search the web")
    print("    ↓")
    print("  [scrape]    — Scrape pages")
    print("    ↓")
    print("  [summarize] — Summarize sources")
    print("    ↓")
    print("  [compile]   — Compile final report")
    print("    ↓")
    print("  END")
    print("─" * 45)