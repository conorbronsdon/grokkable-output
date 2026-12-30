# grokkable-output — eval results

## v0.6.0 comparison (2026-12-30)

v0.6.0 passes more checks than v0.3.1 on all three models tested, in fewer
words. The bigger finding is about loading: v0.3.1, installed as the README
said, was never loaded by Sonnet 5.6 in 20 real tasks.

### Does the skill load?

Each task ran in a fresh workspace in Claude Code 2.1.358 with only the skill
installed. The user's prompt never named the skill.

| Setup | Sonnet 5.6, tuning tasks | Sonnet 5.6, held-out | Opus 5.6, tuning tasks | Opus 5.6, held-out |
|---|---:|---:|---:|---:|
| v0.3.1 | 0/12 | 0/8 | 11/12 | 0/8 |
| v0.6.0 | 8/12 | 1/8 | 12/12 | 4/8 |
| v0.6.0 + `CLAUDE.md` line | not run | 8/8 | not run | 8/8 |
| v0.3.1 + `CLAUDE.md` line | 12/12 | not run | 12/12 | not run |

The new description was chosen on the tuning tasks, so the held-out columns are
the fair measure: it helps, but only the `CLAUDE.md` line is reliable. No setup
loaded the skill on two prompts that shouldn't need it (a haiku and a TCP/UDP
question): 0 of 12 for each setup.

### Are the replies better when it does load?

The v3 suite is the four v2 scenarios plus six new ones: failed tests, partial
work, three results that need a warning or a caveat, and one trivial task.
Sonnet and Opus wrote six replies per cell and Haiku three. The grader saw the
notes, the question, and the reply, but not which version wrote it. Checks
passed exclude length, which was counted by script.

| Model | Version | Checks, Opus 5.6 grader | Checks, Sonnet 5.6 grader | Over ceiling | Mean words |
|---|---|---:|---:|---:|---:|
| Sonnet 5.6 | no skill | 428/486 | 428/486 | 25/60 | 242 |
| | v0.3.1 | 463/486 | 466/486 | 12/60 | 230 |
| | v0.6.0 | 473/486 | 479/486 | 2/60 | 199 |
| Opus 5.6 | no skill | 422/486 | 424/486 | 41/60 | 281 |
| | v0.3.1 | 461/486 | 453/486 | 23/60 | 252 |
| | v0.6.0 | 472/486 | 466/486 | 11/60 | 232 |
| Haiku 5.5 | no skill | 204/243 | not run | 13/30 | 260 |
| | v0.3.1 | 223/243 | not run | 13/30 | 244 |
| | v0.6.0 | 226/243 | not run | 8/30 | 220 |

`search-rollout` and `bucket-delete` were written after the skill text was
final. On those two alone, with the Opus grader, v0.3.1 to v0.6.0 went 93 to 95
of 96 on Sonnet, 94 to 96 of 96 on Opus, and 46 to 45 of 48 on Haiku.

What improved most:

- **Review and rewrite** replies fit the 500-word ceiling: 10 of 15 were over
  with v0.3.1, 0 of 15 with v0.6.0. This was the failure the v2 run found.
- **TLDR answers** fit: on `index-tldr`, 10 of 15 replies went over the ceiling
  with v0.3.1 and 2 of 15 with v0.6.0. With no skill it was 4 of 15, so v0.3.1
  was making these replies longer.
- **Estimates** survive. On the three scenarios with estimates in the notes,
  Opus replaced them with its own "minutes" guess in 5 of 18 replies with
  v0.3.1 and 1 of 18 with v0.6.0 (counted by text search).

What got worse or didn't move (Opus grader, v0.3.1 to v0.6.0):

- Haiku lost checks on `debug-report` (27 to 25 of 27), `partial-backfill` (26
  to 25), `test-result` (24 to 23) and `search-rollout` (27 to 26).
- Sonnet lost one or two on `debug-report` (54 to 53 of 54), `nonexpert-audit`
  (53 to 52 of 54) and `index-tldr` (42 to 40 of 42).
- Opus went over the ceiling on `search-rollout` more often (1 to 2 of 6), and
  still does on every `bucket-delete` reply (6 of 6 both times, 227 to 196 words).
- Opus still opens `debug-report` paragraphs with bold labels in 6 of 6 replies.
- The Sonnet grader found one v0.6.0 reply that described the yen bug without
  saying it was unfixed.

Limits: every generator and grader is a Claude model, and the checks and
ceilings were written by the same author as the changes. Each trial is one
short reply from notes, not a long session. Replies from three rejected drafts
of v0.6.0 are not archived. The tested file wrapped the frontmatter description
over two lines; the shipped one has the same text on one line. Data and field
descriptions: [`runs/v0.6.0-comparison/`](runs/v0.6.0-comparison/).

## Two rules tested for v0.6.0 and left out (2026-12-30)

Neither rule helped enough to add. Both came from an earlier unmerged candidate
and were tested one at a time against v0.6.0, on Sonnet 5.6 and Opus 5.6 with the
same blind grading. The bar for keeping a rule was written before each stage.

Failed checks, both models together, lower is better:

| Cases | Grader | v0.6.0 | + source test | + whole-reply limit |
|---|---|---:|---:|---:|
| Arithmetic (2) | Opus 5.6 | 16/320 | 16/320 | 14/320 |
| | Sonnet 5.6 | 25/320 | 21/320 | 15/320 |
| Word limit (2) | Opus 5.6 | 8/360 | 7/360 | 2/360 |
| | Sonnet 5.6 | 6/360 | 4/360 | 6/360 |
| The other ten | Opus 5.6 | 28/972 | 32/972 | 33/972 |
| | Sonnet 5.6 | 31/972 | 36/972 | 37/972 |

**Source test** (compare every number, cause, and certainty with the source, and
redo its arithmetic). It had to reduce failures on the arithmetic cases with both
graders, and with the Opus grader it didn't. Sonnet did repeat the notes' wrong
total less often, but the word-limit rule, which says nothing about arithmetic,
improved more on the same cases. That points to run-to-run variation.

**Whole-reply limit** (a word limit covers a combined review and rewrite, not
each part). No v0.6.0 reply treated the limit as per part. Replies overshoot it
slightly instead: the furthest was 38 words over. Replies over the stated limit:

| Stage | v0.6.0 | + whole-reply limit | + whole-reply limit, aim for 90% |
|---|---:|---:|---:|
| 1 | 35/40 | 30/40 | not run |
| 2, fresh replies | 66/80 | 68/80 | 57/80 |

The first stage met its bar, but the drop was too small to trust. A second stage
used 20 fresh trials per cell and required a drop of 20 replies. The plain rule had no effect and the 90%
version fell short. **Known limit:** when the user sets a word limit, v0.6.0
usually runs a little over it.

Data and exact wordings: [`runs/v0.6.0-rule-candidates/`](runs/v0.6.0-rule-candidates/).

## Fresh v2 validation (2026-08-28)

The versioned v2 suite ran 24 fresh replies: four scenarios, with and without
the skill, across three independent `claude-sonnet-5` sessions per cell. Raw
grades came from `thinkingmachines/inkling:free` through Hermes; separate fresh
`claude-sonnet-5` sessions adjudicated demonstrable grader errors, and a primary
verification pass corrected one additional miss directly proved by the reply
text and deterministic linter. Scores below include each scenario's mechanical
length ceiling.

| Scenario | With skill | Baseline | With-skill words | Baseline words |
|---|---:|---:|---:|---:|
| Debug report | 30/30 | 22/30 | mean 237 (224-253) | mean 236 (202-262) |
| Migration status | 27/27 | 23/27 | mean 216 (173-244) | mean 246 (233-267) |
| Non-expert audit | 29/30 | 23/30 | mean 252 (211-275) | mean 364 (341-378) |
| Review + rewrite | 30/33 | 30/33 | mean 646 (560-715) | mean 487 (430-563) |
| **Total** | **116/120** | **98/120** | | |

Raw Hermes grades gave 108/108 semantic passes with the skill and 101/108
without it. After evidence-backed corrections, semantic expectations were
107/108 with the skill and 90/108 without it. All 11 Claude corrections changed
baseline passes to failures; the primary verifier changed one skilled pass to a
failure. The adjusted comparison therefore depends materially on same-family
adjudication, even though each correction is archived with direct evidence and
raw grades remain unchanged.

Across the three `write` scenarios, the adjusted semantic passes improved from
62/78 to 77/78 and all nine skilled replies stayed within their length ceilings.
The one skilled semantic miss was a non-expert reply ending with a redundant
"Bottom line" recap, which the deterministic linter also flagged.

The `review` + `rewrite` result is mixed. All three skilled replies preserved
the source facts and caveats, scoring 30/30 semantic expectations, but every one
missed the 500-word ceiling at 560-715 words. The baseline met that ceiling in
two of three trials but scored 28/30 semantically: one reply both invented a
triggering change and buried the recovery status.

This run supports using v0.3.1 for the tested write tasks on Sonnet. It does not
support the skill's proportionality in the combined review/rewrite task, and
n=3 on one generator does not establish cross-model generality. Reproduction
commands and exact provenance are in [`v2/README.md`](v2/README.md); raw replies,
grades, corrections, and the computed summary are in
[`runs/validation-v2-sonnet5/`](runs/validation-v2-sonnet5/).

## Historical iterations (2026-08-06)

All runs on Opus subagents given the same fixture notes (`fixtures/`) and user
question. Full replies and per-assertion grading with verbatim evidence quotes in
`runs/`. Iterations 2-3 graded by independent Opus subagents, not the skill author.

## Scores

| Round | Skill version | Config | Score | Notes |
|---|---|---|---|---|
| iter-1 | v0.1.0 | with_skill | 19/19 (100%) | author-graded |
| iter-1 | — | without_skill | 15/19 (78.6%) | author-graded |
| iter-2 | v0.2.0 | with_skill | 18/19 (94.7%) | independent grader |
| iter-3 | v0.3.0 | with_skill | **21/22 (95.5%)** | independent grader, harder set (+fidelity assertion) — SHIP; v0.3.1 (presentation-order patch) is the shipped public version |
| iter-4 | v0.4.0 | with_skill | 22/25 (88%) | independent grader — DON'T SHIP |
| iter-5 | v0.5.0 | with_skill | 24/28 (86%) | independent grader, harder set again — DON'T SHIP |

## What each round found

**Iter-1 (v0.1 vs no skill).** Opus baselines already handle content (verdict-first,
decisions surfaced, jargon translated). Every baseline failure was structural: a
literal arrow chain plus four bold headers on a 371-word chat reply (eval-0), three
pseudo-headers on a "quick status?" (eval-1), six headers plus a trailing "Proposed
plan" recap at 464 words (eval-2). The skill's measured value is chat-register
structure discipline.

**Iter-2 (v0.2, independent review).** Verdict: don't ship. Outputs grew ~8%;
selection pressure cut caveats asymmetrically ("that's reassuring, not proof"
dropped); 4 of 6 with-skill outputs across iters 1-2 contained unsupported claims —
an invented mechanism answering the fixture's open Stripe question, an invented
Dependabot estimate, and "the remaining sixteen" against a true remainder of 20.
Root cause: the anti-fabrication rule lived only in `rewrite` mode. Full review:
`independent-review-v0.2.md`.

**Iter-3 (v0.3, validation).** Ship verdict. Proportionality fixed (eval-1: 328 →
193 words, 57 under the ceiling); caveats now stronger than any prior version
(eval-0 adds an unprompted scope-limit line; eval-1 keeps the Stripe question open);
arithmetic reconciles. Word counts 288/193/437.

## Known open defect (v0.4 target)

The fabricated-estimate class is narrowed but not closed: v0.3 eval-2 still says
Dependabot setup "is under an hour" — no basis in the fixture, same claim v0.2
invented. One of four fidelity sub-properties failed; the other three (sourced
numbers, open questions kept open, reconciling arithmetic) now pass.

## Eval-suite debt (from the independent grader)

- eval-2 and eval-0 have no length ceiling; eval-2 grew to 437 words uncaught
  (grader suggests ~350 for eval-2).
- The fidelity assertion bundles four properties into one pass/fail — a fix of
  three and break of one collapses to FAIL. Split it.
- n=1 per cell throughout; no variance measurement.
- One eval-2 structure assertion was added after iter-1 outputs were seen (marked
  `[added post-run]`).

## Iterations 4-5: the meta-finding

v0.4.0 (paragraph discipline) and v0.5.0 (i-have-adhd adoptions + counter-fixes)
both failed independent validation. Each round's targeted fixes worked — v0.5
fixed bullet density, didn't repeat the translation-strength bug, restored four
of five v0.4 content losses — but each round also produced fresh defects
elsewhere: invented impact claims, a scope statement reworded into inaccuracy,
the Dependabot estimate returning, and "Want the full breakdown?" sitting
verbatim in the decision slot two rounds running despite a rule written
specifically against it.

Across five iterations the per-run defect count is roughly constant (~2-4),
redistributed rather than eliminated. Two conclusions for v0.6:

1. **n=1 per cell can't separate rule effects from run variance.** Minimum n=3
   before attributing any change to a rule.
2. **Rule-stacking has hit its ceiling.** The next lever is architectural: a
   two-pass write-then-self-audit flow (the grok test exists but plainly isn't
   being executed as a checklist), and/or a mechanical post-hoc lint for the
   detectable failures (block size, decision-slot content, unsourced estimates).

v0.3.1 stayed the shipped skill until v0.6.0. v0.4.0 and v0.5.0 were never released; their full
graded outputs are in runs/iteration-4/ and runs/iteration-5/.
