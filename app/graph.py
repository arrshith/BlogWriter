from langgraph.graph import END, START, StateGraph

from app.state import State
from reducer.reducer_graph import reducer_graph
from services.fanout import fanout
from services.orchestrator import orchestrator_node
from services.research import research_node
from services.router import route_next, router_node
from services.worker import worker_node


def build_graph():
    g = StateGraph(State)

    g.add_node("router", router_node)
    g.add_node("research", research_node)
    g.add_node("orchestrator", orchestrator_node)
    g.add_node("worker", worker_node)
    g.add_node("reducer", reducer_graph())

    g.add_edge(START, "router")

    g.add_conditional_edges(
        "router",
        route_next,
        {"research": "research", "orchestrator": "orchestrator"},
    )

    g.add_edge("research", "orchestrator")

    # Parallel fanout across planned tasks.
    g.add_conditional_edges(
        "orchestrator",
        fanout,
        ["worker"],
    )

    # workers -> reducer
    g.add_edge("worker", "reducer")

    g.add_edge("reducer", END)

    return g.compile()
