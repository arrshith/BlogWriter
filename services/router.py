from core.llm import ainvoke_with_quota_retry, get_llm, is_quota_exhausted_error
from schemas.research import RouterDecision

ROUTER_PROMPT = "Decide research requirement."


async def router_node(state: dict):
    topic = str(state.get("topic", "")).strip()
    if not topic:
        raise ValueError("Missing required 'topic' in graph state")

    llm = get_llm()
    decider = llm.with_structured_output(RouterDecision)

    try:
        decision = await ainvoke_with_quota_retry(
            lambda: decider.ainvoke(
                [
                    {"role": "system", "content": ROUTER_PROMPT},
                    {"role": "user", "content": f"Topic: {topic}"},
                ]
            ),
            max_attempts=2,
        )
    except Exception as exc:
        if not is_quota_exhausted_error(exc):
            raise

        return {
            "topic": topic,
            "as_of": state.get("as_of"),
            "needs_research": False,
            "mode": "closed_book",
            "queries": [],
            "recency_days": 45,
            "router_warning": "Gemini quota exceeded; proceeding in closed-book mode.",
        }

    return {
        "topic": topic,
        "as_of": state.get("as_of"),
        "needs_research": decision.needs_research,
        "mode": decision.mode,
        "queries": decision.queries,
        "recency_days": 7 if decision.mode == "open_book" else 45,
    }


def route_next(state: dict):
    return "research" if state.get("needs_research", False) else "orchestrator"
