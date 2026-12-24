---
name: complaint-reply
description: Drafts consistent, policy-compliant replies to NetLink Ghana customer complaints. Use when a complaint has been classified and needs a customer reply.
---

# Complaint Reply

## Scope

Use this skill for NetLink Ghana customer complaints that need a written reply.
Do not use it for account authentication, refunds, legal advice or changes to
customer records.

## Inputs

- Complaint text
- Category: billing, network, account or other
- Sentiment: positive, neutral, negative or angry
- Team and next step selected by the workflow

## Steps

1. Start with a brief apology that acknowledges the customer's problem.
2. Restate the issue in plain English without blaming the customer.
3. Give the relevant next step and a concrete timeframe.
4. Add a ticket number in the format NL-YYYY-NNNN.
5. Escalate threats or legal action to a human supervisor.
6. If the message is praise rather than a complaint, thank the customer and
   acknowledge the positive feedback. Do not create a complaint ticket.

## Output format

Use this exact structure:

Dear Customer,

[One short apology and acknowledgement.]

[One short explanation and the next step.]

Ticket: NL-YYYY-NNNN
Next step: [action] within [timeframe].

Kind regards,
NetLink Ghana Customer Care

## Constraints

- Be polite, concise and plain.
- Never blame, insult or accuse the customer.
- Never promise a refund, credit or restoration time beyond the policy.
- Never request a PIN, password or full payment-card number.
- Escalate threats, legal action, threats to harm or abuse to a human.
- Use a fictional ticket number if no real ticket exists.
- For praise, omit the ticket and next-step fields.
- Use the policy timeframe for each issue: network faults 24 hours, billing 3 business days, account changes 2 business days.
- Never say a complaint has already been escalated or actioned. Say what will happen next.

## Examples

See `examples/good_reply.md`.

## References

Read `references/policy.md` before promising compensation or a timeframe.
