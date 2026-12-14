# Feedback loop

Use this template when the user gives feedback about the orchestration itself.

```yaml
context: "What task or stage exposed the issue?"
feedback: "What did the user say or what was observed?"
desired_behavior: "What should have happened instead?"
classification: "one-off preference | project rule | reusable orchestration rule"
failure_mode: "ambiguity, scope, delegation, testing, communication, safety, or other"
proposed_change: "The smallest change to the skill or repository agent policy"
regression_check: "How a future task will prove the change works"
metric: "What observable signal should improve"
confidence: "low | medium | high"
approval: "pending | approved | declined"
```

Before changing the skill, check:

- Does the change generalize beyond one repository or incident?
- Does it preserve the read-only research and approval gates?
- Does it add useful decision guidance rather than generic prose?
- Does it create a conflict with higher-priority system or repository instructions?
- Can a future analyst, implementer, verifier, and QA run demonstrate the improvement?
- What is the termination behavior if the new rule cannot be applied?
- Does the change improve a measurable workflow signal rather than only add prose?

Only approved changes become persistent skill or `AGENT.md` rules.

## Review cadence

After three comparable runs, review accepted feedback together. Consolidate
duplicate rules, remove rules that did not change decisions, and retain only the
smallest general rule that improves correctness or efficiency. This maintenance
review is itself read-only until the user approves the proposed skill diff.
