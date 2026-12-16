import os

from dotenv import load_dotenv
from litellm import completion

load_dotenv()
MODEL = os.getenv("LLM_MODEL")

if not MODEL:
    print("LLM_MODEL is not set. Add it to .env or a Codespaces secret.")
    raise SystemExit(2)

required_key = "GROQ_API_KEY" if MODEL.startswith("groq/") else "GEMINI_API_KEY" if MODEL.startswith("gemini/") else None
if required_key and not os.getenv(required_key):
    print(f"{required_key} is not set. Configure your Codespaces secret and restart the Codespace.")
    raise SystemExit(2)

resp = completion(
    model=MODEL,
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "In one sentence, what is an intelligent agent?"},
    ],
    temperature=0,
)
print(resp.choices[0].message.content)
print(resp.usage)
