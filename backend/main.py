import os
import sys
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# Allow importing sandbox/runner.py from parent directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.database import get_problem, init_db, list_problems
from backend.judge import evaluate_with_llm
from sandbox.runner import run_submission

app = FastAPI(title="Local LLM Code Judge")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SubmissionRequest(BaseModel):
    problem_id: int
    language: str
    code: str


@app.on_event("startup")
def startup_event() -> None:
    init_db()


@app.get("/api/problems")
def api_list_problems():
    return list_problems()


@app.get("/api/problems/{problem_id}")
def api_get_problem(problem_id: int):
    problem = get_problem(problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    # Hide reference optimal solution & raw test cases from the frontend
    return {
        "id": problem["id"],
        "slug": problem["slug"],
        "title": problem["title"],
        "difficulty": problem["difficulty"],
        "description": problem["description"],
        "constraints": problem["constraints"],
        "expected_time_complexity": problem["expected_time_complexity"],
        "expected_space_complexity": problem["expected_space_complexity"],
    }


@app.post("/api/submit")
async def api_submit(req: SubmissionRequest):
    problem = get_problem(req.problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")

    sandbox_result = run_submission(req.language, req.code, problem["test_cases"])
    llm_result = await evaluate_with_llm(problem, req.language, req.code, sandbox_result)

    return {
        "sandbox": sandbox_result,
        "llm_analysis": llm_result,
    }


frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
if os.path.isdir(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
