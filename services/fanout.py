from langgraph.types import Send


def fanout(state: dict):
    plan = state.get("plan")
    if plan is None:
        return []

    tasks = getattr(plan, "tasks", None)
    if tasks is None and isinstance(plan, dict):
        tasks = plan.get("tasks", [])
    tasks = tasks or []

    evidence = []
    for item in state.get("evidence", []):
        evidence.append(item.model_dump() if hasattr(item, "model_dump") else item)

    topic = state.get("topic", "")
    mode = state.get("mode", "closed_book")
    plan_payload = plan.model_dump() if hasattr(plan, "model_dump") else plan

    sends = []
    for task in tasks:
        task_payload = task.model_dump() if hasattr(task, "model_dump") else task
        sends.append(
            Send(
                "worker",
                {
                    "task": task_payload,
                    "topic": topic,
                    "mode": mode,
                    "plan": plan_payload,
                    "evidence": evidence,
                },
            )
        )

    return sends
