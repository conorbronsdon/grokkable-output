# Rule candidates tested against v0.6.0

Two rules from an earlier unmerged candidate, each added alone to the v0.6.0
`SKILL.md`. Neither was kept. Results: `evals/RESULTS.md`.

`replies.jsonl` has 840 verbatim replies in the format described in
[`../v0.6.0-comparison/README.md`](../v0.6.0-comparison/README.md), with two
differences: `words` counts whitespace-separated words, and `stage` is 1 or 2.
Stage 2 replies were counted for length only, so their `grades` are empty. The
scenarios are in `evals/v3/rule-candidates.json` and `evals/v3/evals.json`.

## Wordings

- `source-test`, a fourth check in the grok test: "**The source test.** Compare
  every number, cause, impact, and certainty in the draft with your source. Redo
  the arithmetic, including any the source did. Don't strengthen an impact, and
  keep open questions open."
- `whole-reply-limit`, after the `rewrite` mode: "When both are requested with a
  word limit, the limit covers the whole reply, not each part."
- `whole-reply-limit-90pct`, in rule 6: "A word limit from the user covers the
  whole reply, headings and every part included. Aim for 90% of it, because
  drafts run over."

## Decision rules

Written before the replies in each stage were generated. "Base" is v0.6.0.

> Fixed before generation. Keep a rule only if (1) on its two target cases, pooled over Sonnet+Opus, failed checks (source rule) or over-limit replies (limit rule) fall versus base with BOTH graders, and (2) on the other cases, failed checks do not rise by more than 1% of checks with either grader and over-limit replies do not rise by more than 3.

> Stage 2, fixed before generation: 20 fresh trials per cell (trials 11-30) on the two limit cases for base, cap, cap2 (whole-reply limit + aim for 90%). Over-limit counted by whitespace words. Keep a limit rule only if fresh over-limit replies fall by at least a quarter of all replies versus base, graded checks on the limit cases do not fall by more than 1% with either grader, and the stage 1 regression condition holds.
