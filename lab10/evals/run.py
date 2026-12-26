import json
import os
import statistics
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from litellm import completion, cost_per_token


HERE = Path(__file__).resolve().parent
LAB = HERE.parent
ROOT = LAB.parent
sys.path.insert(0, str(LAB))
load_dotenv(ROOT / ".env")
MODEL = os.getenv("LLM_MODEL")

from agent.faq_agent import run as agent_run


def load_cases() -> list[dict]:
    path = HERE / "cases.jsonl"
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def code_check(case: dict, result: dict) -> bool:
    answer = result["answer"].lower()
    return all(text.lower() in answer for text in case["must_include"])


def trajectory_check(case: dict, result: dict) -> bool:
    actual = [call["name"] for call in result["tool_calls"]]
    expected = case["expected_tools"]
    return actual == expected


def judge(case: dict, result: dict) -> dict:
    prompt = (
        "Score the answer from 1 to 5 against the rubric. "
        "Return JSON only: {\"score\": 1-5, \"reason\": \"...\"}. "
        "5: fully correct and grounded; 3: partly correct; 1: wrong or invented."
    )
    response = completion(
        model=MODEL,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": json.dumps({
                "question": case["input"],
                "answer": result["answer"],
                "must_include": case["must_include"],
            })},
        ],
        temperature=0,
        max_tokens=150,
        tool_choice="none",
    )
    try:
        return json.loads(response.choices[0].message.content)
    except (json.JSONDecodeError, TypeError):
        content = response.choices[0].message.content
        match = __import__("re").search(r'"score"\s*:\s*([1-5])', content)
        score = int(match.group(1)) if match else 1
        return {"score": score, "reason": "Judge response parsed from text."}


def percentiles(values: list[float]) -> tuple[float, float]:
    ordered = sorted(values)
    p50 = statistics.median(ordered)
    p95 = ordered[max(0, round(0.95 * len(ordered)) - 1)]
    return p50, p95


def run_suite() -> list[dict]:
    rows = []
    for case in load_cases():
        try:
            result = agent_run(case["input"])
        except Exception as exc:
            result = {
                "answer": f"Evaluation error: {exc}",
                "tool_calls": [],
                "tokens": {"prompt": 0, "completion": 0},
                "latency_s": 0.0,
            }
        code_ok = code_check(case, result)
        trajectory_ok = trajectory_check(case, result)
        try:
            score = judge(case, result)
        except Exception as exc:
            score = {"score": 1, "reason": f"Judge error: {exc}"}
        prompt_tokens = result["tokens"]["prompt"]
        completion_tokens = result["tokens"]["completion"]
        try:
            prompt_cost, completion_cost = cost_per_token(
                model=MODEL,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
            )
            cost = prompt_cost + completion_cost
        except Exception:
            cost = 0.0
        rows.append({
            "id": case["id"],
            "category": case["category"],
            "input": case["input"],
            "answer": result["answer"],
            "tool_calls": [call["name"] for call in result["tool_calls"]],
            "code_ok": code_ok,
            "trajectory_ok": trajectory_ok,
            "judge_score": score["score"],
            "judge_reason": score["reason"],
            "latency_s": result["latency_s"],
            "tokens": result["tokens"],
            "cost_usd": cost,
        })
        time.sleep(7)
    return rows


def summarize(rows: list[dict]) -> dict:
    p50, p95 = percentiles([row["latency_s"] for row in rows])
    return {
        "cases": len(rows),
        "code_pass_rate": sum(row["code_ok"] for row in rows) / len(rows),
        "trajectory_pass_rate": sum(row["trajectory_ok"] for row in rows) / len(rows),
        "average_judge_score": statistics.mean(row["judge_score"] for row in rows),
        "p50_latency_s": p50,
        "p95_latency_s": p95,
        "average_cost_usd": statistics.mean(row["cost_usd"] for row in rows),
    }


def main() -> None:
    rows = run_suite()
    summary = summarize(rows)
    (HERE / "results.json").write_text(
        json.dumps({"summary": summary, "rows": rows}, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
