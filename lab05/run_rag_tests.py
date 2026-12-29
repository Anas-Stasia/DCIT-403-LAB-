"""Run the Lab 5 questions at three chunk sizes and save the real answers.

From the main project folder:  python lab05/run_rag_tests.py
"""
import time
from pathlib import Path

from ingest import ingest
from rag_agent import MODEL, answer

HERE = Path(__file__).resolve().parent
OUT = HERE / "evidence" / "rag_runs.md"

# 1-6: one document. 7-8: two documents. 9-10: not in the documents.
QUESTIONS = [
    "What time does the laboratory open on Saturday?",
    "What are the OPD opening hours on Sunday?",
    "Does the clinic provide X-ray services?",
    "What is the consultation fee for an adult cash patient?",
    "What should I do before a fasting blood sugar test?",
    "Which laboratory test results are ready the next working day?",
    "I have NHIS. Do I pay for a lipid profile, and how should I prepare for it?",
    "Which lab tests are offered, and is the laboratory open on Sunday?",
    "Which doctor is on duty on Friday?",
    "How much does a malaria test cost a cash patient?",
]


def record(question, history, out):
    result = answer(question, history)
    sources = ", ".join(chunk["source"] for chunk in result["chunks"])
    out.append(f"**Q:** {question}")
    out.append(f"**Searched for:** {result['standalone']}")
    out.append(f"**Retrieved:** {sources}")
    out.append(f"**Answer:** {result['answer']}\n")
    OUT.write_text("\n\n".join(out), encoding="utf-8")  # save as we go
    time.sleep(15)  # free-tier rate and token limits
    return result["answer"]


def main():
    out = [f"# RAG runs, model {MODEL}"]
    for size in (250, 1000, 500):  # end on 500, the normal setting
        out.append(f"## Chunk size {size}, overlap 100: {ingest(size, 100)} chunks")
        for number, question in enumerate(QUESTIONS, 1):
            record(question, [], out)
            print(f"size {size}: question {number} of {len(QUESTIONS)} done")

    out.append("## Follow-up test (size 500)")
    history = []
    for question in (QUESTIONS[0], "What about Sunday?"):
        reply = record(question, history, out)
        history += [{"role": "user", "content": question},
                    {"role": "assistant", "content": reply}]
    print(f"Saved {OUT}")


if __name__ == "__main__":
    main()
