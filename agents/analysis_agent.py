
def analyze_research(question: str, results: list) -> dict:
    """Analyze research results and summarize their basic characteristics."""

    if not question.strip():
        return {
            "status": "error",
            "message": "Please provide a research question.",
        }

    if not results:
        return {
            "status": "completed",
            "question": question,
            "number_of_sources": 0,
            "key_insights": [],
            "limitations": [
                "No research results were available to analyze."
            ],
        }

    snippets = [
        item.get("snippet", "").strip()
        for item in results
        if item.get("snippet", "").strip()
    ]

    words = " ".join(snippets).split()
    word_count = len(words)

    return {
        "status": "completed",
        "question": question,
        "number_of_sources": len(results),
        "key_insights": [
            {
                "type": "research_overview",
                "finding": (
                    f"Collected {len(results)} research results "
                    f"containing {word_count} words of descriptive text."
                ),
            }
        ],
        "limitations": [
            "This version counts and summarizes result availability; "
            "it does not yet perform deep semantic reasoning.",
            "Source credibility and factual accuracy have not been verified.",
        ],
    }
