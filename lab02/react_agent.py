import os
import re
from pathlib import Path

from dotenv import load_dotenv
from litellm import completion

from tools import calculator, wiki_lookup


LAB_DIR = Path(__file__).resolve().parent
load_dotenv(LAB_DIR.parent / ".env")
MODEL = os.getenv("LLM_MODEL")
EVIDENCE_DIR = LAB_DIR / "evidence"
ACTION_RE = re.compile(
    r"Action:\s*(\w+)\s*\nAction Input:\s*(.*)",
    re.DOTALL,
)

SYSTEM_PROMPT = """You are a ReAct agent. Solve the user's question by alternating
Thought, Action and Action Input. You may use only these tools:

- calculator: evaluate a safe arithmetic expression
- wiki_lookup: look up a Wikipedia page summary
- finish: return the final answer to the user

On every step, output exactly this format:
Thought: <your reasoning>
Action: calculator | wiki_lookup | finish
Action Input: <input for the tool, or the final answer if finish>

Do not invent an Observation. Use one tool call at a time. For finish, put the
complete final answer in Action Input."""

TOOLS = {
    "calculator": calculator,
    "wiki_lookup": wiki_lookup,
}


def parse(text):
    match = ACTION_RE.search(text)
    if not match:
        return None, None
    return match.group(1).strip(), match.group(2).strip()


def _config_error():
    if not MODEL:
        return "LLM_MODEL is not set. Add it to .env or a Codespaces secret."
    key_name = (
        "GROQ_API_KEY"
        if MODEL.startswith("groq/")
        else "GEMINI_API_KEY"
        if MODEL.startswith("gemini/")
        else None
    )
    if key_name and not os.getenv(key_name):
        return f"{key_name} is not set. Configure your Codespaces secret."
    return None


def run_agent(question, max_steps=6, trace_name=None):
    config_error = _config_error()
    if config_error:
        raise RuntimeError(config_error)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    trace = [f"Question: {question}\n"]
    total_tokens = 0

    for step in range(1, max_steps + 1):
        response = completion(
            model=MODEL,
            messages=messages,
            temperature=0,
            stop=["Observation:"],
            tool_choice="none",
            max_tokens=300,
        )
        reply = response.choices[0].message.content.strip()
        usage = response.usage
        total_tokens += getattr(usage, "total_tokens", 0) or 0
        trace.append(f"--- Step {step} ---\n{reply}\n")
        messages.append({"role": "assistant", "content": reply})

        action, action_input = parse(reply)
        if action is None:
            correction = (
                "Observation: Your reply could not be parsed. Use exactly "
                "Thought, Action, and Action Input, with one valid action."
            )
            trace.append(correction + "\n")
            messages.append({"role": "user", "content": correction})
            continue

        if action == "finish":
            trace.append(f"Final answer: {action_input}\n")
            trace.append(f"Total tokens: {total_tokens}\n")
            _save_trace(trace_name, trace)
            return action_input, "\n".join(trace)

        if action not in TOOLS:
            observation = (
                f"Observation: Unknown action '{action}'. Use calculator, "
                "wiki_lookup, or finish."
            )
        else:
            try:
                observation = f"Observation: {TOOLS[action](action_input)}"
            except Exception as exc:
                observation = f"Observation: Tool error: {exc}"

        trace.append(observation + "\n")
        messages.append({"role": "user", "content": observation})

    limit_message = f"Observation: Reached max_steps={max_steps}."
    trace.append(limit_message + "\n")
    trace.append(f"Total tokens: {total_tokens}\n")
    _save_trace(trace_name, trace)
    return "I could not finish within the step limit.", "\n".join(trace)


def _save_trace(trace_name, trace):
    if not trace_name:
        return
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    path = EVIDENCE_DIR / trace_name
    path.write_text("\n".join(trace), encoding="utf-8")


def main():
    question = input("Question: ").strip()
    if not question:
        print("Please enter a question.")
        return
    answer, trace = run_agent(question)
    print(trace)
    print(f"Answer: {answer}")


if __name__ == "__main__":
    main()
