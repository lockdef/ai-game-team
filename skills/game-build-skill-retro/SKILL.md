---
name: game-build-skill-retro
description: >-
  Use before and right after each game build (the daily game exists to brush up
  the game-making skills): pick open gaps to close, keep a friction log during
  the build, then turn it into concrete SKILL.md edits, close or add Known gaps,
  and write one changelog line per skill touched.
---
# Game-build skill retro

The daily build is practice: each game should leave the skills better than it found them.
This skill runs at the end of every build, after delivery and before the turn ends. During the build it runs as a habit of logging friction as it happens.

Helpers next to this file:
- `friction-log.template.md`
- `skill_gaps.py`: prints the open "Known gaps" from all skills and the last changelog line of each.

## Before the build (2 minutes)
1. Run `python skill_gaps.py <skills_root>`. Choose **1–3 open gaps** that this game can close, such as "audition SE by ear" or "clear ripples at cut seams". Write them at the top of `<build>/<NNN>-status.md` under "Gaps to close".
2. Copy `friction-log.template.md` to `<build>/<NNN>-friction.md`.

## During the build
- Each time a skill step is wrong, missing, unclear or slow, or a tool breaks, add one row to the friction log **at that moment**, with evidence (a file path, a log line, or the user's message).
- When you research a new human-written method, log it as `new-method` with its URL.
- When the user gives feedback, log their words verbatim as `user-feedback`.
- Work that no skill covered goes in as `no-skill`.

## After delivery: the retro
1. **Collect.** Read the friction log, the status log, the user's messages during the build, and the final check and verdict outputs. Add any rows you missed, but only with evidence; never invent friction.
2. **Route each row to exactly one skill.** Use the step reference if there is one; otherwise use the skill whose description matches.
   - When no skill fits, propose a new section in the closest skill. Propose a new skill only when the work is reusable, has several steps, and is not covered anywhere. Say why.
   - Feedback about the look → de-ai-slop-look-review or art-style-research-to-threejs.
   - Sound → game-audio-audio-studio-mcp.
   - Video → deterministic-gameplay-video.
   - Checks or verdicts → evidence-qa-harness.
   - Repo, Devin, serving → devin-article-to-game-pipeline.
   - Genre feel → the genre skill (for example racing-game-feel), or a new genre skill once a genre has been built twice.
3. **Write the concrete edit** for each row, in a form someone can apply without guessing:
   - `wrong-step`: replace the step text, and keep the old behaviour as a "Pitfalls we hit" line.
   - `missing-step`: insert a numbered step at the exact position, with the exact command.
   - `new-method`: add the method with its URL, at the step where it applies.
   - `tool-broke`: add the workaround with the version, and the condition under which it breaks.
   - `gap-closed`: delete the line from "Known gaps" and put the proof (file or numbers) in the step it changed.
   - New unknowns found → add them to "Known gaps / to verify next build".
   - When a fix changes a helper script, edit the script next to the SKILL.md and re-run its smoke test (`bash -n`, `node --check`, or a tiny real run).
4. **Keep each skill generic.** Use repo paths as examples. No secrets, account ids, hostnames or personal data. Game-specific numbers go in a "used for" or example line, not as hard rules.
5. **Changelog.** Append one line per skill touched to `<skill>/CHANGELOG.md`:
   `- <YYYY-MM-DD> <NNN-slug>: <what changed in ≤ 20 words> (friction #<n>[, #<m>])`
   Skills not touched get no line.
6. **Report** to the parent or user in 5–10 lines:
   - which gaps were closed and which were added;
   - one line per skill changed;
   - any proposed new skill.
   Then save the edited skills: through the skill store if you have one; otherwise leave drafts in the drafts folder and say so.
7. **Check:**
   - `skill_gaps.py` runs, and every SKILL.md still has frontmatter (name + one-line WHEN description) and a "Known gaps / to verify next build" section;
   - every friction row has a destination, or a note saying why it was dropped;
   - the helper smoke tests pass.

## Known gaps / to verify next build
- This retro has never been run. The first run will show whether the friction log actually gets filled during a build or only reconstructed afterwards. If it is only reconstructed, add a status-log hook: one friction line per milestone.
- Routing rules for genre skills are thin (only racing exists). Decide after the second game in a genre whether its notes become a skill.
- There is no measure of skill quality across builds. Candidates: friction rows per build, open gaps over time, and how many first-pass check failures each build has.
