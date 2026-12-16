import os
from pathlib import Path

from dotenv import load_dotenv
from litellm import completion

LAB_DIR = Path(__file__).resolve().parent
ROOT = LAB_DIR.parent.parent
load_dotenv(ROOT / ".env")
MODEL = os.getenv("LLM_MODEL")

questions = (LAB_DIR / "questions.txt").read_text(encoding="utf-8").splitlines()
questions = [question.strip() for question in questions if question.strip()]

if not MODEL:
    print("LLM_MODEL is not set. Add it to .env or a Codespaces secret.")
    raise SystemExit(2)

required_key = "GROQ_API_KEY" if MODEL.startswith("groq/") else "GEMINI_API_KEY" if MODEL.startswith("gemini/") else None
if required_key and not os.getenv(required_key):
    print(f"{required_key} is not set. Configure your Codespaces secret and restart the Codespace.")
    raise SystemExit(2)

answers = []
total_prompt_tokens = 0
total_completion_tokens = 0

for question in questions:
    response = completion(
        model=MODEL,
        messages=[
            {"role": "system", "content": "Answer briefly and accurately."},
            {"role": "user", "content": question},
        ],
        temperature=0,
    )
    answer = response.choices[0].message.content.strip()
    usage = response.usage
    prompt_tokens = getattr(usage, "prompt_tokens", 0) or 0
    completion_tokens = getattr(usage, "completion_tokens", 0) or 0
    total_prompt_tokens += prompt_tokens
    total_completion_tokens += completion_tokens
    answers.append(f"Question: {question}\nAnswer: {answer}")

(LAB_DIR / "answers.md").write_text(
    "\n\n".join(answers)
    + f"\n\nTotal prompt tokens: {total_prompt_tokens}"
    + f"\nTotal completion tokens: {total_completion_tokens}"
    + f"\nTotal tokens: {total_prompt_tokens + total_completion_tokens}\n",
    encoding="utf-8",
)
