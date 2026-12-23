# Lab 5: Beliefs and Memory: Retrieval (RAG): Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Name the three sources of an LLM agent's beliefs and say which one can be wrong without anyone noticing.

_Your answer:_ The three sources are training knowledge, the current conversation history and retrieved/stored memory. Training knowledge can be wrong without anyone noticing because it is fixed and may be outdated.


## Q2. Why do we use overlap when splitting text into chunks?

_Your answer:_ Overlap keeps a sentence or idea that crosses a chunk boundary available in two neighbouring chunks, which improves retrieval and reduces lost context.


## Q3. The agent answers "The lab opens at 7am on Saturday" but no document says so. What is this failure called, and name two ways to reduce it.

_Your answer:_ This is hallucination or ungrounded generation. Reduce it by answering only from retrieved context, refusing when evidence is absent, and applying a relevance threshold or stronger grounding checks.


## Q4. Why must "What about Sunday?" be rewritten before retrieval?

_Your answer:_ “What about Sunday?” is ambiguous on its own. Rewriting it with the history turns it into a standalone question such as “What time does the lab open on Sunday?”, so retrieval can find the right document.

