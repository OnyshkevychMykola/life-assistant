"""Build and compile the contextual memory StateGraph."""
from langgraph.graph import StateGraph, END
from sqlalchemy.orm import Session
from app.agent.state import AgentState
from app.agent.nodes import (
    classify_intent_node,
    retrieve_node,
    synthesize_node,
    write_decision_node,
    save_episode_node,
)


def _route_after_classify(state: AgentState) -> str:
    """Route to retrieve for advice, or directly to write_decision for saving."""
    return "retrieve" if state["intent"] == "ask_for_advice" else "write_decision"


def _route_after_write_decision(state: AgentState) -> str:
    return "save_episode" if state["write_decision"] == "SAVE" else END


def build_agent(db: Session):
    """Create a compiled agent graph with the DB session bound via closures."""

    def retrieve(state: AgentState) -> dict:
        return retrieve_node(state, db)

    def save_episode(state: AgentState) -> dict:
        return save_episode_node(state, db)

    graph = StateGraph(AgentState)
    graph.add_node("classify_intent", classify_intent_node)
    graph.add_node("retrieve", retrieve)
    graph.add_node("synthesize", synthesize_node)
    graph.add_node("write_decision", write_decision_node)
    graph.add_node("save_episode", save_episode)

    graph.set_entry_point("classify_intent")

    graph.add_conditional_edges(
        "classify_intent",
        _route_after_classify,
        {"retrieve": "retrieve", "write_decision": "write_decision"},
    )
    graph.add_edge("retrieve", "synthesize")
    graph.add_edge("synthesize", "write_decision")
    graph.add_conditional_edges(
        "write_decision",
        _route_after_write_decision,
        {"save_episode": "save_episode", END: END},
    )
    graph.add_edge("save_episode", END)

    return graph.compile()
