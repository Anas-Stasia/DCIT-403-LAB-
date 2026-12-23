import os
import re
import time
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph
from litellm import completion


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
load_dotenv(ROOT / ".env")
MODEL = os.getenv("LLM_MODEL")
SKILL_DIR = HERE / "skills" / "complaint-reply"
USE_SKILL = True


class State(TypedDict, total=False):
    complaint: str
    category: str
    sentiment: str
    team: str
    next_steps: str
    reply: str
    verdict: str
    reason: str
    revisions: int


def llm(system: str, user: str, max_tokens: int = 600) -> str:
    if not MODEL:
        raise RuntimeError("LLM_MODEL is not set. Add it to .env.")
    response = completion(
        model=MODEL,
        temperature=0,
        max_tokens=max_tokens,
        tool_choice="none",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    return response.choices[0].message.content.strip()


def classify(state: State) -> dict:
    result = llm(
        "Classify the complaint into exactly one label: billing, network, "
        "account, or other. Return only the label.",
        state["complaint"],
    )
    label = result.lower().strip()
    if label not in {"billing", "network", "account", "other"}:
        label = "other"
    return {"category": label}


def sentiment(state: State) -> dict:
    result = llm(
        "Classify the complaint sentiment into exactly one label: positive, "
        "neutral, negative, or angry. Return only the label.",
        state["complaint"],
    )
    label = result.lower().strip()
    if label not in {"positive", "neutral", "negative", "angry"}:
        label = "neutral"
    return {"sentiment": label}


def billing(state: State) -> dict:
    return {"team": "Billing", "next_steps": "Review the charge and bill history."}


def network(state: State) -> dict:
    return {"team": "Network", "next_steps": "Check the area outage and service status."}


def account(state: State) -> dict:
    return {"team": "Account", "next_steps": "Verify the account and requested changes."}


def other(state: State) -> dict:
    return {"team": "Customer Care", "next_steps": "Review the complaint and route it manually."}


def draft(state: State, use_skill: bool = USE_SKILL) -> dict:
    complaint = state["complaint"]
    category = state.get("category", "other")
    sentiment_value = state.get("sentiment", "neutral")
    team = state.get("team", "Customer Care")
    next_steps = state.get("next_steps", "Review the complaint.")

    if use_skill:
        skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        policy = (SKILL_DIR / "references" / "policy.md").read_text(encoding="utf-8")
        example = (SKILL_DIR / "examples" / "good_reply.md").read_text(encoding="utf-8")
        system = (
            "Follow the reusable complaint-reply skill, policy and example below.\n\n"
            f"{skill}\n\nPOLICY\n{policy}\n\nGOOD EXAMPLE\n{example}"
        )
    else:
        system = (
            "Draft a polite, plain-English reply to a customer complaint. "
            "Do not promise anything beyond the policy."
        )

    user = (
        f"Complaint: {complaint}\nCategory: {category}\n"
        f"Sentiment: {sentiment_value}\nTeam: {team}\n"
        f"Next step: {next_steps}"
    )
    reply = llm(system, user)
    return {"reply": reply, "revisions": state.get("revisions", 0)}


def check(state: State) -> dict:
    result = llm(
        "Check the customer reply against this rubric. Return exactly one line "
        "starting PASS or FAIL, followed by a short reason. PASS only if the "
        "reply includes an apology, a ticket number in NL-YYYY-NNNN format, "
        "and a concrete next step with a timeframe.",
        state["reply"],
    )
    verdict = "PASS" if result.upper().startswith("PASS") else "FAIL"
    return {"verdict": verdict, "reason": result}


def revise(state: State) -> dict:
    result = llm(
        "Revise the customer reply to fix the stated failure. Keep it polite "
        "and plain, include an apology, a ticket number NL-YYYY-NNNN, and a "
        "concrete next step with a timeframe. Do not promise beyond policy.",
        f"Previous reply:\n{state['reply']}\nFailure:\n{state['reason']}",
    )
    return {"reply": result, "revisions": state.get("revisions", 0) + 1}


def build_graph():
    graph = StateGraph(State)
    graph.add_node("classify", classify)
    graph.add_node("sentiment", sentiment)
    graph.add_node("join", lambda state: {})
    graph.add_node("billing", billing)
    graph.add_node("network", network)
    graph.add_node("account", account)
    graph.add_node("other", other)
    graph.add_node("draft", draft)
    graph.add_node("check", check)
    graph.add_node("revise", revise)

    graph.add_edge(START, "classify")
    graph.add_edge(START, "sentiment")
    graph.add_edge(["classify", "sentiment"], "join")
    graph.add_conditional_edges(
        "join",
        lambda state: state["category"],
        {"billing": "billing", "network": "network",
         "account": "account", "other": "other"},
    )
    for node in ("billing", "network", "account", "other"):
        graph.add_edge(node, "draft")
    graph.add_edge("draft", "check")
    graph.add_conditional_edges(
        "check",
        lambda state: "revise"
        if state["verdict"] == "FAIL" and state.get("revisions", 0) < 1
        else "done",
        {"revise": "revise", "done": END},
    )
    graph.add_edge("revise", "check")
    return graph.compile()


def run_workflow(complaint: str) -> dict:
    return build_graph().invoke({"complaint": complaint})


def run_draft(complaint: str, use_skill: bool) -> str:
    state = {"complaint": complaint, "category": "other",
             "sentiment": "neutral", "team": "Customer Care",
             "next_steps": "Review the complaint and route it manually."}
    return draft(state, use_skill=use_skill)["reply"]


def reply_is_ok(reply: str, complaint: str = "") -> bool:
    if "thank" in complaint.lower() and "support team" in complaint.lower():
        return bool(re.search(r"\b(thank|glad|pleased)\b", reply, re.I))
    has_apology = bool(re.search(r"\b(sorry|apologi[sz]e)\b", reply, re.I))
    has_ticket = bool(re.search(r"\bNL-\d{4}-\d{4}\b", reply))
    has_timeframe = bool(re.search(
        r"\b(today|tomorrow|within \d+|in \d+|by \w+day|24 hours|48 hours)\b",
        reply,
        re.I,
    ))
    return has_apology and has_ticket and has_timeframe


def compare_evidence() -> str:
    complaint_file = HERE / "tests" / "complaints.md"
    cases = re.findall(r"^\d+\.\s+\*\*[^*]+\.\*\*\s+\"(.+)\"$", complaint_file.read_text(encoding="utf-8"), re.M)
    rows = ["| Case | Baseline OK? | Skill OK? | Note |",
            "|---|---|---|---|"]
    pairs = []
    for index, complaint in enumerate(cases, 1):
        baseline = run_draft(complaint, use_skill=False)
        time.sleep(7)
        skilled = run_draft(complaint, use_skill=True)
        time.sleep(7)
        pairs.append((complaint, baseline, skilled))
        baseline_ok = reply_is_ok(baseline, complaint)
        skilled_ok = reply_is_ok(skilled, complaint)
        note = "Skill added required format." if skilled_ok and not baseline_ok else "No change in pass/fail."
        rows.append(
            f"| {index} | {'OK' if baseline_ok else 'FAIL'} | "
            f"{'OK' if skilled_ok else 'FAIL'} | {note} |"
        )
    output = "# Before/After Skill Test\n\n" + "\n".join(rows)
    output += "\n\n## Actual replies\n\n"
    for index, (complaint, baseline, skilled) in enumerate(pairs, 1):
        output += f"### Case {index}\n\nComplaint: {complaint}\n\n"
        output += f"Baseline: {baseline}\n\n"
        output += f"Skill: {skilled}\n\n"
    return output


def main() -> None:
    app = build_graph()
    print(app.get_graph().draw_mermaid())
    complaint = input("Complaint: ").strip()
    if complaint:
        result = app.invoke({"complaint": complaint})
        print(result)


if __name__ == "__main__":
    main()
