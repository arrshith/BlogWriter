from core.llm import ainvoke_with_quota_retry, get_llm, is_quota_exhausted_error



def _fallback_section(payload: dict) -> str:
    topic = str(payload.get("topic", "the topic")).strip() or "the topic"
    task = payload.get("task", {}) or {}
    title = str(task.get("title", "Section")).strip() or "Section"
    bullets = task.get("bullets", []) or []

    lines = [
        f"## {title}",
        "",
        f"This section was generated in fallback mode because the model quota was exceeded while writing about {topic}.",
    ]

    if bullets:
        lines.append("")
        lines.append("Key points:")
        for bullet in bullets[:6]:
            lines.append(f"- {bullet}")

    lines.append("")
    lines.append("Update billing/rate limits and regenerate for a richer draft.")
    return "\n".join(lines)


async def worker_node(payload: dict):
    llm = get_llm()

    try:
        response = await ainvoke_with_quota_retry(
            lambda: llm.ainvoke(
                [
                    {"role": "system", "content": "Write section"},
                    {"role": "user", "content": str(payload)},
                ]
            ),
            max_attempts=2,
        )
        content = response.content
    except Exception as exc:
        if not is_quota_exhausted_error(exc):
            raise
        content = _fallback_section(payload)

    task = payload.get("task", {}) or {}
    task_id = task.get("id", 0)
    return {"sections": [(task_id, content)]}
