---
name: team-builder
description: >-
  Use when the team's Builder node runs Devin CLI on a free SWE model to build or improve one browser game:
  the prompt file layout, run-devin.sh (free-model guard, no session history), rework rounds that may
  only touch the Checker's fix lines, and the done-well checks it is graded on.
---
# Team Builder (Devin CLI, free SWE-2.1)

Prompt: `prompts/builder.md`; the orchestrator fills it into `runs/<id>/builder-prompt.md` with the task.
Runner: `/home/box/agent-data/workflows/devin-article-to-game-pipeline/run-devin.sh <game_dir> <prompt> <log> swe-2-1-high`.
- Refuses any model `devin models` does not list as Free.
- No session history: Devin CLI has no `--no-session-persistence` (verified with `devin --help`, Dec 2026),
  so the script does not `--export` a transcript and deletes the session it created with `devin rm --force`.
  The stdout log is kept.
Follows: devin-article-to-game-pipeline, evidence-qa-harness, plus the genre skill.

## Graded on (checker.py B1–B6)
B1 handoff missing=broken=0 and the task's new rows exist · B2 no layout/console errors in evidence.json ·
B3 a novice bot averages ≥1 success · B4 perf under budget · B5 no changes outside games/<slug>/ ·
B6 qa/human-check.md has 3 one-word questions.

## Rework
Round N prompt = base prompt + `fixes-rN-Builder.md`. Change only those lines.

## Known gaps
- Write scope is enforced by the prompt + B5 after the fact, not by `--sandbox`.
- After Dec 8 PT the free model may end; run-devin.sh then refuses to run (ask the owner).
