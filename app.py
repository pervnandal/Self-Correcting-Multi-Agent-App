from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.requests import Request
from pydantic import BaseModel, Field
import uvicorn

from backend import run_workflow

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Self-Correcting Multi-Agent App")

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

template = Jinja2Templates(directory=BASE_DIR / "templates")


class RunRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=300)


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return template.TemplateResponse(
        request=request,
        name="index.html",
        context={"example": "What is agentic AI?"},
    )


@app.post("/api/run")
def run_agents(payload: RunRequest):
    topic = payload.topic.strip()
    if not topic:
        raise HTTPException(status_code=400, detail="Please enter a topic")

    try:
        return run_workflow(topic)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
