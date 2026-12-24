import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph
from litellm import completion


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
load_dotenv(ROOT / ".env")
MODEL = os.getenv("LLM_MODEL")
LOG = HERE / "evidence" / "messages.jsonl"
VENUES = json.loads((HERE / "data" / "venues.json").read_text(encoding="utf-8"))["venues"]
CATERERS = json.loads((HERE / "data" / "caterers.json").read_text(encoding="utf-8"))["caterers"]


class State(TypedDict, total=False):
    headcount: int
    budget: int
    constraint: str
    venue: dict
    catering: dict
    next: str
    relaxed: bool
    messages: list[dict]


def log_message(sender: str, receiver: str, performative: str, content: dict,
                conversation_id: str = "dinner-001") -> None:
    message = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sender": sender,
        "receiver": receiver,
        "performative": performative,
        "content": content,
        "conversation_id": conversation_id,
    }
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(message) + "\n")


def llm(system: str, user: str) -> str:
    response = completion(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0,
        max_tokens=250,
        tool_choice="none",
    )
    return response.choices[0].message.content.strip()


def orchestrator(state: State) -> dict:
    if state.get("venue") is None:
        return {"next": "venue"}
    if state.get("catering") is None:
        return {"next": "catering"}
    return {"next": "finish"}


def venue_agent(state: State) -> dict:
    budget = state["budget"]
    headcount = state["headcount"]
    fits = [
        venue for venue in VENUES
        if venue["capacity"] >= headcount
        and venue["cost_ghs"] <= budget * 0.7
    ]
    log_message(
        "orchestrator",
        "venue_agent",
        "request",
        {"headcount": headcount, "budget": budget, "constraint": state.get("constraint", "")},
    )
    if not fits:
        log_message(
            "venue_agent",
            "orchestrator",
            "refuse",
            {"reason": "No venue fits the capacity and budget."},
        )
        return {"venue": None, "next": "relax"}

    venue = max(fits, key=lambda item: item["capacity"] - headcount)
    reason = llm(
        "Choose the best venue from the supplied list. Return only the venue ID.",
        json.dumps({"headcount": headcount, "budget": budget, "venues": fits}),
    )
    venue = next((item for item in fits if item["id"] == reason), venue)
    log_message(
        "venue_agent",
        "orchestrator",
        "propose",
        {"venue": venue, "reason": "Fits capacity and leaves budget for catering."},
    )
    log_message(
        "venue_agent",
        "catering_agent",
        "inform",
        {
            "venue": venue,
            "headcount": headcount,
            "remaining_budget": budget - venue["cost_ghs"],
            "constraints": venue["constraints"],
        },
    )
    return {"venue": venue, "next": "catering"}


def catering_agent(state: State) -> dict:
    venue = state["venue"]
    remaining = state["budget"] - venue["cost_ghs"]
    headcount = state["headcount"]
    fits = [
        caterer for caterer in CATERERS
        if caterer["min_guests"] <= headcount
        and caterer["price_per_head_ghs"] * headcount <= remaining
    ]
    log_message(
        "orchestrator",
        "catering_agent",
        "request",
        {"venue": venue, "headcount": headcount, "remaining_budget": remaining},
    )
    if not fits:
        log_message(
            "catering_agent",
            "orchestrator",
            "refuse",
            {"reason": "No catering package fits the remaining budget."},
        )
        return {"catering": None, "next": "finish"}

    caterer = min(fits, key=lambda item: item["price_per_head_ghs"])
    proposal = {
        "caterer": caterer,
        "package": "standard",
        "total_ghs": caterer["price_per_head_ghs"] * headcount,
    }
    log_message(
        "catering_agent",
        "orchestrator",
        "propose",
        proposal,
    )
    return {"catering": proposal, "next": "finish"}


def relax(state: State) -> dict:
    log_message(
        "orchestrator",
        "venue_agent",
        "request",
        {"action": "re-plan", "new_budget": round(state["budget"] * 1.1), "constraint": "budget relaxed by 10%"},
    )
    if state.get("relaxed"):
        return {"next": "finish"}
    return {"budget": round(state["budget"] * 1.1), "relaxed": True, "next": "venue"}


def route(state: State) -> str:
    return state["next"]


def build_graph():
    graph = StateGraph(State)
    graph.add_node("orchestrator", orchestrator)
    graph.add_node("venue", venue_agent)
    graph.add_node("catering", catering_agent)
    graph.add_node("relax", relax)
    graph.add_edge(START, "orchestrator")
    graph.add_conditional_edges(
        "orchestrator",
        route,
        {"venue": "venue", "catering": "catering", "finish": END},
    )
    graph.add_conditional_edges(
        "venue",
        route,
        {"catering": "catering", "relax": "relax"},
    )
    graph.add_conditional_edges(
        "relax",
        route,
        {"venue": "venue", "finish": END},
    )
    graph.add_edge("catering", "orchestrator")
    return graph.compile()


def run(headcount: int = 80, budget: int = 20000) -> dict:
    LOG.unlink(missing_ok=True)
    result = build_graph().invoke(
        {"headcount": headcount, "budget": budget, "relaxed": False}
    )
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, default=str))
