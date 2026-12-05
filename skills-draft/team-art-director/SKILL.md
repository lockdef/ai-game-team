---
name: team-art-director
description: >-
  Use when the team needs a look decision or review from Claude Code Opus on the owner's MacBook Pro:
  the read-only prompt, the pack the orchestrator builds, the exact claude -p command with
  --no-session-persistence, and how the verdict feeds the Checker.
---
# Team Art Director (Opus on the Mac)

Prompt: `prompts/art-director.md` (MODE BRIEF before a new game, REVIEW after check.sh). Max 2 calls per game.
For an existing game (kind: improve) the BRIEF is extracted from style.css instead of calling Opus.
Command (from `runs/<id>/handoff/art_review*.request.md`):
`cd ~/ai-games-lab-work/team/<run> && tar xzf pack.tgz && $HOME/.n/bin/claude -p --no-session-persistence --model opus --effort max --permission-mode default --allowedTools Read "$(cat prompt-REVIEW.md)" > look-review.out.md`
- `--no-session-persistence` (print mode only) keeps no session on disk: verified in the official CLI
  reference (code.claude.com/docs/en/cli-reference) and `claude --help` (v2.1.334).
- The pack has the contact sheet, full-size screens and the method notes. Mac work stays in ~/ai-games-lab-work.
Uses: de-ai-slop-look-review, art-style-research-to-threejs.

## Known gaps
- Log Opus wall time per call (duration_ms) and usage-limit headroom, not dollars: it is on a subscription.
- Opus sees still frames only, not motion.
