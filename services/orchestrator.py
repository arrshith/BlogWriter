from core.llm import ainvoke_with_quota_retry, get_llm, is_quota_exhausted_error
from schemas.plan import Plan, Task



def _fallback_plan(topic: str, mode: str) -> Plan:
    title = topic.strip() or "Untitled Blog"
    return Plan(
        blog_title=title,
        audience="General technical readers",
        tone="clear and practical",
        blog_kind="explainer",
        constraints=[
            "Fallback plan generated because model quota was exceeded.",
            f"Preferred mode was: {mode}.",
        ],
        tasks=[
            Task(
                id=1,
                title="Introduction",
                goal=f"Introduce {title} and why it matters.",
                bullets=[
                    "Define the topic in simple terms.",
                    "Set context and practical relevance.",
                ],
                target_words=220,
                tags=["intro"],
            ),
            Task(
                id=2,
                title="Core Concepts",
                goal="Explain the main ideas with examples.",
                bullets=[
                    "Break down key components.",
                    "Use one practical example.",
                ],
                target_words=520,
                tags=["concepts"],
            ),
            Task(
                id=3,
                title="Summary and Next Steps",
                goal="Wrap up with actions the reader can take.",
                bullets=[
                    "Summarize core takeaways.",
                    "Provide a simple action checklist.",
                ],
                target_words=180,
                tags=["conclusion"],
            ),
        ],
    )


async def orchestrator_node(state: dict):
    topic = str(state.get("topic", "")).strip()
    if not topic:
        raise ValueError("Missing required 'topic' in graph state before orchestration")

    mode = str(state.get("mode", "closed_book"))

    llm = get_llm()
    planner = llm.with_structured_output(Plan)

    try:
        plan = await ainvoke_with_quota_retry(
            lambda: planner.ainvoke(
                [
                    {
                        "role": "user",
                        "content": f"Topic: {topic}, Mode: {mode}",
                    }
                ]
            ),
            max_attempts=2,
        )
    except Exception as exc:
        if not is_quota_exhausted_error(exc):
            raise
        plan = _fallback_plan(topic, mode)

    return {
        "topic": topic,
        "mode": mode,
        "evidence": state.get("evidence", []),
        "plan": plan,
    }
