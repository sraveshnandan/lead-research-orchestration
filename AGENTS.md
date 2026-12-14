# Repository guidance

- This repository publishes a portable Agent Skill; do not add vendor-specific behavior to the core contract unless it is optional and documented.
- Keep `SKILL.md` focused. Use relative references and progressive disclosure.
- Validation must remain deterministic and offline.
- Changes to triggers, approval boundaries, artifact contracts, or output requirements require a changelog entry and an evaluation update.
- Never commit secrets or modify a consuming project while working in this repository.
