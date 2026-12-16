from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from agents.research_agent import research_topic
from agents.analysis_agent import analyze_research
from agents.devils_advocate_agent import challenge_findings


app = FastAPI(
    title="Multi-Agent Intelligence API",
    description=(
        "API for research, analysis, critical review, "
        "and intelligence reporting."
    ),
    version="1.0.0",
)

# Allow the local React/Vite frontend to access this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Multi-Agent Intelligence API is running!",
        "status": "success",
        "version": "1.0.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/agents")
def list_agents():
    return {
        "agents": [
            {
                "name": "Research Agent",
                "endpoint": "/research",
                "role": "Collects web information and source links",
                "status": "implemented",
            },
            {
                "name": "Analysis Agent",
                "endpoint": "/analyze",
                "role": "Examines research results and identifies patterns",
                "status": "implemented",
            },
            {
                "name": "Devil's Advocate Agent",
                "endpoint": "/challenge",
                "role": "Flags potential weaknesses and evidence gaps",
                "status": "implemented",
            },
            {
                "name": "Synthesis Agent",
                "endpoint": "/report",
                "role": "Combines findings into a structured report",
                "status": "basic_combination",
            },
        ]
    }


def get_research(question: str) -> dict:
    """Run web research and handle unsuccessful responses."""

    if not question or not question.strip():
        raise HTTPException(
            status_code=400,
            detail="Please provide a research question.",
        )

    try:
        result = research_topic(question.strip())
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Research Agent error: {str(exc)}",
        ) from exc

    if not isinstance(result, dict):
        raise HTTPException(
            status_code=502,
            detail="Research Agent returned an unexpected response.",
        )

    if result.get("status") != "success":
        raise HTTPException(
            status_code=502,
            detail={
                "message": "The Research Agent could not complete the search.",
                "research_result": result,
            },
        )

    return result


@app.get("/research")
def run_research(question: str):
    """Collect web research results for a question."""
    return get_research(question)


@app.get("/analyze")
def run_analysis(question: str):
    """Run research and analyze its results."""

    clean_question = question.strip()
    research = get_research(clean_question)

    try:
        analysis = analyze_research(
            clean_question,
            research.get("results", []),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis Agent error: {str(exc)}",
        ) from exc

    return {
        "status": "success",
        "question": clean_question,
        "research": research,
        "analysis": analysis,
    }


@app.get("/challenge")
def run_challenge(question: str):
    """Run research and critically review its evidence."""

    clean_question = question.strip()
    research = get_research(clean_question)

    try:
        challenges = challenge_findings(
            clean_question,
            research.get("results", []),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Devil's Advocate Agent error: {str(exc)}",
        ) from exc

    return {
        "status": "success",
        "question": clean_question,
        "research": research,
        "critical_review": challenges,
    }


@app.get("/report")
def generate_report(question: str):
    """Combine research, analysis, and critical review."""

    clean_question = question.strip()
    research = get_research(clean_question)
    results = research.get("results", [])

    try:
        analysis = analyze_research(clean_question, results)
        challenges = challenge_findings(clean_question, results)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not complete the report: {str(exc)}",
        ) from exc

    return {
        "status": "success",
        "question": clean_question,
        "generated_at": datetime.now().isoformat(),
        "research": research,
        "analysis": analysis,
        "critical_review": challenges,
        "conclusion": (
            "This is a preliminary intelligence report. "
            "Verify important claims against the original sources."
        ),
    }
