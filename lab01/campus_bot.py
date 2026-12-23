import os
from pathlib import Path

from dotenv import load_dotenv
from litellm import completion

LAB_DIR = Path(__file__).resolve().parent
load_dotenv(LAB_DIR.parent / ".env")
MODEL = os.getenv("LLM_MODEL")
FACTS = (LAB_DIR / "facts.md").read_text(encoding="utf-8")

SYSTEM_PROMPT = f"""You are the Department of Computer Science Campus Info Bot.

Performance rules:
- Answer only from the facts block below.
- Be concise and directly answer the question.
- If the answer is not in the facts block, say that you do not know and point the user to the department office.
- Never invent office locations, hours, people, deadlines or contact details.
- Remember and use earlier turns in this conversation.
- The department office and the Head of Department's office are different places. After a question about the Head, "head office" means the Head's office.


Environment facts:
{FACTS}

Actuator limits:
- You may only send text replies.
- You cannot register courses, make bookings, send email, change records or take actions on behalf of a student.
- If asked to do one of those actions, explain the limit and say what the department office can do."""


def missing_config_message():
    if not MODEL:
        return "LLM_MODEL is not set. Add it to .env or a Codespaces secret."
    required_key = "GROQ_API_KEY" if MODEL.startswith("groq/") else "GEMINI_API_KEY" if MODEL.startswith("gemini/") else None
    if required_key and not os.getenv(required_key):
        return f"{required_key} is not set. Configure your Codespaces secret and restart the Codespace."
    return None


def main():
    config_error = missing_config_message()
    if config_error:
        print(config_error)
        raise SystemExit(2)

    history = [{"role": "system", "content": SYSTEM_PROMPT}]
    print("Campus Info Bot (type 'quit' to exit)")

    while True:
        try:
            user_text = input("You: ").strip()
        except EOFError:
            break

        if user_text.lower() == "quit":
            break
        if not user_text:
            continue

        history.append({"role": "user", "content": user_text})
        try:
            response = completion(model=MODEL, messages=history, temperature=0)
            answer = response.choices[0].message.content.strip()
        except Exception as exc:
            print(f"Bot: Model call failed: {exc}")
            continue

        print(f"Bot: {answer}")
        history.append({"role": "assistant", "content": answer})


if __name__ == "__main__":
    main()
