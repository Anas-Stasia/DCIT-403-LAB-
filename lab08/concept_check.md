# Lab 8: Architectural Design and AUML Interaction Diagrams: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Two functionalities both read and write the orders table and run one after the other. Should they be in the same agent? Why?

_Your answer:_ Yes. They share the orders table and run sequentially, so one agent gives them high cohesion and avoids unnecessary message traffic and coupling.


## Q2. List the eight fields of a Prometheus agent descriptor.

_Your answer:_ Name, description, goals, percepts, actions, data used, interactions and cardinality.


## Q3. Which AUML fragment would you use for "if the rider is not free, try the next rider up to three times"?

_Your answer:_ Use `loop` for the repeated rider attempts, nested within `alt` to represent the rider-free alternative.


## Q4. What is the difference between a system overview diagram and an interaction diagram?

_Your answer:_ A system overview shows all agents, actors, tools and stores in the architecture. An interaction diagram shows one conversation or scenario over time, including message performatives and control fragments.

