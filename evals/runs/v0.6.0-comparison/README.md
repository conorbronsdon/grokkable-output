# v0.6.0 comparison run

Verbatim model output, one JSON object per line. Summary: `evals/RESULTS.md`.

- `replies.jsonl`: 450 replies written from the notes in `evals/fixtures/`, using
  the prompts, checks, and ceilings in `evals/v3/evals.json`. The generation
  prompt is `generation_prompt()` in `scripts/eval_harness.py`, with the skill
  text included in full. `grades` maps each grader model to the checks that
  failed and its evidence; a check that isn't listed passed. The grading prompt
  is `grading_prompt()` plus the scenario's task and user question.
- `installed-tasks.jsonl`: 310 replies from Claude Code sessions doing small
  tasks with the skill installed in the project. `skill_loaded` records whether
  the session called it. Setups ending in `+claude_md` add the README's
  `CLAUDE.md` line. `candidate-A` and `candidate-B` are rejected descriptions, and
  `v0.6.0-description-only` is the shipped description on the v0.3.1 body.
  Replies here were not graded. The workspaces are not archived; they were small
  Python scripts, configs, CSVs, and a log file. Tasks starting with `ho-` were
  held out, and tasks starting with `neg-` should not load the skill.

Models: `claude-sonnet-5-6`, `claude-opus-5-6`, `claude-haiku-5-5`.
