from pydantic import BaseModel, Field
from typing import List, Literal

class Task(BaseModel):
    id: int
    title: str
    goal: str
    bullets: List[str]
    target_words: int
    tags: List[str] = []
    requires_research: bool = False
    requires_citations: bool = False
    requires_code: bool = False


class Plan(BaseModel):
    blog_title: str
    audience: str
    tone: str
    blog_kind: Literal[
        "explainer", "tutorial", "news_roundup",
        "comparison", "system_design"
    ]
    constraints: List[str] = []
    tasks: List[Task]