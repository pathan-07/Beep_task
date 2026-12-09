from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from jobfeed.feed import load, search

ROOT = Path(__file__).resolve().parent
JOBS = load(ROOT / "data" / "jobs.json")
FRONTEND = ROOT / "frontend"

app = FastAPI(title="First Shift Job Feed")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/jobs")
def get_jobs(
    city: str | None = None,
    q: str | None = None,
    fresher_only: bool = True,
):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)


app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
