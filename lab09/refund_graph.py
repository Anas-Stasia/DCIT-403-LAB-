import csv
import json
import random
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


HERE = Path(__file__).resolve().parent
ORDERS = HERE / "data" / "orders.csv"
EVIDENCE = HERE / "evidence"
MANUAL_REFUNDS = EVIDENCE / "manual_refunds.csv"


class State(TypedDict, total=False):
    order_id: str
    reason: str
    order: dict
    amount: float
    decision: str
    status: str
    message: str
    attempts: int
    trace: list[str]


def load_orders() -> list[dict]:
    with ORDERS.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def find_order(state: State) -> dict:
    trace = state.get("trace", [])
    order = next(
        (row for row in load_orders() if row["order_id"] == state["order_id"]),
        None,
    )
    trace.append(f"find_order: {'found' if order else 'not found'}")
    if order is None:
        return {"status": "stop", "message": "Order not found.", "trace": trace}
    return {"order": order, "trace": trace}


def check_policy(state: State) -> dict:
    trace = state.get("trace", [])
    order = state.get("order")
    if not order:
        return {"status": "stop", "trace": trace}
    if order["refunded"].lower() == "yes":
        trace.append("check_policy: already refunded")
        return {"status": "stop", "message": "This order was already refunded.", "trace": trace}
    order_date = datetime.strptime(order["order_date"], "%Y-%m-%d").date()
    if date.today() - order_date > timedelta(days=14):
        trace.append("check_policy: outside 14-day window")
        return {"status": "stop", "message": "The refund window has passed.", "trace": trace}
    trace.append("check_policy: eligible")
    return {"status": "eligible", "trace": trace}


def compute_amount(state: State) -> dict:
    order = state["order"]
    amount = float(order["item_price_ghs"]) + float(order["delivery_ghs"])
    state["trace"].append(f"compute_amount: GHS {amount:.2f}")
    return {"amount": amount, "trace": state["trace"]}


def approval(state: State) -> dict:
    decision = interrupt({
        "order_id": state["order_id"],
        "amount": state["amount"],
        "question": "Approve this refund? (approve/reject)",
    })
    state["trace"].append(f"approval: {decision}")
    return {"decision": decision, "trace": state["trace"]}


def pay(order_id: str, amount: float, force_failure: bool = False) -> dict:
    if force_failure:
        return {"status": "timeout", "message": "Mobile money timed out."}
    if random.random() < 0.4:
        return {"status": "timeout", "message": "Mobile money timed out."}
    return {"status": "ok", "message": f"Refund of GHS {amount:.2f} paid."}


def payment(state: State) -> dict:
    trace = state.get("trace", [])
    for attempt in range(1, 4):
        result = pay(
            state["order_id"],
            state["amount"],
            state.get("force_failure", False) and attempt < 3,
        )
        trace.append(f"payment attempt {attempt}: {result['status']}")
        if result["status"] == "ok":
            return {"status": "paid", "message": result["message"], "attempts": attempt, "trace": trace}
        if attempt < 3:
            time.sleep(2 ** (attempt - 1))
    return {"status": "fallback", "message": "Payment failed after 3 attempts.", "attempts": 3, "trace": trace}


def fallback(state: State) -> dict:
    reference = f"MR-{state['order_id']}"
    row = {
        "reference": reference,
        "order_id": state["order_id"],
        "amount": state["amount"],
        "status": "manual",
    }
    MANUAL_REFUNDS.parent.mkdir(parents=True, exist_ok=True)
    write_header = not MANUAL_REFUNDS.exists()
    with MANUAL_REFUNDS.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=row.keys())
        if write_header:
            writer.writeheader()
        writer.writerow(row)
    state["trace"].append(f"fallback: manual refund {reference}")
    return {
        "status": "manual",
        "message": f"Refund will be processed manually. Reference: {reference}.",
        "trace": state["trace"],
    }


def route_policy(state: State) -> str:
    return "stop" if state.get("status") == "stop" else "compute"


def route_approval(state: State) -> str:
    return "payment" if state.get("decision") == "approve" else "reject"


def reject(state: State) -> dict:
    state["trace"].append("approval rejected")
    return {"status": "rejected", "message": "The manager rejected the refund.", "trace": state["trace"]}


def build_graph():
    graph = StateGraph(State)
    graph.add_node("find_order", find_order)
    graph.add_node("check_policy", check_policy)
    graph.add_node("compute", compute_amount)
    graph.add_node("approval", approval)
    graph.add_node("payment", payment)
    graph.add_node("fallback", fallback)
    graph.add_node("reject", reject)
    graph.add_node("stop", lambda state: state)
    graph.add_edge(START, "find_order")
    graph.add_conditional_edges(
        "find_order",
        route_policy,
        {"compute": "check_policy", "stop": "stop"},
    )
    graph.add_conditional_edges(
        "check_policy",
        route_policy,
        {"compute": "compute", "stop": "stop"},
    )
    graph.add_conditional_edges(
        "compute",
        lambda state: "approval" if state["amount"] > 300 else "payment",
        {"approval": "approval", "payment": "payment"},
    )
    graph.add_conditional_edges(
        "approval",
        route_approval,
        {"payment": "payment", "reject": "reject"},
    )
    graph.add_conditional_edges(
        "payment",
        lambda state: "fallback" if state["status"] == "fallback" else "done",
        {"fallback": "fallback", "done": END},
    )
    graph.add_edge("fallback", END)
    graph.add_edge("reject", END)
    graph.add_edge("stop", END)
    return graph.compile(checkpointer=InMemorySaver())


def run(order_id: str, force_failure: bool = False) -> dict:
    app = build_graph()
    config = {"configurable": {"thread_id": f"refund-{order_id}-{force_failure}"}}
    result = app.invoke(
        {"order_id": order_id, "reason": "customer request", "force_failure": force_failure, "trace": []},
        config,
    )
    if "__interrupt__" in result:
        return {"paused": True, "interrupt": result["__interrupt__"], "app": app, "config": config}
    return result


def resume(run_result: dict, decision: str) -> dict:
    return run_result["app"].invoke(Command(resume=decision), run_result["config"])


if __name__ == "__main__":
    print(json.dumps(run("KM1001"), indent=2, default=str))
