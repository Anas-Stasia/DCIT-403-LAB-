# Lab 9: Dynamic Workflows: Failure Handling and Human Approval: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Why is retrying a payment call dangerous unless the call is idempotent? What does idempotent mean?

_Your answer:_ A retry can pay twice if the first request succeeded but the response was lost. Idempotent means repeated calls with the same key produce the same effect only once.


## Q2. Give one example each of a transient and a permanent failure in your team system.

_Your answer:_ A transient failure is a temporary model or tool timeout. A permanent failure is an invalid or unsupported department action that should not be retried.


## Q3. Name four conditions that should trigger human approval.

_Your answer:_ High-impact money or health actions, irreversible changes, unusual requests outside normal limits, and low-confidence decisions should trigger human approval.


## Q4. Map "approver rejects the refund" to a BDI term.

_Your answer:_ It maps to a plan failure or a rejected intention: the approved plan is rejected by the human, so the workflow drops that intention and handles the normal rejection outcome.

