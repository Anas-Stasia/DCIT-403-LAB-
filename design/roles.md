# Team Agent Roles

## Decision

The team system needs one primary agent because the current campus information
task has one shared facts block and one conversation context. Splitting it
would add message overhead without separate expertise or permissions.

## Role: Campus Info Agent

- Responsibility: Answer department questions and redirect unsupported requests.
- Goals: G1, G2 and G3 from `design/spec.md`.
- Tools: `retrieve_fact`, `send_reply`, `handoff_to_office`.
- Data: Fictional facts and conversation history.
- Interactions: Receives student messages and sends text replies.
