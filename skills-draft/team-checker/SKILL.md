---
name: team-checker
description: >-
  Use when grading a team run: checker.py scores Builder, ArtDirector, SoundVideo and Lead against their
  done-well lists with file/number evidence, writes checker-r<N>.json, routes one-line fixes, caps rework
  at 2 rounds and escalates any item that fails twice with the same evidence.
---
# Team Checker

Script: `team/checker.py <run_dir> <round>` (called by the orchestrator after the join). Prompt: `prompts/checker.md`.
- Deterministic where a file or number decides (handoff.md counts, evidence.json, playtest-report.json,
  sound-qa.json, ffprobe, seams.json from the record probe, git status, grep for credits/glow/fonts).
- Look items use the Opus review verdict (handoff). Offline → `pass: null` and listed under unverified.
- Fun, feel and "does it sound good" are always UNVERIFIED.
- Routing table: B*, A* (look fixes are implemented by Builder), S4, S5 → Builder; S2, S3 → SoundVideo (box
  processing: loudnorm, loop crossfade); S1 (needs regeneration + an ear) → escalate.
- Repeat rule: same id + same evidence as last round → `repeat: true`, escalate, no third try.
- Verdict: PASS (no fails) · FAIL (fails with a route) · ESCALATE (fails, nothing routable).

## Known gaps
- Grok Bot and the Checker share blind spots; the only outside eyes are Opus (look) and measured numbers.
- Thresholds (hits, 50 ms gap, seam ratio 10, ±1 LU) were set by us, not taken from a standard.
