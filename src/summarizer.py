# src/summarizer.py
# Summarizes each scraped source and compiles the final report.

import os
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.state import ResearchState, SummarizedSource


def summarize_sources(state: ResearchState, config: dict) -> ResearchState:
    """
    Node: Source Summarizer
    Takes each scraped page and generates a concise
    summary focused on the research topic.
    """
    topic = state["topic"]
    scraped_sources = state["scraped_sources"]
    max_length = config["summarizer"]["max_summary_length"]
    summaries = []

    print(f"\n📝 Summarizing {len(scraped_sources)} sources...")

    llm = ChatOpenAI(
        model=config["llm"]["model"],
        temperature=0
    )

    prompt = ChatPromptTemplate.from_template(
        "You are a research assistant summarizing web content.\n\n"
        "Summarize the following content in relation to the research topic.\n"
        "Focus only on information relevant to the topic.\n"
        "Keep the summary under {max_length} words.\n"
        "If the content is not relevant to the topic, "
        "respond with 'NOT RELEVANT'.\n\n"
        "Research Topic: {topic}\n\n"
        "Content:\n{content}\n\n"
        "Summary:"
    )

    chain = prompt | llm | StrOutputParser()

    for source in scraped_sources:
        try:
            summary = chain.invoke({
                "topic": topic,
                "content": source["content"][:3000],
                "max_length": max_length
            })

            if "NOT RELEVANT" not in summary.upper():
                summaries.append(SummarizedSource(
                    url=source["url"],
                    title=source["title"],
                    summary=summary.strip()
                ))
                print(f"   ✅ Summarized: {source['title'][:50]}...")
            else:
                print(f"   ⏭️  Skipped (not relevant): "
                      f"{source['title'][:50]}...")

        except Exception as e:
            print(f"   ⚠️  Could not summarize "
                  f"{source['title'][:50]}: {e}")

    print(f"   ✅ {len(summaries)} relevant summaries generated.")
    return {**state, "summaries": summaries}


def compile_report(state: ResearchState, config: dict) -> ResearchState:
    """
    Node: Report Compiler
    Takes all summaries and compiles a comprehensive
    research report with citations.
    """
    topic = state["topic"]
    summaries = state["summaries"]
    max_length = config["summarizer"]["final_report_length"]

    print(f"\n📊 Compiling final research report...")

    if not summaries:
        return {
            **state,
            "final_report": "No relevant sources found.",
            "report_path": None
        }

    # Build context from summaries
    context = ""
    for i, s in enumerate(summaries):
        context += f"\nSource {i+1}: {s['title']}\n"
        context += f"URL: {s['url']}\n"
        context += f"Summary: {s['summary']}\n"
        context += "-" * 40 + "\n"

    llm = ChatOpenAI(
        model=config["llm"]["model"],
        temperature=0,
        max_tokens=config["llm"]["max_tokens"]
    )

    prompt = ChatPromptTemplate.from_template(
        "You are an expert research analyst.\n\n"
        "Using the following source summaries, write a comprehensive "
        "research report on the given topic.\n\n"
        "Requirements:\n"
        "- Write in clear, professional prose\n"
        "- Organize with sections and headings\n"
        "- Include key findings and insights\n"
        "- Cite sources inline as [Source N]\n"
        "- End with a conclusion\n"
        "- Keep under {max_length} words\n\n"
        "Topic: {topic}\n\n"
        "Sources:\n{context}\n\n"
        "Research Report:"
    )

    chain = prompt | llm | StrOutputParser()
    report = chain.invoke({
        "topic": topic,
        "context": context,
        "max_length": max_length
    })

    # Add header and citations footer
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    full_report = f"# Research Report: {topic}\n"
    full_report += f"*Generated: {timestamp}*\n\n"
    full_report += "---\n\n"
    full_report += report.strip()
    full_report += "\n\n---\n\n## Sources\n"
    for i, s in enumerate(summaries):
        full_report += f"{i+1}. [{s['title']}]({s['url']})\n"

    # Save report to file
    report_path = None
    if config["output"]["save_report"]:
        os.makedirs(config["output"]["dir"], exist_ok=True)
        filename = topic.lower().replace(" ", "_")[:40]
        timestamp_file = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = os.path.join(
            config["output"]["dir"],
            f"{filename}_{timestamp_file}.md"
        )
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(full_report)
        print(f"   💾 Report saved to: {report_path}")

    print(f"   ✅ Research report compiled successfully.")
    return {
        **state,
        "final_report": full_report,
        "report_path": report_path
    }