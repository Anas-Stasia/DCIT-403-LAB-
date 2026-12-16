# Lab 1: Agents Then and Now: PEAS and Your First LLM Call: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Give the PEAS description of a self-checkout machine at a supermarket.

_Your answer:_ **Performance:** reduce customer checkout time, charge the correct total, prevent missed or duplicated scans, and escalate to an attendant when it detects an error. **Environment:** supermarket aisles and checkout area, the store inventory/pricing system, customers and attendant staff. **Actuators:** scan and itemise products, display prices and totals, print receipts, accept payment, open a bagging area and request attendant help. **Sensors:** barcode and scale sensors, payment and touchscreen input, item-bagging-area sensors and product-lookup responses.


## Q2. Is the Campus Info Bot's environment episodic or sequential? Justify your answer using what the bot needs to remember.

_Your answer:_ It is sequential because earlier turns affect later ones. For example, if a student asks for the Computer Science office and then asks "What time does it open?", the bot must retain the subject of the conversation. It can also need the latest answer or user's department in subsequent turns.


## Q3. Which part of an LLM agent plays the role of the percept sequence?

_Your answer:_ The messages list sent to the model, including the system prompt, conversation history, the latest user message and any tool results, is the percept sequence at that turn.


## Q4. An agent gives a wrong office location because its facts block was out of date. Was it irrational? Explain.

_Your answer:_ The agent was rational, not necessarily irrational. Rationality means choosing the best expected action from the agent's knowledge and percept sequence. If it selected the location consistently with the out-of-date facts block and no fresher source was available, the wrong answer was a knowledge problem rather than a failure to act rationally. Its design would still need updating to improve the performance measure.

