Build ONE small, polished, playable <three.js> browser game. Write all files directly to this exact directory on disk:

  <repo>/games/<NNN-slug>/

<It already exists and contains fonts/ (subset woff2 + OFL.txt) and sound/ (... .ogg + .m4a).> Work only inside that folder.

## Hard rules
- Do NOT run git, git init/commit/push, or gh. Do not touch GitHub remotes or other repos. Do not start/touch any login process.
- Do not modify anything outside <repo>/games/<NNN-slug>/. You may READ <repo>/knowledge/, shared/, games/<previous>/ for patterns,
  and you MAY run <font subset script> at the end, after the last copy change.
- No build step, no npm install, no CDN. three.js from the repo import map: "three": "../../shared/vendor/three.module.min.js".
- Never copy anything from <repo>/private-assets.
- GLOBAL RULE from the owner: every decision (design, visuals, audio, perf, tooling) must be based on human-written methods, not your own
  taste. The researched methods + sources are below - follow them and cite them in README.md. If something is not covered, search the web
  for a human-written method first and cite it.

## The game: 「<JP title>」 / <EN TITLE>
<one paragraph: setting, session length, core loop, art style name>
Loop (researched structure: <source URLs>):
1. ...

## Technique from today's article (<article title + URL/path>)
<the concrete technique and what files it implies, e.g. qa/brief.md + qa/harness.mjs + qa/handoff.md>

## Art direction (required; read knowledge/visual/<style>.md)
<palette constants, fonts per role, banned looks list (copy from de-ai-slop-look-review), Japanese copy rules + example strings>

## Audio
<sound/ files and the events that trigger them; Web Audio rules; credit line>

## Required files
index.html, style.css, game-core.js (pure, seeded, step(state,input,dt)), main.js, audio.js, playtest.mjs, check.sh, README.md (Japanese), <qa/...>

## Done when
check.sh prints ALL CHECKS PASSED (run it 3 times). Append one progress line per milestone to <build>/<NNN>-status.md.
Final message: output path, check result, verdict counts. Do not dump files into the chat.
