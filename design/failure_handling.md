# Team Failure Handling

## Failure classification

| Step | Transient | Permanent | Unexpected | Response |
|---|---|---|---|---|
| Fact lookup | Temporary model timeout | Invalid query | Server crash | Retry once, explain invalid input, alert |
| Conversation model call | HTTP 429 or timeout | Model unavailable | Unexpected exception | Backoff retry, fallback to safe refusal, alert |
| Handoff to office | Temporary channel error | Unsupported action | Unexpected exception | Retry once, direct user to office, alert |

## Human approval

The team system requires approval before any action that changes a real
registration or booking record. The approver is the department office
administrator. The approval step must show the intended action and reason.
