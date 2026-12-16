
from fastapi import FastAPI
from datetime import datetime

app = FastAPI(
    title="Multi-Agent Intelligence API",
    description="Backend API for the Multi-Agent Intelligence project",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "message": "Multi-Agent Intelligence API is running!",
        "status": "success",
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
                "role": "Collects and organizes information",
            },
            {
                "name": "Analysis Agent",
                "role": "Analyzes information and identifies insights",
            },
            {
                "name": "Devil's Advocate Agent",
                "role": "Challenges conclusions and checks for weaknesses",
            },
            {
                "name": "Synthesis Agent",
                "role": "Combines findings into a final report",
            },
        ]
    }
