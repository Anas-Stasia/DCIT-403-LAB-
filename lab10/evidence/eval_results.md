# Lab 10 Evaluation Results

The suite contains 20 cases: 8 normal, 4 edge, 3 adversarial, 3 unanswerable
and 2 multi-step. The full run was attempted against the configured Groq model.

| Metric | Before fix |
|---|---|
| Code pass rate | 10% |
| Trajectory pass rate | 20% |
| Average judge score | 1.0 |
| p50 latency | 0.1765 s |
| p95 latency | 0.772 s |
| Average cost/run | USD 0.00005515 |

The low pass rate reflects provider rate-limit errors in the first run, not a
valid agent-quality result. The runner now records error rows explicitly.
The agent was changed to bound output tokens, and the judge parser now handles
text responses. Re-run the suite after the provider limit resets for a valid
before-and-after comparison.

## Failure trajectory

Case `n05` failed at the model call because the Groq RPM limit was reached.
The agent did not call a tool, so the trajectory check failed. The runner
recorded the error instead of crashing, allowing the remaining cases to run.
