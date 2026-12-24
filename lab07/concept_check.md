# Lab 7: Multi-Agent Systems: Orchestration, Roles and Handoffs: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Give two good reasons and one bad reason to split a system into multiple agents.

_Your answer:_ Good reasons: different expertise/tools or permissions, and independent work that can be delegated. A bad reason: splitting merely because a diagram looks more sophisticated, without a real separation of responsibility.


## Q2. Which performative should the Venue Agent use when no venue fits the budget? Why not `failure`?

_Your answer:_ The Venue Agent should use `refuse`, because it cannot perform the requested task and has a reason. `failure` means it attempted and an execution error occurred, while `refuse` means the request cannot be satisfied under the stated constraints.


## Q3. What does an A2A agent card contain, and what classical idea does it replace?

_Your answer:_ An A2A agent card contains the agent name, description, skills, inputs and outputs, and how to reach it. It replaces the classical directory facilitator/agent registry idea.


## Q4. What context must the Venue Agent pass to the Catering Agent in the handoff?

_Your answer:_ It must pass the selected venue, capacity/headcount, remaining budget and venue constraints, so the Catering Agent can select a compatible package.

