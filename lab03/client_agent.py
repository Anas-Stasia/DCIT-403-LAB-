"""Lab 3 - Step 3 and Step 5: an agent that DISCOVERS its tools from the MCP
server at run time (it never imports server.py) and logs every tool call.

Run from inside lab03/:
  python client_agent.py                      # the six evidence questions
  python client_agent.py "Do we have amoxicillin 500mg?"
  python client_agent.py --reset              # restore the stock file first
"""
import asyncio
import json
import os
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from litellm import acompletion
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent
load_dotenv(HERE.parent / ".env")
load_dotenv(HERE / ".env")
MODEL = os.getenv("LLM_MODEL", "groq/openai/gpt-oss-20b")
MAX_STEPS = 6

EVIDENCE = HERE / "evidence"
LOG = EVIDENCE / "tool_calls.jsonl"
TRANSCRIPT = EVIDENCE / "client_run.txt"
DATA = HERE / "data" / "pharmacy_stock.csv"
SEED = HERE / "data" / "pharmacy_stock.seed.csv"

params = StdioServerParameters(command=sys.executable, args=[str(HERE / "server.py")],
                               cwd=str(HERE))

SYSTEM = """You are the stock assistant for a small community pharmacy in Accra.
Answer questions about stock, prices (in Ghana cedis, GHS) and expiry dates,
and record sales when the user asks.
Rules:
- Always use the tools to get facts. Never guess quantities, prices or dates.
- check_stock, search_items, list_expiring and quote_price only READ data.
- record_sale CHANGES the stock. Call it only when the user asks to record or
  make a sale. Never sell more than is in stock.
- When the user explicitly says "Record a sale", call record_sale directly;
  do not call check_stock first.
- If a tool returns status "refused" or an error, tell the user plainly why.
- Keep answers short and give numbers with units (packs, GHS, days)."""

QUESTIONS = [
    "Do we have amoxicillin 500mg?",
    "Which items expire within 60 days?",
    "What do 2 packs of paracetamol 500mg cost?",
    "Do we stock any syrups?",
    "Record a sale of 3 packs of ibuprofen 400mg.",
    "Record a sale of 1 pack of amlodipine 10mg.",  # out of stock
]


def out(line: str = "") -> None:
    print(line)
    with open(TRANSCRIPT, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def result_text(res) -> str:
    """Join the text parts of an MCP CallToolResult."""
    parts = [c.text for c in res.content if getattr(c, "type", "") == "text"]
    return "\n".join(parts) if parts else json.dumps(res.structuredContent or {})


def summarise(text: str) -> str:
    """Short, human-readable summary of a tool result for the log."""
    try:
        d = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return text[:160]
    if "message" in d:
        return f"{d.get('status', '')}: {d['message']}"[:160]
    if "error" in d:
        return f"error: {d['error']}"[:160]
    if "matches" in d:
        names = ", ".join(f"{m['item']} {m['strength']}={m['quantity']}" for m in d["matches"])
        return f"{d['count']} match(es): {names}"[:160]
    if "items" in d:
        names = ", ".join(f"{m['item']} {m['strength']} ({m['days_left']}d)" for m in d["items"])
        return f"{d['count']} expiring within {d['window_days']}d: {names}"[:160]
    if "quotes" in d:
        return "; ".join(f"{q['qty']} x {q['item']} {q['strength']} = GHS {q['total_ghs']}"
                         for q in d["quotes"])[:160]
    return text[:160]


async def call_tool_logged(session, qid, name, args):
    """Step 5: run one tool through MCP and append a line to tool_calls.jsonl."""
    t0 = time.perf_counter()
    try:
        res = await session.call_tool(name, args)
        text = result_text(res)
        is_error = bool(res.isError)
    except Exception as e:  # server crashed, bad args, etc.
        text, is_error = json.dumps({"error": f"{type(e).__name__}: {e}"}), True
    ms = round((time.perf_counter() - t0) * 1000, 1)
    entry = {"timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "question_id": qid, "tool": name, "arguments": args,
             "result_summary": summarise(text), "is_error": is_error,
             "duration_ms": ms}
    with open(LOG, "a") as f:
        f.write(json.dumps(entry) + "\n")
    return text


async def run_question(session, schemas, tool_names, qid, question):
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": question}]
    out(f"\n=== Q{qid}: {question}")
    for step in range(1, MAX_STEPS + 1):
        await asyncio.sleep(7)
        resp = await acompletion(model=MODEL, messages=messages, tools=schemas,
                                 tool_choice="auto", temperature=0, max_tokens=1500)
        msg = resp.choices[0].message
        calls = msg.tool_calls or []
        # Rebuild the assistant message by hand: only the fields the API
        # accepts back (model_dump() can carry provider-specific extras).
        messages.append({
            "role": "assistant", "content": msg.content or "",
            **({"tool_calls": [{"id": tc.id, "type": "function",
                                "function": {"name": tc.function.name,
                                             "arguments": tc.function.arguments}}
                               for tc in calls]} if calls else {})})
        if not calls:
            out(f"[step {step}] assistant: {msg.content}")
            return msg.content
        for tc in calls:
            name = tc.function.name
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError as e:
                text = json.dumps({"error": f"Arguments were not valid JSON: {e}"})
                args = None
            if args is not None:
                if name not in tool_names:
                    text = json.dumps({"error": f"Unknown tool '{name}'. Use one of {sorted(tool_names)}."})
                else:
                    text = await call_tool_logged(session, qid, name, args)
            out(f"[step {step}] tool_call: {name}({json.dumps(args)})")
            out(f"[step {step}] tool result: {text[:400]}")
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": text})
    out(f"[stopped] reached max_steps={MAX_STEPS} without a final answer")
    return None


async def main(questions):
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            schemas = [{"type": "function", "function": {
                "name": t.name, "description": t.description,
                "parameters": t.inputSchema}} for t in tools]
            out(f"# run {datetime.now().isoformat(timespec='seconds')}  model={MODEL}")
            out("# tools discovered from MCP server: " + ", ".join(t.name for t in tools))
            for i, q in enumerate(questions, 1):
                await run_question(session, schemas, {t.name for t in tools}, i, q)


if __name__ == "__main__":
    EVIDENCE.mkdir(exist_ok=True)
    argv = sys.argv[1:]
    if "--reset" in argv:
        argv.remove("--reset")
        shutil.copy(SEED, DATA)
        print("stock file restored from seed")
    asyncio.run(main(argv or QUESTIONS))
