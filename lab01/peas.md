# Campus Info Bot - PEAS Analysis

| PEAS element | Description |
|---|---|
| Performance | Give concise, correct answers to department questions using only the provided fictional facts; say when an answer is not available; escalate the student to the department office; never register, book or change anything; remember earlier turns in the same conversation. |
| Environment | Department chat users, the fictional department facts block, the terminal interface and the human department office available for unsupported requests. |
| Actuators | Send a text reply; point the student to the department office; ask a clarifying question. The bot cannot register courses, make bookings or change university records. |
| Sensors | User text messages; the conversation history; the facts.md file loaded at startup. |

## Environment properties

| Property | Classification | Justification |
|---|---|---|
| Observability | Partially observable | The bot sees chat text but cannot see the student's identity, location, records or intentions outside the conversation. |
| Determinism | Stochastic | Users can phrase equivalent questions in unexpected ways, and model output can vary. |
| Episodic or sequential | Sequential | Earlier turns remain relevant, especially for follow-up questions such as "What time does it open?" |
| Static or dynamic | Static during a turn; mostly static during a chat | Facts may change outside the chat, but they do not normally change while a single reply is being generated. |
| Discrete or continuous | Discrete | The interaction is composed of separate text turns and fixed facts. |
| Agents | Multi-agent | It interacts with at least the student and may need to involve department staff or another human system. |
