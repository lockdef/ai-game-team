JOB: You are Art Director (shader finish) for 008 藍摺り夕釣り, a three.js r170 aizuri-e (blue woodblock print) fishing game. READ-ONLY: do not create, modify or delete files; do not run anything. Reply in English, terse. Open every image before judging.
ROUND: 1 of max 5. MODE: REVIEW
IN THIS FOLDER:
- before/ : fixed-seed, fixed-camera shots of round 0 (desktop-title, desktop-dusk, desktop-night, desktop-fight 1280x720 q=high; mobile-dusk, mobile-night 390x844 q=low).
- after/ : the same shots for this round (after Builder round 1).
- benchmark-refs.jpg : publisher screenshots of Genshin Impact, Honkai: Star Rail, Arknights: Endfield (FINISH bar only; never restyle 008 into anime).
- shots.json (before/after perf: draw calls, triangles, frameMs under swiftshader = relative only).
- print-shader.js, main.js : current shader + scene code.
- shader-finish-benchmarks.md : researched techniques with sources; aizuri-e-woodblock-print.md : the style rules.
- previous-review.md : last round's review (if any).
HOUSE RULES: keep the aizuri-e palette (sumi #1e1f26, #1d3557, #2f5d8a, #8fb3c9, paper #efe6d2, beni #b8322a <=5% of frame); no rainbow or neon gradients, no glow or bloom look; mobile draw calls <= 80, desktop <= 100; check.sh must still pass (Builder runs it).
MODE REVIEW: compare before/ vs after/ shot by shot. "## DELTA": for each fix routed last round (routed-fixes.md; ids F1.. ), DONE / PARTIAL / NOT DONE with the shot that shows it, and any regression. Then score the AFTER shots. fixes = what still keeps an axis below 8 (same key if it is the same problem).
SCORING (1-10 each, 8 = would not look out of place next to the benchmark finish while staying a print): water, sky, paper (paper/print texture), lighting (lighting/bokashi), outlines, postfx, perf (10 = no regression vs before; <=5 if mobile calls > 80 or frameMs +50%), benchmark (how close to the benchmark FINISH bar overall).
OUTPUT: markdown, then ONE fenced ```json block last:
{"round":1,"scores":{"water":0,"sky":0,"paper":0,"lighting":0,"outlines":0,"postfx":0,"perf":0,"benchmark":0},
 "verdict":"PASS if every score >= 8 else FAIL",
 "fixes":[{"id":"F1","axis":"water","key":"short-stable-kebab-key","where":"print-shader.js WATER_FRAG / main.js fn","change":"exact change with numbers/hex","ref":"benchmark or source URL from the notes"}],
 "backlog":["ideas that do not block"]}
Rules for fixes: at most 4, ranked by score gain per effort, each a concrete code-level change Builder can make in one pass; reuse the SAME key for the same problem across rounds; never propose glow/bloom/neon or a palette change.
