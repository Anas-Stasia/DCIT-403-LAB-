# Lab 3: Percepts and Actions as Tools: Function Calling and MCP: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. List one advantage and one disadvantage of native function calling compared with the Lab 2 text protocol.

_Your answer:_ An advantage is that the API enforces a structured `tool_calls` field with a tool name and JSON arguments, which removes most parsing failures. A disadvantage is that the model can still select the wrong tool or arguments, so the application must validate and execute the call.


## Q2. In MCP, what is the difference between a tool and a resource? Give a pharmacy example of each.

_Your answer:_ A tool is a callable operation selected by the model, while a resource is read-only data exposed by the server. A pharmacy tool is `record_sale(item, strength, qty)`; a pharmacy resource could be `stock://summary`, which returns the current catalogue summary.


## Q3. Why should `record_sale` check the quantity even though the system prompt already says "never oversell"?

_Your answer:_ The system prompt is advice the model can ignore or misapply. `record_sale` must enforce safety in code because a malformed or malicious model call can otherwise change stock incorrectly.


## Q4. Which messages in the worked example are percepts?

_Your answer:_ The tool message containing the stock rows is a percept because it supplies new environment information. The user's message is also an incoming percept, while the assistant's tool-call message is an action/decision and the final reply is an actuator output.

