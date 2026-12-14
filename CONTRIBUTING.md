# Contributing

1. Keep the portable core in `skills/lead-research-orchestration/SKILL.md`.
2. Put durable policy in `references/` and evaluation prompts in `evals/`.
3. Preserve read-only research and explicit approval gates.
4. Add a regression case for every discovered routing, safety, or verification failure.
5. Run `python3 scripts/validate_skill.py` before opening a pull request.
6. Do not include credentials, private endpoints, or copied third-party content without license attribution.
