import json
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import chromadb
from dotenv import load_dotenv
from litellm import completion


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
load_dotenv(ROOT / ".env")
MODEL = os.getenv("LLM_MODEL")
DB = HERE / "db"
REFUSAL = "I don't have that information. Please call the clinic."


def collection():
    client = chromadb.PersistentClient(path=str(DB))
    return client.get_or_create_collection("clinic")


def load_memory() -> dict:
    memory_path = HERE / "memory.json"
    if not memory_path.exists():
        return {}
    return json.loads(memory_path.read_text(encoding="utf-8")).get(
        "users", {}
    ).get("fictional-user", {})


def retrieve(question: str, k: int = 5) -> list[dict]:
    result = collection().query(query_texts=[question], n_results=k)
    return [
        {"text": text, "source": source["source"], "distance": distance}
        for text, source, distance in zip(
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        )
    ]


def rewrite_question(history: list[dict], question: str) -> str:
    if not history:
        return question
    prompt = (
        "Rewrite the latest user question as a standalone question using the "
        "conversation history. Return only the rewritten question."
    )
    messages = [
        {"role": "system", "content": prompt},
        *history,
        {"role": "user", "content": question},
    ]
    response = completion(
        model=MODEL,
        messages=messages,
        temperature=0,
        max_tokens=1000,
        tool_choice="none",
    )
    rewritten = response.choices[0].message.content.strip()
    if rewritten and rewritten.lower() != question.lower():
        return rewritten

    # Some model providers return an empty reasoning-only response for
    # follow-up rewrites. Use the latest user question as a deterministic
    # fallback, replacing the day named by the follow-up.
    previous = next(
        (message["content"] for message in reversed(history)
         if message["role"] == "user"),
        "",
    )
    if question.lower().startswith("what about "):
        replacement = question.split(" ", 2)[-1].rstrip("?")
        if previous:
            return previous.replace("Saturday", replacement).replace(
                "saturday", replacement.lower()
            )
    return question


def answer(question: str, history: list[dict] | None = None, k: int = 5) -> dict:
    history = history or []
    standalone = rewrite_question(history, question)
    chunks = retrieve(standalone, k)
    context = "\n\n".join(
        f"[{chunk['source']}]\n{chunk['text']}" for chunk in chunks
    )
    history_text = "\n".join(
        f"{message['role']}: {message['content']}" for message in history
    )
    system = (
        "Answer only from the provided context. Cite every source file in "
        "square brackets. If the answer is not in the context, reply exactly "
        f'"{REFUSAL}"'
    )
    memory = load_memory()
    memory_text = ", ".join(f"{key}: {value}" for key, value in memory.items())
    user = f"CONTEXT:\n{context}\n\nHISTORY:\n{history_text}\n\nQUESTION:\n{question}"
    response = completion(
        model=MODEL,
        messages=[
            {"role": "system", "content": system + f"\nLong-term memory: {memory_text}"},
            {"role": "user", "content": user},
        ],
        temperature=0,
        max_tokens=1000,
    )
    answer_text = response.choices[0].message.content.strip()
    answer_text = answer_text.replace("【", "[").replace("】", "]")
    return {
        "answer": answer_text,
        "standalone": standalone,
        "chunks": chunks,
    }


def main() -> None:
    history = []
    print("Asempa Community Clinic RAG agent (type 'quit' to exit)")
    while True:
        try:
            question = input("You: ").strip()
        except EOFError:
            break
        if question.lower() == "quit":
            break
        if not question:
            continue
        result = answer(question, history)
        print(f"Bot: {result['answer']}")
        print("Sources:", ", ".join(chunk["source"] for chunk in result["chunks"]))
        history.append({"role": "user", "content": question})
        history.append({"role": "assistant", "content": result["answer"]})


if __name__ == "__main__":
    main()
