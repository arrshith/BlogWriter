import operator
from typing import Annotated, List, TypedDict


class State(TypedDict):
    topic: str

    mode: str
    needs_research: bool
    queries: List[str]
    evidence: list
    plan: dict

    as_of: str
    recency_days: int

    #CRITICAL FOR PARALLEL MERGE
    sections: Annotated[List[tuple[int, str]], operator.add]

    merged_md: str
    final: str