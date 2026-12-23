"""Lab 3 - Step 1: native function calling with ONE plain Python tool
(no MCP yet). The model asks for check_stock via tool_calls; our code runs it
and sends the result back as a `tool` message.

Run from inside lab03/:  python step1_function_calling.py
"""
import csv
import json
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv
from litellm import completion

HERE = Path(__file__).resolve().parent
load_dotenv(HERE.parent / ".env")
MODEL = os.getenv("LLM_MODEL", "groq/openai/gpt-oss-20b")
DATA = HERE / "data" / "pharmacy_stock.csv"


def check_stock(item: str, strength: str = "") -> list[dict]:
    with open(DATA, newline="") as f:
        rows = [r for r in csv.DictReader(f) if item.lower() in r["item"].lower()]
    if strength:
        rows = [r for r in rows if strength.lower().replace(" ", "")
                in r["strength"].lower().replace(" ", "")]
    return rows


TOOLS = {"check_stock": check_stock}
tool_schemas = [{
    "type": "function",
    "function": {
        "name": "check_stock",
        "description": ("Look up stock rows for a medicine. Returns item, strength, "
                        "form, quantity (packs on the shelf), unit_price_ghs and "
                        "expiry_date. Empty list = not stocked."),
        "parameters": {
            "type": "object",
            "properties": {
                "item": {"type": "string", "description": "Medicine name only, e.g. 'amoxicillin'"},
                "strength": {"type": "string", "description": "Optional strength, e.g. '500mg'"},
            },
            "required": ["item"],
        },
    },
}]

question = " ".join(sys.argv[1:]) or "Do we have amoxicillin 500mg?"
messages = [
    {"role": "system", "content": "You are a pharmacy stock assistant. Use the tools; never guess stock."},
    {"role": "user", "content": question},
]
print("1. user:", question)
resp = completion(model=MODEL, messages=messages, tools=tool_schemas,
                  temperature=0, max_tokens=300)
msg = resp.choices[0].message
messages.append({"role": "assistant", "content": msg.content or "",
                 "tool_calls": [{"id": tc.id, "type": "function",
                                 "function": {"name": tc.function.name,
                                              "arguments": tc.function.arguments}}
                                for tc in (msg.tool_calls or [])]})
for tc in msg.tool_calls or []:
    args = json.loads(tc.function.arguments)
    print(f"2. assistant: tool_calls=[{tc.function.name}({args})]")
    result = TOOLS[tc.function.name](**args)
    print("3. tool:", json.dumps(result))
    messages.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(result)})

if msg.tool_calls:
    resp = completion(model=MODEL, messages=messages, tools=tool_schemas,
                      temperature=0, max_tokens=300)
print("4. assistant:", resp.choices[0].message.content)
