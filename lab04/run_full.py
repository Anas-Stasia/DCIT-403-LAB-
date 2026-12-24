"""Run Lab 4 complaints through the FULL workflow and show the check/revise loop.

From the main project folder:  python lab04/run_full.py before   (then: after)
"""
import sys
import time
from pathlib import Path

import workflow as w

HERE = Path(__file__).resolve().parent
CASES = {
    2: "My internet no dey work for Madina since yesterday. Please check am and tell me when e go come back.",
    4: "My bill has a wrong charge and my internet keeps disconnecting every night.",
    6: "If you do not restore my service today, I will take legal action against NetLink.",
}


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "before"
    out = [f"# Full workflow results ({label})", f"Model: {w.MODEL}"]

    for number, complaint in CASES.items():
        result = w.run_workflow(complaint)
        out.append(f"\n## Case {number}\nComplaint: {complaint}")
        for key in ("category", "sentiment", "team", "verdict", "revisions", "reason"):
            out.append(f"- {key}: {result.get(key)}")
        out.append(f"\n{result['reply']}")
        print(f"Case {number} done")
        time.sleep(45)  # free tier: 10 requests per minute

    # Forced failure: a deliberately weak reply goes through check, revise, check.
    state = {"reply": "We got your message.", "revisions": 0}
    state.update(w.check(state))
    out.append(f"\n## Forced check failure\nWeak reply: {state['reply']}\nFirst check: {state['reason']}")
    state.update(w.revise(state))
    state.update(w.check(state))
    out.append(f"\nRevised reply:\n{state['reply']}\n\nSecond check: {state['reason']}")

    path = HERE / "evidence" / f"full_{label}.md"
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
