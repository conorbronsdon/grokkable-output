<div align="center">

# grokkable-output

> **Maintenance mode.** This project is stable and receives security fixes. New features aren't planned, but issues and pull requests are still welcome.

**Make your agent's replies parseable in one pass — verdict first, no decoding required.**

[![GitHub stars](https://img.shields.io/github/stars/conorbronsdon/grokkable-output?style=social)](https://github.com/conorbronsdon/grokkable-output/stargazers)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![X](https://img.shields.io/badge/X-@ConorBronsdon-1DA1F2?logo=x)](https://x.com/ConorBronsdon)

</div>

## TL;DR

A portable skill ([SKILL.md](SKILL.md)) that changes how an agent writes replies, reports, and status updates. Install:

```bash
git clone https://github.com/conorbronsdon/grokkable-output ~/.claude/skills/grokkable-output
```

Then add [one line to your `CLAUDE.md`](#installation) so the agent loads it every time.

What it makes the agent do:

- Answer in the first sentence, then layer detail — you can stop reading anywhere and be correctly informed
- Write causality as sentences, not `A → B → fails` chains, invented codenames, or fragment piles
- Shorten by dropping what you don't need, never by cutting caveats or compressing grammar
- Use structure (bullets, headers, bold) only when the content has that shape — a quick status is a paragraph, not a document
- Trace every number and claim to something it observed; keep open questions open

Works with Claude Code, Cursor, OpenClaw, Codex, and anything reading the [agentskills.io](https://agentskills.io) format. Real before/after outputs in [`examples/`](examples/). Everything below is detail.

---

Models are rewarded for looking thorough; this skill makes them optimize for your parse time instead — a prompt-layer fix for an incentive problem.

## Quick demo

![Terminal recording. After the question "ok what did you find?", the baseline reply scrolls past as a wall of bold headers and bullets, too fast to read. The grokkable-output reply types three sentences — what broke, what was done, how it was verified — and stops at "you can stop reading here."](docs/demo.gif)

An agent spent 40 minutes debugging production 500s. You stepped away, came back, and ask: **"ok what did you find?"** What you actually want to know: *is it fixed, and what caused it?*

**Without the skill**, that answer is distributed across a 371-word document you have to hunt through:

> **Short version:** *[a bolded paragraph]* · **The causal chain** · **Why rollback and not something else** · **Follow-ups filed** · **Two things worth your judgment**

— and the mechanism, when you find it, is a puzzle to decompile:

> sandbox host → Avalara 429s → each 429 retried 3x with 2s backoff (up to +6s latency) → tax-svc p99 goes 210ms → 8.4s → blows past payment-orchestrator's 5s downstream timeout → `TaxLookupTimeout` → checkout-svc catches it as a generic `Exception` and rethrows as a 500.

**With the skill**, sentence one answers the question, and you can stop reading whenever you have enough:

> The checkout 500s came from tax-svc v2.14.0, which shipped pointing at the Avalara *sandbox* endpoint instead of prod. I rolled tax-svc back to v2.13.2 at 15:12 UTC under the sev2 runbook, where rollbacks are pre-approved. The 500 rate was back to baseline (0.02%) by 15:19 and held stable across 30 minutes of monitoring.

The rest is the mechanism in plain sentences, the one decision the engineer needs to make — stated as an answerable question — and an unprompted scope-limit caveat ("I only traced the checkout path"). 288 words, no headers, nothing dropped that the reader needed: the cut is *selection*, not compression.

The same discipline on a smaller question: ask "quick status?" mid-migration and the baseline returns a 273-word formatted document with three bold pseudo-headers; the skill returns a few short paragraphs opening with "48 of the 61 route handlers are migrated" and ending with the two decisions blocking progress.

Both versions of every pair are factually correct. One of them you read once. Full unedited outputs, with the input notes they were written from, in [`examples/`](examples/).

## What it teaches the agent

- **Verdict first, layered depth.** The first sentence answers the question asked. The reader can stop after one sentence, three, or the whole message and be correctly informed at every depth.
- **One pass, no rereads.** No arrow chains, no invented codenames, no undefined jargon, no telegraphic fragments. If a sentence needs rereading, the sentence failed.
- **Shorten by selecting, not compressing.** Drop what doesn't change the reader's understanding or next action; never crush the rest into fragments. Caveats are content, not padding — they survive selection.
- **Structure mirrors logic.** Headers, bullets, and bold are claims about the content's shape; make them only when true. A quick status is a paragraph, not a document.
- **Calibrated claims.** Status carries its evidence, confidence is stated once and plainly, and every number, estimate, and mechanism traces to something observed. Open questions stay open.
- **Size the reply to the question.** "Quick status?" earns a paragraph no matter how much work happened.

Three modes: `write` (default — compose replies this way), `review` (audit an existing output, flag anti-patterns by name), `rewrite` (fix an output, preserving every fact and caveat).

## Why a skill, not just "be concise"

"Be concise" makes agents cut the wrong things — models under length pressure drop caveats and qualifiers first because hedges look like padding, while keeping their most confident claims. This skill targets *parse cost*, not word count: it names 12 specific anti-patterns (buried lede, process narration, checkmark overclaiming, fake structure, hedge stacks...), explains why each fails, and ends with a three-check self-test the agent runs before sending. In A/B testing the with-skill replies were usually shorter — but by selection, not compression.

## Testing

**v0.6.0 (current), on Claude 5.x models.** Ten scenarios, blind-graded against fixed checks, each reply written from the same notes with no skill, with v0.3.1, and with v0.6.0:

| Model | Version | Checks passed | Over the length ceiling | Mean words |
|---|---|---:|---:|---:|
| Sonnet 5.6 | no skill | 428/486 | 25/60 | 242 |
| | v0.3.1 | 463/486 | 12/60 | 230 |
| | **v0.6.0** | **473/486** | **2/60** | **199** |
| Opus 5.6 | no skill | 422/486 | 41/60 | 281 |
| | v0.3.1 | 461/486 | 23/60 | 252 |
| | **v0.6.0** | **472/486** | **11/60** | **232** |
| Haiku 5.5 | no skill | 204/243 | 13/30 | 260 |
| | v0.3.1 | 223/243 | 13/30 | 244 |
| | **v0.6.0** | **226/243** | **8/30** | **220** |

The graders were also Claude models, eight of the ten scenarios were used while tuning the wording, and a few cells got slightly worse. [`evals/RESULTS.md`](evals/RESULTS.md) lists those and the held-out results.

**v0.3.1 on `claude-sonnet-5` (August 2026).** This earlier A/B validation used four scenarios, with and without
the skill, across three independent runs per cell (24 replies total). An
independent free model graded each semantic expectation; fresh Sonnet sessions
adjudicated disputed grades; deterministic word ceilings were computed by the
harness. Raw grader scores were 108/108 semantic expectations with the skill
versus 101/108 baseline; after archived evidence-backed corrections, they were
107/108 versus 90/108. All 11 model-adjudication corrections reduced baseline
scores, while the primary verifier reduced one skilled score, so both raw and
adjusted results matter.

Across the three `write` scenarios, all nine skilled replies met their length
ceilings. In the combined `review` + `rewrite` scenario, fidelity held but all
three skilled replies missed the 500-word ceiling (560-715 words). v0.6.0 shortens that
mode; none of its 15 replies in the current run went over 500.

Historical corpus:

Tested A/B on Opus subagents: three scenarios (a production debug report, a mid-migration "quick status?", a dependency audit explained to a non-engineer), identical input notes, with and without the skill, graded against per-scenario assertion sets by an independent model instance — including a fidelity pass checking every number and mechanism against the input notes.

Final round: 21/22 assertions with the skill vs 15/19 baseline on the original set. Every baseline failure was structural: arrow-chain causality, bold section headers on chat-length replies, a trailing recap restating the message. One known limitation is documented honestly: in one scenario the with-skill reply invented an effort estimate the notes didn't contain; the skill's trace-every-number rule narrowed but has not fully closed that failure class. The before/after pairs in [`examples/`](examples/) are unedited outputs from these runs, chosen from the scenarios that passed the fidelity check.

The whole corpus is public in [`evals/`](evals/): fixtures, assertion sets,
per-assertion grading with verbatim evidence quotes, the fresh 24-reply v2 run,
and the graded outputs of two later versions (v0.4.0, v0.5.0) that failed
independent validation and never shipped. [`evals/RESULTS.md`](evals/RESULTS.md)
is the summary, including the new limitation and what each rejected round
taught.

The next experiment is architectural rather than another rule stack: a conservative
[post-hoc output linter](docs/output-linter.md) detects mechanical failures such as
arrow chains, oversized blocks, depth offers, and estimates that need source review.
It is a prototype and `SKILL.md` does not depend on it.

## Installation

**Claude Code** — clone as a skill:

```bash
git clone https://github.com/conorbronsdon/grokkable-output ~/.claude/skills/grokkable-output
```

Then add this line to your `CLAUDE.md` (`~/.claude/CLAUDE.md` for every project):

```
Before writing the final reply for any task where you ran commands, changed files, or investigated something, load the grokkable-output skill and follow it.
```

Don't skip the line. Without it, Claude Code decides for itself whether to load the skill, and often doesn't: across 20 small tasks per model, Sonnet 5.6 loaded v0.6.0 in 9 and Opus 5.6 in 16. With the line, both loaded it in 8 of 8 (the [held-out tasks](evals/RESULTS.md#does-the-skill-load)). You can also invoke it on demand as `/grokkable-output`. To skip the clone, download just [`SKILL.md`](SKILL.md) and reference it from your `CLAUDE.md`.

**skills.sh:**

```bash
npx skills add https://github.com/conorbronsdon/grokkable-output --skill grokkable-output
```

By default this installs into the current project: the skill lands in `./.agents/skills/grokkable-output`, agents that read another directory get a symlink (for Claude Code, `./.claude/skills/grokkable-output`), and the CLI writes `skills-lock.json`. Add `-g` to install it under `~/.agents/skills/` and `~/.claude/skills/` for use across projects.

**OpenClaw** — clone to `~/.openclaw/skills/grokkable-output`.

**OpenAI Codex** — place at `.agents/skills/grokkable-output/SKILL.md` (project) or `~/.agents/skills/` (global).

**Cursor / Windsurf / Cline / Copilot** — paste `SKILL.md` into `.cursor/rules/`, `.windsurf/rules/`, `.clinerules/`, or `.github/copilot-instructions.md` respectively.

**Claude.ai Projects / custom GPTs** — paste `SKILL.md` into the project or GPT instructions.

## The problem in the wild

This isn't one person's pet peeve. The complaints repeat everywhere agent output gets read:

- *"It explains the test framework, restates the task, writes a 'I will' paragraph, and only then says which file changed."* — [knightli.com](https://knightli.com/en/2026/07/10/claude-code-reduce-verbose-output-settings) on Claude Code defaults
- *"I find all coding agents to be verbose, even with explicit instructions to reduce verbosity."* — recurring Hacker News sentiment; others note Claude's *"overly verbose 'walls of text' comments"* are how they spot its code
- Geoffrey Litt's [thesis](https://www.geoffreylitt.com/2026/07/02/understanding-is-the-new-bottleneck): *"reading is hard work"* — agents produce faster than humans can understand, and raw output order (alphabetical diffs, discovery-order reports) doesn't match how a person builds understanding

The common home-grown fixes — "result first" CLAUDE.md rules, fixed report schemas (changed files → behavior → validation → risks), per-item length caps, banned-phrase lists — are all fragments of the same missing skill. This repo is that skill in one portable file, tested rather than vibes-tuned.

One caveat from those discussions is built in: verdict-first governs *presentation* order, not thinking order. The skill tells the agent to finish its reasoning, then write the conclusion first — not to shortcut the investigation.

## Related work

The ecosystem attacks adjacent problems; none of these covers verdict-first analytical reports, which is the niche this skill fills.

| Skill | What it does | How this differs |
|---|---|---|
| [i-have-adhd](https://github.com/ayghri/i-have-adhd) | Reorders output for ADHD readers: lead with the *action*, step counters, capped lists, a pre-send deletion checklist | Action-first for task execution; grokkable-output is verdict-first for findings and reports — "here's the judgment, the confidence, and what would change it" |
| [caveman](https://github.com/JuliusBrussee/caveman) | Compresses output ~65% by dropping articles and filler; excellent preservation rules (negations, numbers, code) | Optimizes token cost, not comprehension — it explicitly doesn't reorder, so a buried verdict stays buried, just shorter. We borrow its deletion targets and negation rule, reject its fragments |
| [BuilderIO /quick-recap](https://github.com/BuilderIO/skills) | Ends every completion with a green/yellow/red work-state signal | The ecosystem's one verdict primitive — placed at the end. This skill puts the verdict in sentence one |
| [agent-style](https://github.com/yzhao062/agent-style) | 21 prose-mechanics rules (Strunk/Orwell/Pinker + observed LLM failures) with an audit CLI | Word- and sentence-level style; explicitly no coverage of argument structure or claim positioning |
| [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) | Removes AI tells from published content (60+ patterns, detector, corpus-tested) | Sibling project, same author. Published prose vs. working communication; the two compose |

## When not to use it

This skill governs working communication from agent to human — replies, reports, status updates. For removing AI tells from *published content* (essays, posts, docs), use its sibling [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing); the two compose. And if you want maximum token compression at the cost of grammar, that's [caveman](https://github.com/juliusbrussee/caveman)'s trade, deliberately not this one — Simplified Technical English prohibits telegraphic writing for a reason: fragments save the writer tokens by spending the reader's attention.

## Credits

The framing draws on Geoffrey Litt's ["Understanding is the new bottleneck"](https://www.geoffreylitt.com/2026/07/02/understanding-is-the-new-bottleneck); BLUF and the Minto Pyramid Principle; the [Federal Plain Language Guidelines](https://www.plainlanguage.gov/); ASD-STE100 Simplified Technical English (sentence architecture, not the controlled dictionary); [juliusbrussee/caveman](https://github.com/juliusbrussee/caveman) (deletion targets and the never-drop-negations rule); [boldsoftware/meat](https://github.com/boldsoftware/meat) (report what the reader must judge; the artifact holds the mechanics); and [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) (paragraph discipline — reducing reading load is about reordering and breaking text at thought boundaries, not just shortening it).

## About

Built by [Conor Bronsdon](https://conorbronsdon.com/?utm_source=github&utm_medium=referral&utm_campaign=repo-readme&utm_content=grokkable-output) — host of [Chain of Thought](https://chainofthought.show/?utm_source=github&utm_medium=referral&utm_campaign=repo-readme&utm_content=grokkable-output) · [GitHub](https://github.com/conorbronsdon) · [X](https://x.com/ConorBronsdon) · [LinkedIn](https://www.linkedin.com/in/conorbronsdon/)

---

## Disclaimer

*This is an independent personal project, not affiliated with, sponsored by, or endorsed by any company. All views expressed are my own.*

## More from me

- [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing): a skill that audits and rewrites text to remove AI writing patterns.
- [What I'm building](https://conorbronsdon.com/builds/?utm_source=github&utm_medium=referral&utm_campaign=repo-readme&utm_content=grokkable-output): agent skills, MCP servers and creator tools.
- [Chain of Thought](https://chainofthought.show/?utm_source=github&utm_medium=referral&utm_campaign=repo-readme&utm_content=grokkable-output): conversations with the people shipping AI systems.

## License

[MIT](LICENSE)
