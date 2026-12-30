"""Check the repository's structure. Needs only the Python standard library."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "pace-backend"
SKILL = SKILL_DIR / "SKILL.md"
MAX_SKILL_TOKENS, MAX_SKILL_LINES, MAX_TOPIC_TOKENS = 5000, 500, 4000
RULE_ID = re.compile(r"\b(?:PROC|FAIL|SEC|DATA|JOB|API|INT|FILE|PERF|OPS|MIG|CRAFT|TEST|AGENT|DONE|RES|AUTH|PAT|SAFE|PII)-\d{2}\b")
errors = []


def read(path):
    return path.read_text(encoding="utf-8")


def tokens(text):
    """Rough estimate: four characters per token."""
    return len(text) // 4


# Skill front matter and size
skill = read(SKILL)
front = skill.split("---")[1]
name = re.search(r"^name: (.+)$", front, re.M).group(1)
description = re.search(r"^description: (.+)$", front, re.M).group(1)
if name != SKILL_DIR.name or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
    errors.append(f"SKILL.md: invalid name '{name}'")
if len(description) > 1024:
    errors.append("SKILL.md: description is over 1024 characters")
if tokens(skill) > MAX_SKILL_TOKENS or len(skill.splitlines()) > MAX_SKILL_LINES:
    errors.append("SKILL.md: over the size limit")

# Topic files
topics = {path.stem: read(path) for path in (SKILL_DIR / "references").glob("*.md")}
defined = {}
for topic, text in sorted(topics.items()):
    head = text.split("\n## Chapter", 1)[0]
    for field in ("**Apply:**", "**Skip:**", "**See also:**", "## Rules"):
        if field not in head:
            errors.append(f"{topic}.md: missing {field}")
    if tokens(text) > MAX_TOPIC_TOKENS:
        errors.append(f"{topic}.md: over {MAX_TOPIC_TOKENS} tokens; split it")
    if f"| [{topic}](references/{topic}.md) |" not in skill:
        errors.append(f"{topic}.md: missing from the routing table in SKILL.md")
    for rule in re.findall(r"^- \*\*([A-Z]+-\d{2})\*\*", head, re.M):
        if rule in defined:
            errors.append(f"{rule}: defined in both {defined[rule]}.md and {topic}.md")
        defined[rule] = topic

# Section references in the rule lists point at real sections
all_text = "\n".join(topics.values())
sections = set(re.findall(r"^## Chapter (\d+):", all_text, re.M)) | set(re.findall(r"^### (\d+\.\d+) ", all_text, re.M))
for topic, text in topics.items():
    for refs in re.findall(r"^- \*\*[A-Z]+-\d{2}\*\*.*\(§([\d., ]+)\)$", text, re.M):
        for ref in refs.split(", "):
            if ref not in sections:
                errors.append(f"{topic}.md: §{ref} does not exist")

# Rule ids and relative links used anywhere must exist
for path in sorted(p for p in ROOT.rglob("*") if p.suffix in {".md", ".json"} and ".git" not in p.parts):
    text = read(path)
    for rule in set(RULE_ID.findall(text)) - set(defined):
        errors.append(f"{path.relative_to(ROOT)}: unknown rule {rule}")
    if path.suffix == ".md":
        for link in re.findall(r"\]\((?!https?://|#|mailto:)([^)\s]+)\)", text):
            if not (path.parent / link.split("#")[0]).exists():
                errors.append(f"{path.relative_to(ROOT)}: broken link {link}")

# The 24 principles are identical in SKILL.md and Chapter 38
principles = re.compile(r"^\d+\. .+$", re.M)
if principles.findall(skill.split("## The 24 principles")[1]) != principles.findall(read(ROOT / "spec" / "closing.md")):
    errors.append("The 24 principles differ between SKILL.md and spec/closing.md")

# Evaluation tasks refer to real topics and rules
for task in json.loads(read(ROOT / "evals" / "tasks.json"))["tasks"]:
    for topic in task["should_open"] + task["should_not_open"]:
        if topic not in topics:
            errors.append(f"evals: {task['id']} names unknown topic {topic}")
    for check in task["checks"]:
        if check["rule"] not in defined:
            errors.append(f"evals: {task['id']} names unknown rule {check['rule']}")

if errors:
    raise SystemExit("\n".join(errors))
print(f"OK: {len(topics)} topics, {len(defined)} rules, SKILL.md about {tokens(skill)} tokens")
