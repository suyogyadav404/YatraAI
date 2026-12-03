import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from app.graph import run_langgraph_trip
from app.schemas import TripRequest, TripResponse

load_dotenv()

app = FastAPI(title="YatraAI Travel Planner", version="3.1.0")


@app.get("/api/health")
async def health_check():
    has_groq_key = bool(os.getenv("GROQ_API_KEY", "").strip())
    return {
        "status": "healthy" if has_groq_key else "degraded",
        "groq_key_configured": has_groq_key,
    }


@app.post("/api/plan", response_model=TripResponse)
async def create_plan(payload: TripRequest):
    try:
        return await run_langgraph_trip(payload)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Graph execution error: {exc}") from exc


public_dir = Path(__file__).resolve().parent / "public"
if public_dir.exists():
    app.mount("/", StaticFiles(directory=public_dir, html=True), name="public")