"""Lab 3 - Wednesday task: the Lab 2 ReAct agent (text protocol), but its
tool list now comes from the MCP server instead of its own Python tools.

What had to change compared with Lab 2:
  1. The tool list in the system prompt is BUILT at run time from
     session.list_tools() (name, description, JSON-schema of arguments).
  2. Action Input is now a JSON object (tools take several named arguments),
     not a plain string, so the parser json.loads() it and sends a corrective
     Observation if the JSON is invalid.
  3. Tools are executed with `await session.call_tool(...)`, so the loop is async.

Run from inside lab03/:
  python react_via_mcp.py "Do we have amoxicillin 500mg?"
Trace is saved to evidence/react_via_mcp.txt
"""
import asyncio
import json
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from litellm import acompletion
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent
load_dotenv(HERE.parent / ".env")
MODEL = os.getenv("LLM_MODEL", "groq/openai/gpt-oss-20b")
TRACE = HERE / "evidence" / "react_via_mcp.txt"
params = StdioServerParameters(command=sys.executable, args=[str(HERE / "server.py")],
                               cwd=str(HERE))

# Lab 2 parser, unchanged regex. Action names may contain underscores (\w+ ok).
ACTION_RE = re.compile(r"Action:\s*(\w+)\s*\nAction Input:\s*(.*)", re.DOTALL)


def parse(text):
    m = ACTION_RE.search(text)
    if not m:
        return None, None
    return m.group(1).strip(), m.group(2).strip()


def build_system_prompt(tools) -> str:
    lines = []
    for t in tools:
        props = t.inputSchema.get("properties", {})
        args = ", ".join(f'"{k}": {v.get("type", "any")}' for k, v in props.items())
        desc = " ".join((t.description or "").split())
        lines.append(f"- {t.name}: {desc}\n  Action Input JSON: {{{args}}}")
    names = " | ".join([t.name for t in tools] + ["finish"])
    return f"""You are a community pharmacy stock assistant. You can use these tools:
{chr(10).join(lines)}

On EVERY step reply in exactly this format and nothing else:
Thought: <your reasoning>
Action: {names}
Action Input: <a JSON object with the tool's arguments, or the final answer text if Action is finish>

After each action you will receive "Observation: <tool result>". Never write the
Observation yourself. Never guess stock, prices or dates: use a tool."""


def strip_fence(s: str) -> str:
    s = s.strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s)
    return s


async def run_agent(session, tools, question, max_steps=6):
    names = {t.name for t in tools}
    system = build_system_prompt(tools)
    convo = f"Question: {question}\n"
    trace = [f"Question: {question}"]
    for step in range(1, max_steps + 1):
        resp = await acompletion(model=MODEL, temperature=0, stop=["Observation:"],
                                 tool_choice="none", max_tokens=300,
                                 messages=[{"role": "system", "content": system},
                                           {"role": "user", "content": convo}])
        reply = (resp.choices[0].message.content or "").strip()
        trace.append(reply)
        convo += reply + "\n"
        action, arg = parse(reply)
        if action is None:
            obs = ("Your reply did not follow the format. Reply with Thought:, "
                   "Action: and Action Input: lines.")
        elif action == "finish":
            trace.append(f"[finished in {step} step(s)]")
            return arg, trace
        elif action not in names:
            obs = f"Unknown action '{action}'. Use one of: {', '.join(sorted(names))}, finish."
        else:
            try:
                args = json.loads(strip_fence(arg))
                if not isinstance(args, dict):
                    raise ValueError("Action Input must be a JSON object")
                res = await session.call_tool(action, args)
                obs = "\n".join(c.text for c in res.content if c.type == "text")
            except (json.JSONDecodeError, ValueError) as e:
                obs = f"Action Input was not a valid JSON object ({e}). Example: {{\"item\": \"amoxicillin\", \"strength\": \"500mg\"}}"
        trace.append(f"Observation: {obs}")
        convo += f"Observation: {obs}\n"
    trace.append(f"[stopped: reached max_steps={max_steps}]")
    return None, trace


async def main(question):
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            answer, trace = await run_agent(session, tools, question)
    text = (f"# ReAct agent via MCP   model={MODEL}\n"
            f"# tools from server: {', '.join(t.name for t in tools)}\n\n"
            + "\n".join(trace) + f"\n\nFINAL ANSWER: {answer}\n")
    print(text)
    TRACE.parent.mkdir(exist_ok=True)
    with open(TRACE, "a") as f:
        f.write(text + "\n" + "-" * 70 + "\n")


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or "Do we have amoxicillin 500mg?"))
