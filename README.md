# PACE

**Principles of Agentic Code Engineering**

Volume I — Backend Engineering · Version 0.1 — Public Draft

*Engineering principles for AI agents that write code other people have to run, debug, secure, scale, and maintain.*

---

AI agents can write code that *looks* finished and is quietly broken: it swallows an error, skips an authorization check, invents a value, or claims that tests passed when nobody ran them. PACE is a standard for preventing that. Its core rule:

> Generated code should not look plausible. It should be **defensible**.

**Agents:** start with [skills/pace-backend/SKILL.md](skills/pace-backend/SKILL.md). Do not load the whole repository.  
**People:** read the full text in [MANIFESTO.md](MANIFESTO.md).

## Loads only what the task needs

The full manifesto is about 31,000 tokens. PACE is packaged as an [Agent Skill](https://agentskills.io), so an agent reads it in layers:

| Layer | What it holds | When it loads | Tokens |
|---|---|---|---|
| Description | When to use PACE | Every session | about 120 |
| [SKILL.md](skills/pace-backend/SKILL.md) | Core rules and the routing table | When backend work starts | about 2,000 |
| [Topic files](skills/pace-backend/references) | Rules, reasons and examples for one subject | When the task touches it | about 500 to 3,000 each |

| Example task | Topics opened | Total tokens |
|---|---|---|
| Rename a column | migrations, done-checklist | about 4,100 |
| Add an endpoint that writes data | api-contracts, security-tenancy, data-concurrency, done-checklist | about 9,200 |

Token counts are estimates at four characters per token.

## Install

Copy the skill folder into your project, where your agent looks for skills:

```bash
git clone --depth 1 https://github.com/YOUR-ORG/pace.git /tmp/pace

mkdir -p .agents/skills && cp -r /tmp/pace/skills/pace-backend .agents/skills/
```

| Agent | Project folder |
|---|---|
| Codex, Cursor, Gemini CLI and others that use the shared folder | `.agents/skills/` |
| Claude Code | `.claude/skills/` |
| GitHub Copilot | `.github/skills/` |

These locations change between releases, so check your agent's documentation. Commit the copied folder, so that everyone uses the same version and updates go through review.

Then add this to your project's `AGENTS.md` or `CLAUDE.md`:

```markdown
For any backend change, use the pace-backend skill. Open only the topic files its
routing table points to, and finish with its done checklist.
```

Do not import `MANIFESTO.md` there. That would load the full text into every session.

**If your agent does not support skills,** give it this instead, with the path to your copy:

```text
Read skills/pace-backend/SKILL.md, then open only the topic files its routing table
says this task needs.
```

## What it covers

| Area | Topics |
|---|---|
| How to work | [process](skills/pace-backend/references/process.md) · [agent-discipline](skills/pace-backend/references/agent-discipline.md) · [agent-safety](skills/pace-backend/references/agent-safety.md) · [done-checklist](skills/pace-backend/references/done-checklist.md) |
| Correctness | [failures-and-errors](skills/pace-backend/references/failures-and-errors.md) · [data-concurrency](skills/pace-backend/references/data-concurrency.md) · [jobs-side-effects](skills/pace-backend/references/jobs-side-effects.md) · [testing](skills/pace-backend/references/testing.md) |
| Security and privacy | [security-tenancy](skills/pace-backend/references/security-tenancy.md) · [authentication](skills/pace-backend/references/authentication.md) · [personal-data](skills/pace-backend/references/personal-data.md) · [files](skills/pace-backend/references/files.md) |
| Interfaces | [api-contracts](skills/pace-backend/references/api-contracts.md) · [integrations-webhooks](skills/pace-backend/references/integrations-webhooks.md) |
| Production | [resilience](skills/pace-backend/references/resilience.md) · [performance-caching](skills/pace-backend/references/performance-caching.md) · [observability-config](skills/pace-backend/references/observability-config.md) · [migrations](skills/pace-backend/references/migrations.md) |
| Design | [patterns](skills/pace-backend/references/patterns.md) · [code-craft](skills/pace-backend/references/code-craft.md) |

Every topic says when to apply it, when to skip it, and lists rules with permanent ids, so a review comment can say "this breaks SEC-02". Rules marked **Always** have no exceptions. Examples use Python, JSON and SQL, but the principles apply to any language.

## Repository

| Path | Contents |
|---|---|
| `skills/pace-backend/` | The skill. This is the only folder a project needs |
| `MANIFESTO.md` | The full text, generated from the topic files |
| `spec/` | Preamble and closing chapters |
| `evals/` | [Ten tasks](evals/README.md) for measuring whether PACE helps |
| `docs/` | [Links to other standards](docs/standards.md) and the [roadmap](docs/roadmap.md) |
| `scripts/` | Build and consistency checks |

## Status

This is a draft. It reflects engineering judgment and has not yet been validated by published evaluation results. It does not replace code review, security testing or legal advice. See the [roadmap](docs/roadmap.md) for what comes before 1.0, and [CONTRIBUTING.md](CONTRIBUTING.md) to help.

## License

Text: [CC BY 4.0](LICENSE). Scripts and code examples: [MIT](LICENSE-CODE).
