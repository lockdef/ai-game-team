---
name: evidence-qa-harness
description: >-
  Use before calling a browser game "done": a numbered brief, a zero-dependency
  headless-Chrome harness plus a deterministic bot playtest that judge each
  requirement built / missing / broken / 未確認 with evidence, a handoff card, and
  a check.sh that fails on broken or missing.
---
# Evidence QA harness + check.sh playtests

The two halves come from different games:
- the playtest/fix loop from 001 (tech article vol.1);
- the evidence harness from 008 (tech article vol.3, 「『できました』を証拠で確かめる」).

Method note: `knowledge/design/evidence-qa-harness.md`. Helpers next to this file:
- `brief.template.md`
- `handoff.template.md`
- `example-harness-008.mjs` (319 lines, raw CDP)
- `check.sh.example`

Sources:
- Claude Code Game Studios `/prototype`: brief → build → headless smoke test → built/missing/broken/not assessed → the handoff ends with "Not yet played by a person". https://github.com/Donchitos/Claude-Code-Game-Studios
- threejs-game-skills "Expected Evidence": real inputs, screenshots, non-blank canvas metrics, desktop and mobile, bot playtest, state hooks, an evidence manifest, a new runId every run. https://github.com/majidmanzarpour/threejs-game-skills
- The evidence manifest: https://github.com/majidmanzarpour/threejs-game-skills/blob/main/skills/threejs-game-director/references/evidence-manifest.md
- GameBench: games can score near-full playability while 30%+ of the requirements are missing; anything without evidence counts as Unknown. https://github.com/OpenDCAI/GameFactory-3A

## Steps
1. **Write the brief first.** Fill `qa/brief.md` from the template before any code is written.
   - Use one numbered, *observable* requirement per line (R01…).
   - Always include these rows:
     - real key and touch input reaches the first play state;
     - no text overflow or overlap at 1280×720 and 390×844;
     - no console errors;
     - a perf budget (calls and tris over 120 play frames).
2. **Make the core testable.**
   - `game-core.js` is pure and deterministic, with a seeded RNG and `step(state, input, dt)`. Rendering lives in `main.js`.
   - Add bots: a competent one, a naive or novice one, and a bad one (random input or always too early).
3. **Write `playtest.mjs`** (Node, no deps). It plays many seeds headless, asserts the rules from the brief, and writes `qa/playtest-report.json`.
   - Fishing examples: no rare fish outside the dusk window across 24 seeds; striking early → empty strike.
   - Racing examples: drift starts when you press first and then steer; a hard wall hit costs exactly one tier.
   - Difficulty bands: the competent bot gets gold and the novice bot gets silver. The game must not be trivial and must not be impossible.
   - Tune constants from the results and record before/after numbers in the README.
4. **Add state hooks to the page** (`window.__qa`):
   - `setSeed(n)`;
   - `setState(name)`, which installs a real core state and renders it;
   - `snapshot()`, which returns the phase, flags and perf counters.
   Also accept `?state=<name>` in the URL. A screenshot state must come from the real core, never from a faked DOM.
5. **Write `qa/harness.mjs`.** Start from `example-harness-008.mjs`:
   - Serve the repo from Node `http`, launch system Chrome headless with swiftshader, and talk raw CDP over the built-in `WebSocket` (Node ≥ 22).
   - For desktop and mobile, per state:
     - `setState` → wait 2 rAF → JPEG `Page.captureScreenshot`;
     - pixel metrics: read a downscaled 2D canvas in the same task right after render, **without** `preserveDrawingBuffer` (three.js manual Tips). Check unique colours and brightness so the frame is not blank;
     - DOM layout scan for out-of-viewport and overlapping text.
   - Real input: `Input.dispatchKeyEvent` and `Input.dispatchTouchEvent` through title → play, plus the mute key.
   - Collect console errors and exceptions. Measure calls, tris and programs over 120 frames of play.
   - Write `qa/evidence/<runId>/` (JPEGs plus `evidence.json`), then generate `qa/handoff.md` from the template.
6. **Judge honestly.**
   - **built** only when the evidence shows it.
   - **broken** when the evidence contradicts it. **missing** when it isn't there.
   - **未確認** (unverified) for anything headless can't judge: feel, fun, how sound is heard, camera-shake feel. Never mark these built.
   - The last line of the handoff is always 「まだ人は遊んでいません。」.
7. **Write `check.sh`** (see `check.sh.example`):
   - `node --check` on every js/mjs file;
   - `node playtest.mjs`;
   - `node qa/harness.mjs`, which exits non-zero on any broken or missing row;
   - print `ALL CHECKS PASSED`.
8. **Run it 3 times in a row** (with a foreground timeout of about 180 s each) before committing. Flaky passes count as failures; fix the cause.
9. **Read the evidence JPEGs yourself**, at least title, key mechanic and result, on both desktop and mobile. Then send the verdict summary with the game, for example "14 built, 0 missing, 0 broken, 2 unverified".

## Pitfalls we hit
- A single first-time XHR was sometimes dropped by headless Chrome and the loader hung ("download:robot"). Use `fetch` plus a retry, and keep requests referenced.
- Swiftshader frame times are not real performance. Report them as relative only, and keep the hard budget on calls and tris.
- Pixel checks with `preserveDrawingBuffer:true` cost performance in production. Read in the same task after render instead.
- Evidence folders grow with every run. Keep only the latest run in git, or gitignore them, and prune old runs.

## Known gaps / to verify next build
- 未確認 rows (sound audibility, feel, shake) have no plan to close them. Next build, add one "human check" request to the user with the 2–3 exact questions.
- The harness is copied and edited per game (319 lines). Extract the generic parts (server, CDP, capture, layout scan, perf, handoff writer) into `shared/qa/` and keep only states and rows per game.
- The audio decode check is in 007's browser-check but not in the 008 harness. Make it a standard row.
- Does the novice bot model a real beginner? Its parameters are guessed. Calibrate them against one recorded human run when the user plays.
