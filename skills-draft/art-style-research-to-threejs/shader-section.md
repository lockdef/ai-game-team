<!-- DRAFT for the owner to merge into /home/box/agent-data/workflows/art-style-research-to-threejs/SKILL.md (not saved there by the bot). -->
## 6. Shader finish self-loop (AAA finish bar, same style)

Use after the style is in and check.sh passes, when the owner wants the finish of a named benchmark (008: Genshin Impact / Honkai: Star Rail / Arknights: Endfield) without changing the style.

1. **Research first** (human sources only, URL next to each fact) and write `knowledge/visual/shader-finish-benchmarks.md`:
   developer talks (miHoYo Unite 2017/2018, GDC 2021 Genshin; Hypergryph Unite Seoul 2026 + interviews), reverse write-ups (Zhihu/Juejin/cnblogs/Bilibili), and toon-water / outline tutorials (Roystan, GGXrd GDC 2015, Okami, Moebius post). Map each technique to the game's palette.
   **Commit the note before any Builder runs** (a Checker "files outside the game folder" rule deleted it once).
2. **Benchmark references**: publisher screenshots only (App Store via `itunes.apple.com/search` → `ipadScreenshotUrls`, or the official site). Keep them in a local folder with a SOURCE.txt; never commit or publish them.
3. **Fixed shots**: `team/tools/shader_shots.mjs` → same seed (7), same camera, `__qa.setState` title/dusk/night/fight on desktop q=high and dusk/night on mobile q=low, frozen with `setPausedForScreenshot`, plus `metrics()` after 120 frames. Add a `night` QA state if the game lacks it (before round 0, so before/after match).
4. **Loop** (`team/shader-loop/loop.py shots|pack|ingest|build <round>`):
   - r0 Opus BRIEF (`claude -p --no-session-persistence --model opus --effort max`, Read only): ranked techniques + baseline scores on 8 axes (water, sky, paper, lighting, outlines, postfx, perf, benchmark) + ≤4 fixes as code-level JSON with stable keys.
   - rN Builder (Devin `swe-2-1-max`, never `*-lightning`) applies only `fixes.md`, keeps check.sh green, palette, perf guard.
   - rN Opus REVIEW: before (r0) vs after shots, DONE/PARTIAL per routed key, new scores, ≤4 fixes.
   - Stop: every axis ≥ 8, round 5, or stuck = a routed key comes back with **no gain on its axis** (escalate that key, keep looping the rest).
   - Commit + push each round whose check.sh passes (that is the tailnet publish).
5. **Perf**: swiftshader frameMs is relative only, and MSAA is very slow there (desktop 27 → 82 ms in 008 r2) though cheap on a real GPU; judge desktop by draw calls and mobile by q=low frameMs (≤ r0 × 1.15). Keep q=low cheap: no full-res RT, post at half res or off, grain octaves dropped (PG_LOW), adaptive tier.
6. **Lessons from 008** (fill per round in compare.md):
   - The biggest single gain was print grain/baren in the material shaders themselves (paper 3 → 6), because q=low had no post pass, so mobile finally got texture.
   - A runtime MSAA "auto step-down" keyed on frameMsAvg (which includes the rAF interval) turned AA off entirely under swiftshader; floor it at 2 samples on q=high.
   - Inverted hulls do nothing on flat discs (fish shadows): extrude in screen space from the projected centre.
   - Opus max review of a 1.3–1.4 MB pack takes 15–22 min; budget 5 rounds ≈ 5 × (Builder 30–80 min + Opus 15–22 min).
   - MSAA on the post RT tripled swiftshader frameMs (27 → 82); FXAA-style edge AA inside the existing post pass gave the same edges at 28 ms (perf 7 → 9).
   - Washi tooth/fibre must be applied in sRGB-perceptual amounts (±8 levels on paper white); ±3.5% linear was invisible (paper 6 → 8 in r4).
   - Procedural crest lines that change seed per row break at row boundaries (fwidth spikes → straight dashes/dots). Fix derivatives per row, or use authored stroke textures. 008 water stuck at 7 for 3 rounds on this.
   - Result 008: 6 of 8 axes at 8 after 4 rounds; water and benchmark at 7 (escalated, options in compare.md).
