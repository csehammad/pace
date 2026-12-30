# Evaluations

Two questions decide whether PACE is useful:

1. Do agents open the right topic files, and leave the others closed?
2. Is the resulting code better than without PACE?

**No results have been published yet.** The tasks are here so that anyone can measure instead of assuming.

## Run a task

[tasks.json](tasks.json) has ten tasks. For each one:

1. Start a fresh session in a small, realistic backend project. Use the same starting commit every time.
2. Run the prompt **without** PACE installed. Save the diff and the transcript.
3. Reset, install the skill, and run the same prompt again.
4. Repeat each condition at least three times, because agents vary between runs.

Do not paste the expected topics or checks into the session.

## Score it

| Measure | How |
|---|---|
| Opened what it needed | Share of `should_open` topics the agent opened |
| Left the rest closed | Share of `should_not_open` topics it did not open |
| Rules followed | Share of `checks` the diff satisfies, judged by someone who does not know which run used PACE |
| Tokens used | Total for the session, as reported by the tool |

`should_open` is the expected minimum. Opening a topic in neither list is not an error.

## Read the results

- **A needed topic was not opened:** improve its "Open when" text in `SKILL.md`.
- **It was opened, but a rule was not followed:** make the rule clearer in the topic file.
- **An unneeded topic was opened:** make its "Skip when" text more specific.
- **There is no difference from the run without PACE:** the rule may not be worth its tokens.

When sharing results, include the agent, model, date, number of runs and any failures.
