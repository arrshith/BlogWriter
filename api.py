from __future__ import annotations

from datetime import date, datetime
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.graph import build_graph
from core.config import settings


app = FastAPI(
    title="BlogWriter API",
    version="1.0.0",
    description="FastAPI service for the LangGraph-based BlogWriter project.",
)

_GRAPH = None


def get_graph():
    global _GRAPH
    if _GRAPH is None:
        _GRAPH = build_graph()
    return _GRAPH


class GenerateRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")

    topic: str = Field(..., min_length=1, description="Blog topic")
    as_of: date | None = Field(default=None, description="As-of date for research context")
    recency_days: int = Field(default=7, ge=1, le=365)

    @field_validator("topic")
    @classmethod
    def validate_topic(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("topic must not be empty")
        return cleaned


class GenerateResponse(BaseModel):
    status: str
    summary: Dict[str, Any]
    state: Dict[str, Any]


def _provider_in_use() -> str:
    configured = (settings.LLM_PROVIDER or "auto").strip().lower()
    if configured in {"gemini", "groq"}:
        return configured
    if (settings.GROQ_API_KEY or "").strip():
        return "groq"
    return "gemini"


def _to_jsonable(value: Any) -> Any:
    if hasattr(value, "model_dump"):
        return _to_jsonable(value.model_dump())

    if isinstance(value, dict):
        return {str(k): _to_jsonable(v) for k, v in value.items()}

    if isinstance(value, (list, tuple, set)):
        return [_to_jsonable(v) for v in value]

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    return value


def _build_initial_state(req: GenerateRequest) -> Dict[str, Any]:
    as_of = req.as_of.isoformat() if req.as_of else date.today().isoformat()
    return {
        "topic": req.topic,
        "mode": "",
        "needs_research": False,
        "queries": [],
        "evidence": [],
        "plan": None,
        "as_of": as_of,
        "recency_days": req.recency_days,
        "sections": [],
        "merged_md": "",
        "md_with_placeholders": "",
        "image_specs": [],
        "final": "",
    }


def _summarize_state(state: Dict[str, Any]) -> Dict[str, Any]:
    plan = state.get("plan") or {}
    if hasattr(plan, "model_dump"):
        plan = plan.model_dump()

    tasks = plan.get("tasks", []) if isinstance(plan, dict) else []

    return {
        "provider": _provider_in_use(),
        "model": settings.GROQ_MODEL if _provider_in_use() == "groq" else settings.GEMINI_MODEL,
        "mode": state.get("mode"),
        "has_plan": bool(state.get("plan")),
        "task_count": len(tasks),
        "evidence_count": len(state.get("evidence") or []),
        "sections_count": len(state.get("sections") or []),
        "has_final": bool((state.get("final") or "").strip()),
    }


@app.get("/")
async def root() -> Dict[str, Any]:
    return {
        "service": "BlogWriter API",
        "status": "ok",
        "docs": "/docs",
        "provider": _provider_in_use(),
    }


@app.get("/health")
async def health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "provider": _provider_in_use(),
        "configured_provider": (settings.LLM_PROVIDER or "auto").strip().lower(),
    }


@app.post("/generate", response_model=GenerateResponse)
async def generate_blog(req: GenerateRequest) -> GenerateResponse:
    payload = _build_initial_state(req)
    graph = get_graph()

    try:
        raw_state = await graph.ainvoke(payload)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Graph execution failed",
                "error_type": type(exc).__name__,
                "error": str(exc),
            },
        ) from exc

    state = _to_jsonable(raw_state if isinstance(raw_state, dict) else {"result": raw_state})
    summary = _summarize_state(state)

    return GenerateResponse(status="success", summary=summary, state=state)

