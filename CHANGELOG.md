# Changelog

## Unreleased

`SKILL.md` 0.6.0. The number skips 0.4.0 and 0.5.0, the rejected rounds archived
in `evals/runs/`.

- Rewrote the skill description so agents load it before the last message of a
  task. Sonnet 5.6 loaded v0.3.1 in 0 of 20 test tasks and loads this in 9.
- README: the Claude Code install now includes one `CLAUDE.md` line that loads
  the skill every time (8 of 8 held-out tasks on Sonnet and on Opus).
- Reply size: added a tier of about 100 words for TLDR and yes/no questions, and
  said what to cut first (method, mechanism, fix detail) and what to keep
  (failures, risks, unchecked limits). Removed the advice to close with "want the
  full breakdown?", which the output linter flags.
- Estimates and conditional risks from the source are repeated unchanged.
- `review` takes one line per problem and `rewrite` reports cuts in a sentence or
  two. None of 15 review-and-rewrite replies exceeded 500 words, from 10 of 15.
- A bold label that opens a paragraph now counts as a header.
- Added the v3 suite (six new scenarios) and the archived comparison run. The v2
  run's tests now use a frozen copy of the v0.3.1 skill.
- Tested two more rules (a source check, and a word limit that covers the whole
  reply) and left both out; the counts are in `evals/RESULTS.md`.

## 0.3.2 — 2026-11-18

Tooling and evidence release. `SKILL.md` is byte-identical to v0.3.1 and keeps
`version: 0.3.1`: the archived v2 run pins its SHA-256, and the harness tests
fail if it changes. Numbered 0.3.2 rather than 0.4.0 because v0.4.0 and v0.5.0
are the rejected skill rounds archived in `evals/runs/`.

- Added an experimental post-hoc output linter with structured CLI output,
  severity thresholds, positive/complement controls, and Python 3.11/3.13 CI.
  The validated `SKILL.md` remains unchanged at v0.3.1 pending fresh evals.
- Fixed the linter treating indented continuation lines inside nested
  (including tab-indented) list items as indented code blocks.
- Fixed the linter measuring a GFM table written without outer pipes as one
  oversized prose paragraph: a block whose second line is a delimiter row
  containing a pipe now counts as a table.
- Added the versioned v2 evaluation suite and reproducible Claude/Hermes
  harness: four scenarios cover write, review, and rewrite modes; fidelity is
  split into independently graded properties; length ceilings are deterministic;
  and fresh cells require three trials per configuration.
- Archived the first v2 run: 24 fresh Sonnet replies, raw Inkling grades with
  exact session IDs, separate Claude adjudication, and primary verification.
  Write-mode semantic passes improved from 62/78 to 77/78, but all three
  with-skill review/rewrite replies exceeded the 500-word ceiling.
- Published the eval corpus: fixtures, assertion sets, and per-assertion
  graded runs, including the rejected v0.4.0/v0.5.0 rounds.
- README: fixed the Chain of Thought footer link and the UTM link format,
  marked the project as in maintenance mode, said skills are invocable
  directly, and documented where the skills.sh install puts the skill.
- CI: pinned GitHub Actions to full commit SHAs, with a test that fails on an
  unpinned action, and added a Dependabot config for Actions (version-update
  PRs off while in maintenance mode). Added `SECURITY.md` with a private
  reporting channel.

## 0.3.1 — 2026-08-06

- Scoped verdict-first explicitly to presentation order, not thinking order —
  finish the reasoning, then write the conclusion first. Addresses a real
  concern from community discussion that answer-first prompts can shortcut
  reasoning when applied to the process instead of the report.

## 0.3.0 — 2026-08-06

Fixes from an independent model review of v0.2.0 outputs:

- Anti-fabrication promoted from `rewrite` mode into core Calibrated claims:
  every number, estimate, and mechanism traces to something observed; open
  questions stay open; arithmetic must reconcile.
- Caveats declared content-not-padding: selection pressure was cutting
  limit-of-verification hedges first. "Cut description before you cut doubt."
- New contract rule: size the reply to the question, not the work (~150 words
  for a quick status, 250 ceiling).
- Validation round: 21/22 assertions (independent grader), proportionality and
  caveat-retention regressions fixed. Known open defect: one unsourced effort
  estimate survived — tracked for 0.4.

## 0.2.0 — 2026-08-06

- Folded in external prior art: ASD-STE100 sentence architecture (one idea per
  sentence, keep articles and verbs, one name per thing, warnings first),
  caveman's deletion targets and never-drop-negations rule, meat's altitude
  filter (report what the reader must judge).
- Independent review verdict on this version: don't ship — outputs grew ~8%,
  caveats got cut, 4 of 6 tested outputs contained unsupported claims. Led to 0.3.0.

## 0.1.0 — 2026-08-06

- Initial skill: verdict-first contract, one-pass readability rules, selection
  over compression, structure-mirrors-logic, calibrated claims, 12 named
  anti-patterns, the grok test, three modes (write/review/rewrite).
- First A/B round on Opus subagents: 19/19 with skill vs 15/19 baseline; every
  baseline failure structural (arrow chains, headers on chat replies, trailing
  recap).
