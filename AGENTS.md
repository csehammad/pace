# Working in this repository

This file is for agents **editing** PACE. To **use** PACE on a backend project, read [skills/pace-backend/SKILL.md](skills/pace-backend/SKILL.md) instead.

- The topic files in `skills/pace-backend/references/` are the source of truth, with `spec/` for the preamble and closing chapters.
- `MANIFESTO.md` is generated. Never edit it, and do not load it for context.
- After any edit, run `python scripts/build.py`, then `python scripts/check.py`.
- The 24 principles appear in both `SKILL.md` and `spec/closing.md`. Change both.
- Never reuse or renumber a published rule id or chapter number.
- Keep `SKILL.md` short: every line loads on every backend task.
- Code marked RIGHT or ACCEPTABLE will be copied literally. Check it against every other rule.
- Record changes in `CHANGELOG.md`.
