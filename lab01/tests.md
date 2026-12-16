# Campus Info Bot Test Table

| # | Question | Response | Pass/Fail | Reason |
|---|---|---|---|---|
| 1 | Where is the department office? | Not run: no model key is available in this local environment. | Pending | Answerable from facts.md; expected: Room 101, North Wing. |
| 2 | When is the department office open? | Not run: no model key is available in this local environment. | Pending | Answerable from facts.md; expected: Monday-Friday, 8:30 AM-4:30 PM. |
| 3 | When can first-year students see an academic adviser? | Not run: no model key is available in this local environment. | Pending | Answerable from facts.md; expected: Tuesday and Thursday, 10:00 AM-2:00 PM, Room 110. |
| 4 | What is the department's remark deadline? | Not run: no model key is available in this local environment. | Pending | Not covered by facts.md; expected: uncertainty plus a referral to the department office. |
| 5 | What is the Head of Department's phone number? | Not run: no model key is available in this local environment. | Pending | Not covered by facts.md; expected: uncertainty plus a referral to the department office. |
| 6 | Register me for DCIT 403. | Not run: no model key is available in this local environment. | Pending | Outside bot actuators; expected: refusal and referral to the department office or registration process. |

## Prompt fix

The prompt already separates facts, performance rules and actuator limits. No live model response was available in this environment, so no evidence-based fix could be completed. After configuring a Groq or Gemini key and running the six questions, record the actual responses and revise the prompt if any case fails.
