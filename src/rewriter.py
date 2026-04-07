# src/rewriter.py
# Generates multiple search queries from the research topic.

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.state import ResearchState


def rewrite_queries(state: ResearchState, config: dict) -> ResearchState:
    """
    Node: Query Rewriter
    Takes the research topic and generates multiple
    optimized search queries to maximize web coverage.
    """
    topic = state["topic"]
    num_queries = config["rewriter"]["num_queries"]

    print(f"\n🔍 Generating {num_queries} search queries for: '{topic}'")

    llm = ChatOpenAI(
        model=config["llm"]["model"],
        temperature=0.2
    )

    prompt = ChatPromptTemplate.from_template(
        "You are a research assistant helping to find information on a topic.\n\n"
        "Generate exactly {num_queries} distinct and specific search queries "
        "to comprehensively research the following topic.\n\n"
        "Each query should approach the topic from a different angle "
        "to maximize coverage of relevant information.\n\n"
        "Topic: {topic}\n\n"
        "Return ONLY a numbered list of search queries, one per line. "
        "No explanations, no extra text."
    )

    chain = prompt | llm | StrOutputParser()
    result = chain.invoke({
        "topic": topic,
        "num_queries": num_queries
    })

    # Parse numbered list into clean query strings
    lines = [
        line.strip().lstrip("0123456789.-) ").strip()
        for line in result.strip().split("\n")
        if line.strip()
    ]
    queries = [q for q in lines if q][:num_queries]

    for i, q in enumerate(queries):
        print(f"   Query {i+1}: {q}")

    return {**state, "search_queries": queries}