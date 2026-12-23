# Lab 2: Architectures: A ReAct Agent From Scratch: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Classify a thermostat, a chess engine and a ReAct agent as reactive, deliberative or hybrid, with one reason each.

_Your answer:_ A thermostat is reactive because it maps the current temperature directly to heating or cooling. A chess engine is deliberative because it models future board states and searches for a plan before acting. A ReAct agent is hybrid because it uses model reasoning to plan across steps, but reacts to each new observation by choosing the next tool call.


## Q2. In the trace above, which lines are percepts, and which are actions?

_Your answer:_ The observations (`1025` and `175`) are percepts because they are new information returned by the tools. The tool calls (`calculator` with their expressions) and the `finish` action are actions. The user's budget question is also a percept, and the model's thoughts are internal reasoning rather than actions.


## Q3. Why do we pass `stop=["Observation:"]` when calling the model?

_Your answer:_ It prevents the model from inventing the tool's observation. The model may decide the next action, but the code must run the tool and provide the real result, so stopping at `Observation:` keeps the protocol honest.


## Q4. Map the trace above to the BDI terms belief, desire and intention.

_Your answer:_ The belief is the current state represented by the budget, the item quantities and prices, and the observations received so far. The desire is to find how much money remains. The intention is the committed calculation plan expressed in the thoughts: first calculate the total cost, then subtract it from the budget and finish.

