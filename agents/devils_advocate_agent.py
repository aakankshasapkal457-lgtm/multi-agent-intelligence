
def challenge_findings(question: str, results: list) -> dict:
    """Identify research limitations and questions that need verification."""

    question = question.strip()

    if not question:
        return {
            "status": "error",
            "message": "Please provide a research question.",
        }

    if not results:
        return {
            "status": "completed",
            "question": question,
            "sources_reviewed": 0,
            "challenges": [
                {
                    "issue": "Insufficient evidence",
                    "explanation": (
                        "No research results were available to support "
                        "or challenge a conclusion."
                    ),
                    "recommendation": (
                        "Gather relevant sources before drawing conclusions."
                    ),
                }
            ],
        }

    challenges = []
    domains = set()
    missing_content = 0

    for result in results:
        url = result.get("url", "")
        content = result.get("content", "")
        snippet = result.get("snippet", "")

        if url:
            domain = url.split("/")[2] if "://" in url else ""
            if domain:
                domains.add(domain)

        if not content and not snippet:
            missing_content += 1

    if len(domains) < 3:
        challenges.append({
            "issue": "Limited source diversity",
            "explanation": (
                f"Only {len(domains)} distinct source domains were found. "
                "The results may not represent different perspectives."
            ),
            "recommendation": (
                "Search for independent sources and opposing viewpoints."
            ),
        })

    if missing_content:
        challenges.append({
            "issue": "Incomplete source content",
            "explanation": (
                f"{missing_content} result(s) contain no usable page text "
                "or search snippet."
            ),
            "recommendation": (
                "Open the original pages and verify their relevant content."
            ),
        })

    challenges.append({
        "issue": "Claims require verification",
        "explanation": (
            "This basic agent does not independently verify facts, "
            "publication dates, study quality, or causal claims."
        ),
        "recommendation": (
            "Check important claims against primary sources and "
            "look for contradictory evidence."
        ),
    })

    return {
        "status": "completed",
        "question": question,
        "sources_reviewed": len(results),
        "distinct_domains": len(domains),
        "challenges": challenges,
        "note": (
            "These are automated checks for potential weaknesses, "
            "not proof that a claim is false."
        ),
    }
