---
name: team-lead
description: >-
  Use when running the daily game team (ai-game-team) as Lead: read the team memory, write the task file,
  start or resume `team/run.sh`, carry out its handoffs (Opus on the Mac, approval), send the morning
  report with per-agent scores, and log every owner fix request to kpi.jsonl.
---
# Team Lead (Grok Bot)

The owner talks only to Lead. Lead plans and routes; it never grades its own work (checker.py does).
Repo of the team: `lockdef/ai-game-team` (private). Working copy: `/workspace/ai-games-lab-build/team/`.
Prompt: `prompts/lead.md`.

## Steps
1. Read `team/memory.md` (the orchestrator logs `memory-read.txt`). Run `skill_gaps.py`; pick 1–3 gaps.
2. Write `tasks/<NNN>-<ver>.md` (format: `tasks/008-v1.md`): game, kind (new/improve), gaps, bgm_lufs,
   loops, oneshots, record_query, and "## Builder work" — numbered, observable, only what is needed.
3. Start: `nohup ./run.sh start tasks/<file> v1 > runs/<ver>.out 2>&1 &`. Watch `runs/<id>/run.log`.
4. Exit codes: 0 done · 10 handoff waiting · 20 approval waiting. On 10, open
   `runs/<id>/handoff/*.request.md` and do exactly what it says (CopyFromBox → Mac shell
   `claude -p --no-session-persistence --model opus --effort max …` → CopyToBox), then `./run.sh resume <id>`.
   If the Mac is offline: `touch handoff/<node>.offline` and resume (the node becomes 未確認).
5. Approval gate: pushing the private game repo is pre-approved by the owner; record who/why with
   `./run.sh approve <id> "owner pt.. msg"`. Anything public, new repos, other recipients → ask first.
6. Send `runs/<id>/report-draft.md` as the morning report (URL+screenshot, video, scores, changelog, escalations).
7. KPI: every owner fix request for the game → one line in `kpi.jsonl`
   `{"date","game","quote","agent","fixed":false}`; same ask rephrased counts once.
8. Run `game-build-skill-retro`; add skill changelog lines to the report.

## Known gaps
- Lead's own judgement (task writing, KPI tagging) is not graded by anything but checker L1–L4 (existence checks).
- Weekly loop (Sunday 21:00 JST) is designed but needs the owner's OK before the routine is created.
