"""Serve the local browser page and JSON endpoints."""
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, StringConstraints

from .model import issue_text, route, train
from .store import create_issue, initialize, recent_issues


class Issue(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
    description: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=3000)]
    priority: Literal["Low", "Normal", "High"] = "Normal"


def make_app(db_path):
    @asynccontextmanager
    async def lifespan(app):
        initialize(db_path)
        app.state.pipeline = train()
        yield

    app = FastAPI(title="IssuePilot", lifespan=lifespan)

    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(Path(__file__).with_name("index.html"))

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/api/issues", status_code=201)
    def submit(issue: Issue):
        text = issue_text(issue.title, issue.description)
        return create_issue(
            db_path, issue.title, issue.description, issue.priority,
            lambda history: route(app.state.pipeline, text, history),
        )

    @app.get("/api/issues")
    def history():
        return recent_issues(db_path)

    return app


app = make_app(os.environ.get("ISSUEPILOT_DB", "issuepilot.sqlite3"))
