---
name: devin-article-to-game-pipeline
description: >-
  Use for the daily build that turns the day's AI-gamedev technical article into
  a new browser game with Devin CLI on a free model: prompt, write scope,
  resumable status log, checks, commit hygiene in a shared repo, private
  tailscale serving, and where each other game skill plugs in.
---
# Daily article → game pipeline (Devin CLI)

Used for 001–008 in `lockdef/ai-games-lab` (public since 2026-12-07; games served on the owner's tailnet).
Helpers next to this file: `run-devin.sh`, `prompt-template.md`, `publish.sh`.
The other skills plug into the numbered steps here; follow them at the step where they are named.

## Steps
1. **Status log first. Pick the gaps to close.** Run `game-build-skill-retro`'s pre-build step: `skill_gaps.py` → choose 1–3 open gaps, and start `<NNN>-friction.md`.
   - Create `<build>/<NNN>-status.md`, for example `/workspace/ai-games-lab-build/008-status.md`.
   - After every milestone, append one line with its JST time: what is done, where the outputs are, what is NEXT.
   - Runs get cut off. On resume, read this file, check the game check, the Devin log (`EXIT` line) and the processes, and continue. Never restart from zero.
2. **Read the article.** Pick the one concrete technique the game will apply, and note its sections and URLs.
   - Examples: vol.1 the AI playtest/fix loop; vol.2 Agent Skills / juice API; vol.3 the evidence harness.
3. **Research before writing the prompt.** Find human-written sources on these, and keep the URLs:
   - the genre's core loop (for fishing: Davide Aversa's taxonomy, gridwright, DiGRA);
   - the art style (art-style-research-to-threejs skill);
   - fonts and Japanese copy (de-ai-slop-look-review skill);
   - audio (game-audio-audio-studio-mcp skill).
4. **Prepare the game folder** with the shared inputs Devin can't make: subset fonts plus `OFL.txt`, and `sound/` if the audio is already made.
5. **Write the prompt** from `prompt-template.md`. Keep its hard rules:
   - writes only inside `games/<NNN-slug>/`;
   - no git, gh or login commands;
   - no npm or CDN, and the vendored three.js;
   - never read `private-assets`;
   - the owner's global rule: decide everything from human-written methods, and cite them.
   Paste the researched loop, palette, fonts, copy examples and banned looks *into* the prompt. Devin follows what it is given.
6. **Check the model is free, then run:**
   `run-devin.sh <repo>/games/<slug> <build>/<NNN>-prompt.txt <build>/<NNN>-run.log swe-2-1-max`
   - The script refuses any model that `devin models` doesn't list as Free.
   - Start it in the background and poll the log until `EXIT`.
   - For follow-up passes (visual fixes, v2), write a short `<NNN>-prompt2.txt` containing only the deltas, and run again on the same folder.
7. **While Devin runs, do the box-side work:** sound (Mac Audio Studio), textures (Krita), and reference shots.
8. **Verify it yourself:**
   - `games/<slug>/check.sh` passes 3 times in a row;
   - look at the evidence JPEGs and make contact sheets (evidence-qa-harness and de-ai-slop-look-review skills);
   - get the look review from Opus if it's available;
   - re-run the font subset after the final copy changes.
9. **Write the docs:** the game README (technique, sources, results), the `knowledge/` notes plus their README index rows, the root `README.md` list and `index.html`, and the knowledge Page if one exists.
10. **Publish:** `publish.sh <repo> "<NNN> <title>: <what>" games/<slug> knowledge/... README.md index.html`.
    - It runs pull --rebase, the private-asset guard, adds only the named paths, commits and pushes.
    - Never stage unrelated leftovers, such as another game's deleted `__pycache__`.
11. **Serving.** It is a one-time setup: `tailscale serve --bg /workspace/ai-games-lab` serves the repo root, tailnet only, with Funnel off. Check with `tailscale serve status`.
    - Verify from a **user device** (for example a Mac Shell running `curl -sI <TAILNET_URL>/games/<slug>/` (the URL is in the box's gitignored `team/local.env` or `tailscale serve status`) plus one JS file and one sound file). The box's own DNS resolves the name to a sandbox address and can't test it.
12. **Deliver:** the play URL, 1–2 screenshots, the play video (deterministic-gameplay-video skill), a 5-line summary (look, fonts, sound, article technique and verdicts, knowledge added), and honest caveats.
13. **Run the `game-build-skill-retro` skill.**

## Pitfalls we hit
- The Devin cloud API ran out of quota, so the CLI on the box is used instead.
- Opus through Devin hit "daily usage quota exhausted". Never switch to a paid model to get around a quota.
- In 004, a Devin pass ended with `EXIT 124` (timeout), mid-fix. Always check the EXIT line and rerun with "resume from status".
- The tailnet hostname changed after a device rename (the box got a `-1` suffix), so verify the URL every time.
- Old offline nodes keep the old name, so remove them before renaming back.
- Headless asset loads flaked on the first XHR. Make sure the prompt asks for `fetch` plus retries in loaders.

## Known gaps / to verify next build
- The write scope is enforced only by the prompt (`--permission-mode dangerous`). Test `--sandbox` with the autonomous permission mode and Write(...) scopes so writes outside the game folder are really blocked.
- The free status of swe-2-1 ends Dec 8 2026 PT. After that, `run-devin.sh` will refuse to run. Decide the fallback with the user before then.
- Run time and token use per game are not logged. Add the start and end times and the session size to the status file.
- No automated check that the README cites a URL for every decision. Add a grep that counts source URLs per section.
