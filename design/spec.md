# Team System Specification v1

## Problem statement

The team system is a campus information assistant for students and staff.
It answers department information questions from fictional facts, keeps the
conversation context, and refuses unsupported actions.

## System goals

- G0: Help users find department information.
- G1: Answer office and contact questions.
- G2: Answer timetable and event questions.
- G3: Redirect unsupported requests safely.
- G11: Identify the requested department service.
- G12: Retrieve the relevant fictional fact.
- G13: Cite or name the source fact.
- G21: Identify the requested event or timetable item.
- G22: Retrieve the relevant schedule fact.
- G31: Detect requests that require registration or booking.
- G32: Explain the limitation and point to the department office.

```mermaid
graph TD
    G0[G0: Help users find department information]
    G0 --> G1[G1: Answer office and contact questions]
    G0 --> G2[G2: Answer timetable and event questions]
    G0 --> G3[G3: Redirect unsupported requests]
    G1 --> G11[G11: Identify requested service]
    G1 --> G12[G12: Retrieve relevant fact]
    G1 --> G13[G13: Name source fact]
    G2 --> G21[G21: Identify timetable item]
    G2 --> G22[G22: Retrieve schedule fact]
    G3 --> G31[G31: Detect unsupported request]
    G3 --> G32[G32: Explain limitation]
```

## Scenarios

### Normal: office location

1. **Percept:** Student asks for the department office.
2. **Goal:** Identify the requested service.
3. **Action:** Retrieve the office fact.
4. **Percept:** Fact returned.
5. **Action:** Reply with the location and opening hours.

### Failure: fact not covered

1. **Percept:** Student asks for an unavailable remark deadline.
2. **Goal:** Identify the requested service.
3. **Action:** Search the facts block.
4. **Percept:** No matching fact returned.
5. **Action:** Say that the answer is unavailable.
6. **Action:** Point the student to the department office.

### Human: registration request

1. **Percept:** Student asks to register for DCIT 403.
2. **Goal:** Detect an unsupported request.
3. **Action:** Refuse to register.
4. **Percept:** Human handoff required.
5. **Action:** Point the student to the department office.

## Percepts table

| Name | Source | Information carried | Tool result or event |
|---|---|---|---|
| Student message | Chat | Question and conversation context | Incoming message |
| Fact result | `facts.md` | Relevant fictional department fact | `retrieve_fact` result |
| Missing fact | `facts.md` | No relevant fact found | `retrieve_fact` empty result |

## Actions table

| Name | Python signature | Side effects | Human approval |
|---|---|---|---|
| `retrieve_fact` | `retrieve_fact(query: str) -> list[dict]` | Read-only | No |
| `send_reply` | `send_reply(text: str) -> dict` | Sends text reply | No |
| `handoff_to_office` | `handoff_to_office(reason: str) -> dict` | Requests human help | Yes |

## Data table

| Store | Reads | Writes | Personal data |
|---|---|---|---|
| Fictional facts | `retrieve_fact` | None | No |
| Conversation history | Agent loop | Agent loop | Potentially: student messages |
