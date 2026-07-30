from typing import TypedDict


class AgentState(TypedDict):
    user_input: str
    intent: str              # "ask_for_advice" | "save_situation"
    retrieved: list[dict]    # similar situations found in memory
    synthesis: str           # LLM-generated answer
    write_decision: str      # "SAVE" | "SKIP"
    new_episode: dict | None # structured data to persist
    final_answer: str
