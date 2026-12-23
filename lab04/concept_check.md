# Lab 4: Defined Workflows and Reusable Agent Skills (SKILL.md): Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. A bank wants every loan enquiry classified as personal, business or mortgage and answered by a specialist template. Which pattern is this? Workflow or agent?

_Your answer:_ This is a workflow. The designer fixes the classification and specialist-template paths in advance; the model fills in the text for each step.


## Q2. Name the five workflow patterns and give a one-line Ghanaian business example of each.

_Your answer:_ Prompt chaining: draft a sales email, then edit it. Routing: send a Ghanaian loan enquiry to personal, business or mortgage support. Parallelisation: check a customer's billing and network status at the same time. Orchestrator-worker: split a large market report into research workers. Evaluator-optimizer: draft a complaint reply, check it, then revise it once.


## Q3. Why is the `description` field the most important line in a SKILL.md?

_Your answer:_ The description determines whether a system loads the skill for a task. A vague description can make the skill appear for the wrong task or remain unused when it is needed.


## Q4. Should "look up a customer's balance" be a skill or a tool? Why?

_Your answer:_ It should be a tool. Looking up a balance is a precise data operation with a clear input and output, not reusable prose know-how.

