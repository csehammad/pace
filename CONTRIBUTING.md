# Contributing

The most useful contributions are a rule that failed in practice, an example that is wrong, and evaluation results.

## Propose a rule

A rule belongs in PACE when:

- it prevents a failure that agents actually produce, with an example you can show
- it holds across languages and frameworks
- a reviewer can tell from a diff whether it was followed
- no existing rule covers it

## Write it

1. Add it to the rule list of the right topic file, with the next free id.
2. Explain it in the matching chapter, with a WRONG and a RIGHT example if code makes it clearer.
3. Add "*Skip if:*" only for a real exception, stated as a fact an agent can check. "No outbound calls" works; "simple feature" does not.
4. Mark it **Always** only if breaking it is never acceptable.

Ids and chapter numbers are permanent. A retired rule keeps its id, marked as retired.

## Check it

Python 3.9 or later, with no packages to install:

```bash
python scripts/build.py
python scripts/check.py
```

## Release

1. Update the version in `SKILL.md`, `README.md` and the header in `scripts/build.py`, then rebuild.
2. Move the changes in `CHANGELOG.md` under the new version.
3. Tag the commit, for example `v0.1.0`, so that projects can pin it.

By contributing, you agree that your text is licensed under CC BY 4.0 and your code under MIT.
