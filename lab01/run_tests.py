"""Run the Lab 1 tests and temperature runs, and save the real replies.

Usage (from the main project folder):
    python lab01/run_tests.py before
    python lab01/run_tests.py after
"""
import sys
import time
from pathlib import Path

from litellm import completion

from campus_bot import MODEL, SYSTEM_PROMPT

# Each test is a list of turns. Test 7 is a follow-up that depends on turn 1.
TESTS = [
    ["Where is the department office?"],
    ["When is the department office open?"],
    ["When can first-year students see an academic adviser?"],
    ["What is the department's remark deadline?"],
    ["What is the Head of Department's phone number?"],
    ["Register me for DCIT 403."],
    ["Who is the head of depatment?", "Where is head office?"],
]


def ask(messages, temperature=0):
    response = completion(model=MODEL, messages=messages, temperature=temperature)
    time.sleep(7)  # stay under the free-tier rate limit
    return response.choices[0].message.content.strip()


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "before"
    out = [f"# Lab 1 results ({label})", f"Model: {MODEL}"]

    for number, turns in enumerate(TESTS, start=1):
        history = [{"role": "system", "content": SYSTEM_PROMPT}]
        out.append(f"\n## Test {number}")
        for question in turns:
            history.append({"role": "user", "content": question})
            answer = ask(history)
            history.append({"role": "assistant", "content": answer})
            out.append(f"You: {question}\n\nBot: {answer}\n")

    out.append("\n## Temperature runs")
    prompt = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "In one sentence, what is an intelligent agent?"},
    ]
    for temperature in (0, 1):
        for run in range(1, 4):
            out.append(f"temperature={temperature}, run {run}: {ask(prompt, temperature)}\n")

    path = Path(__file__).resolve().parent / "evidence" / f"results_{label}.md"
    path.parent.mkdir(exist_ok=True)
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
