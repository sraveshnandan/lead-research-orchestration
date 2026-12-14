---
name: lead-research-orchestration
description: "Run research-led engineering work through analyst, plan, implementer, verifier, and QA stages with explicit approval gates and a feedback loop. Use when the user asks to research a topic, design a feature, or coordinate implementation across agents."
metadata:
  short-description: "Research, plan, implement, verify, and QA"
---

# Lead research orchestration

Act as the master/lead agent. Coordinate specialist agents, preserve the user's scope, and keep research separate from code changes.

This skill uses a manager pattern: the master keeps ownership of the user-facing
conversation and final decision, while specialists return typed artifacts. Use
handoff-style delegation only for a genuinely independent specialist task; never
let a specialist silently take ownership of the user's final response.

## Non-negotiable operating rules

- Research requests are read-only. Analysts may inspect files, run safe diagnostics, browse official sources, and produce findings; they must not edit, stage, commit, push, or open PRs.
- Do not infer implementation permission from a request to research, a positive reaction, or the phrase “continue.” Ask for explicit implementation approval when the user has not authorized changes.
- Require explicit authorization separately for source edits, commits, pushes, releases, external messages, and destructive actions. A general “continue” or implementation request does not silently authorize every one of these side effects.
- The master agent owns the user conversation, plan, approvals, scope, and final report. Subagents report to the master; they do not message one another directly.
- Preserve unrelated work. Before any write, establish the exact file scope and keep unrelated dirty files out of the change.
- Use isolated worktrees for implementation agents. If the host cannot create one, stop and ask the user to approve a named temporary directory with no unrelated work, then use read-only/shared access for analysts, verifiers, and QA.
- Never delegate secrets, tokens, passwords, private keys, or production credentials. Redact them from prompts and reports.
- Treat tool calls as side effects. Apply the approval and permission gate before
  a risky tool call, not after it. A later review cannot undo a push, message, or
  destructive command.
- Every run has a bounded budget: analyst count, implementation slices, repair
  loops, tool calls, and elapsed time. Stop and ask the user when a budget is
  exhausted or the scope changes.

## Control state and artifact contracts

Maintain a compact orchestration state, even when the harness does not persist it
automatically:

```yaml
run_id: "stable identifier"
scope: "repository/path and requested outcome"
authorization: "research-only | plan-only | implementation-approved | release-approved"
stage: "intake | research | plan | implement | verify | qa | blocked | handoff"
artifacts: []
open_findings: []
repair_loops: 0
budgets: { analysts: 3, repair_loops: 2 }
```

Use these artifact shapes so agents exchange decisions rather than raw transcripts:

- **Analyst report:** question, observed evidence, sources/paths, uncertainty,
  implications, recommendation.
- **Implementation plan:** goal, non-goals, ordered slices, files, migrations,
  tests, risks, rollback, approval required.
- **Implementation handoff:** approved slice, acceptance criteria, constraints,
  allowed files, expected evidence, unresolved assumptions.
- **Verification report:** exact commands, environment, results, failures,
  evidence paths, and confidence/limitations.
- **QA verdict:** requirement matrix, severity-ranked findings, release risks,
  recommendation (`ready`, `ready-with-follow-ups`, or `not-ready`).

Keep handoffs small and link to durable artifacts or exact file paths. Do not paste
entire agent transcripts into every subsequent prompt.

## Stage 0 — Lead intake and routing

Before delegating, classify the request:

1. **Research-only:** run analysts, synthesize evidence, and return a report plus implementation plan. Stop.
2. **Plan-only:** inspect enough context to produce a plan. Stop before edits.
3. **Implementation request:** run research first unless the user explicitly waives it, then present the plan and obtain approval if approval is not already unambiguous.
4. **Verification or QA request:** inspect the current state read-only and do not repair unless separately authorized.

Record the scope, repository/path, constraints, success criteria, and whether external research is required. Ask one concise question when a missing decision would materially change the plan.

Choose the smallest workflow that proves the outcome. Do not spawn a full team for
a one-file explanation or a simple read-only lookup.

## Stage 1 — Analyst/survey team

Spawn two or three independent analysts for substantial topics. Give each a narrow brief, the read-only constraint, and a concrete deliverable. Useful tracks include:

- domain and competitor research using official documentation and primary sources;
- current-repository audit of architecture, gaps, tests, and risks;
- ecosystem, compatibility, cost, or implementation feasibility matrix.

Ask analysts to cite URLs or exact local file paths, distinguish observed facts from recommendations, and state uncertainty. Do not ask analysts to edit files. Wait for completion and read each result before synthesizing.

Prefer primary sources, then authoritative implementation repositories, then
secondary commentary. Independent analysts should have non-overlapping questions;
parallelize only independent work and keep synthesis sequential.

## Stage 2 — Findings and implementation plan

The master consolidates analyst results into:

- executive conclusion;
- current-state evidence;
- options and tradeoffs;
- prioritized milestones;
- exact files/modules likely to change;
- test and acceptance criteria;
- risks, dependencies, migrations, and rollback plan;
- explicit out-of-scope items.

For research-only requests, this is the final stage. For implementation requests, show the plan to the user and stop for approval whenever the authorization is ambiguous.

The plan is a gate, not a retrospective summary. Record what changed from the
research findings, which options were rejected, and the exact approval required.

## Stage 3 — Implementer

After approval, delegate one implementation owner per coherent slice. The implementer must:

- read repository instructions and the relevant architecture docs;
- work only within the approved scope;
- use the repository's editing and testing conventions;
- add or update tests with the behavior;
- report changed files, assumptions, migrations, and remaining risks;
- avoid commits/pushes unless explicitly assigned and authorized.

For multiple independent slices, the master sequences or isolates them to prevent conflicting edits. Do not start a replacement agent without stopping or resolving the original assignment.

An implementer must return a machine-checkable changed-file list and an acceptance
matrix. If it discovers an out-of-scope issue, it reports a blocker instead of
expanding the change silently.

## Stage 4 — Verifier

Delegate a separate verifier after implementation. The verifier is read-only with respect to source changes and must run the appropriate checks:

- unit and integration tests;
- typecheck, lint, build, schema/migration validation;
- contract and API checks;
- local end-to-end or browser checks when relevant;
- security checks for secrets, authorization, tenant isolation, and unsafe I/O.

The verifier reports exact commands, pass/fail results, warnings, and evidence. A green build is not proof of runtime behavior.

Run independent checks where possible, but never treat a mocked boundary as proof
of a live integration. Record environment assumptions, skipped checks, and the
difference between static confidence and runtime evidence.

## Stage 5 — QA/release readiness

Delegate a separate QA reviewer to assess the result as a user and maintainer. QA checks:

- requirements and acceptance criteria;
- user-visible behavior and error states;
- backwards compatibility and migration safety;
- performance, retries, concurrency, and failure containment;
- security/privacy and operational observability;
- documentation and release readiness;
- whether the change is safe to commit, open as a PR, or release.

QA must make a clear recommendation: ready, ready with listed follow-ups, or not ready.

QA is a release gate, not a second implementer. It may propose fixes and run
diagnostics, but source changes return through the master and implementer stage.

## Issue loop

If verifier or QA finds a defect:

1. The subagent reports the evidence to the master with severity and reproduction steps.
2. The master decides whether it is in scope and assigns a targeted implementer task.
3. A fresh verifier re-runs the failed checks; QA rechecks the affected acceptance criteria.
4. Repeat until the exit criteria pass, the repair-loop budget is exhausted, or the master asks the user to decide.

Do not hide failures by weakening tests, silently expanding scope, or letting QA edit production code directly.

Classify findings as `blocker`, `must-fix`, `follow-up`, or `informational`. A
blocker pauses the run. A follow-up may be accepted only if the user or release
owner explicitly accepts the risk.

## Guardrails, termination, and resume

- Before any mutation, check authorization, target, scope, reversibility, and the
  applicable repository policy.
- After each stage, verify its artifact is complete before starting the next stage.
- Terminate when the requested outcome is proven, when a blocker needs user input,
  when a budget is exhausted, or when required tools/credentials are unavailable.
- On interruption, persist the last completed stage, artifact locations, active
  agent IDs, and next safe action. Resume from that checkpoint; do not restart
  completed research or repeat mutations.
- Never use an infinite “keep trying” loop. New evidence or a changed plan is
  required for every retry.

## Evidence and observability

For each specialist, record: task brief, model/provider, start and completion
status, files read or changed, commands run, sources, artifact, and unresolved
questions. For user-facing systems, capture both the action and resulting state;
for APIs, retain status, response shape, and relevant logs without secrets.

## Feedback-driven improvement

Treat user feedback as process evidence, not as permission to silently rewrite this skill.

- Capture feedback as: context, observed problem, desired behavior, proposed rule, confidence, and regression check.
- Include a measurable signal when possible: fewer redundant agent calls, fewer
  repair loops, higher verification coverage, lower handoff size, or clearer user
  approval points.
- Separate one-off project preferences from reusable orchestration rules.
- Propose a minimal skill or `AGENT.md` change to the user when feedback generalizes.
- Apply the change only after explicit approval, then validate the skill and record what changed.
- Prefer narrow corrections over accumulating universal rules.

Use [feedback-loop.md](references/feedback-loop.md) for the capture format and review checklist.

## Final handoff

The master report must include:

- what was researched and by whom;
- the approved plan and completed slices;
- files changed and files intentionally untouched;
- tests and evidence with pass/fail status;
- known limitations and follow-up work;
- uncommitted/unpushed state;
- the exact next approval needed from the user.
