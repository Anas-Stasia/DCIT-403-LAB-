"""Minimal team-system stub orchestrator."""


def route(question: str) -> str:
    if "register" in question.lower() or "book" in question.lower():
        return "handoff_to_office"
    return "answer_from_facts"


def run(question: str) -> dict:
    route_name = route(question)
    if route_name == "handoff_to_office":
        return {
            "route": route_name,
            "reply": "I cannot register or book. Please contact the department office.",
        }
    return {
        "route": route_name,
        "reply": "Retrieve the matching fictional department fact.",
    }


if __name__ == "__main__":
    print(run("Register me for DCIT 403"))
