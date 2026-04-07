# agent.py
# Main entry point for the LangGraph Research Agent.
# Usage: python agent.py "your research topic here"

import os
import sys
import yaml
import logging
from dotenv import load_dotenv
from src.graph import build_graph, visualize_graph
from src.state import ResearchState

# ── Setup ──────────────────────────────────────────────────────────
load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")
logging.basicConfig(level=logging.ERROR)


def load_config(path: str = "config.yaml") -> dict:
    with open(path, "r") as f:
        return yaml.safe_load(f)


def run_research(topic: str, config: dict) -> ResearchState:
    """Run the full research agent on a given topic."""

    print("\n" + "=" * 55)
    print("🤖 LangGraph Research Agent")
    print("=" * 55)
    print(f"📌 Topic: {topic}")

    # Build and visualize the graph
    app = build_graph(config)
    visualize_graph(app)

    # Initialize state
    initial_state = ResearchState(
        topic=topic,
        search_queries=[],
        search_results=[],
        scraped_sources=[],
        summaries=[],
        final_report=None,
        report_path=None,
        error=None
    )

    # Run the graph
    print("\n🚀 Starting research pipeline...\n")
    final_state = app.invoke(initial_state)

    # Print results
    print("\n" + "=" * 55)
    print("✅ Research Complete!")
    print("=" * 55)
    print(f"🔍 Queries generated:  {len(final_state['search_queries'])}")
    print(f"🌐 Pages found:        {len(final_state['search_results'])}")
    print(f"📄 Pages scraped:      {len(final_state['scraped_sources'])}")
    print(f"📝 Sources summarized: {len(final_state['summaries'])}")

    if final_state.get("report_path"):
        print(f"💾 Report saved to:    {final_state['report_path']}")

    print("\n" + "=" * 55)
    print("📊 FINAL REPORT")
    print("=" * 55)
    print(final_state.get("final_report", "No report generated."))

    return final_state


def main():
    config = load_config()

    # Get topic from command line or prompt
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        print("\n🤖 LangGraph Research Agent")
        print("─" * 40)
        topic = input("Enter research topic: ").strip()
        if not topic:
            print("❌ No topic provided. Exiting.")
            sys.exit(1)

    run_research(topic, config)


if __name__ == "__main__":
    main()