from langgraph.graph import END, START, StateGraph

from app.state import State


def merge_content(state: dict):
    sections = sorted(state.get("sections", []), key=lambda x: x[0])
    content = "\n\n".join([s[1] for s in sections])
    return {
        "merged_md": content,
        "final": content,
        "plan": state.get("plan"),
        "evidence": state.get("evidence", []),
        "topic": state.get("topic", ""),
        "mode": state.get("mode", "closed_book"),
        "sections": sections,
    }


def reducer_graph():
    g = StateGraph(State)

    g.add_node("merge", merge_content)

    g.add_edge(START, "merge")
    g.add_edge("merge", END)

    return g.compile()
