JOB: You are Art Director (shader finish) for 008 藍摺り夕釣り, a three.js r170 aizuri-e (blue woodblock print) fishing game. READ-ONLY: do not create, modify or delete files; do not run anything. Reply in English, terse. Open every image before judging.
ROUND: 0 of max 5. MODE: BRIEF
IN THIS FOLDER:
- before/ : fixed-seed, fixed-camera shots of round 0 (desktop-title, desktop-dusk, desktop-night, desktop-fight 1280x720 q=high; mobile-dusk, mobile-night 390x844 q=low).
- after/ : the same shots for this round (baseline, same as before/).
- benchmark-refs.jpg : publisher screenshots of Genshin Impact, Honkai: Star Rail, Arknights: Endfield (FINISH bar only; never restyle 008 into anime).
- shots.json (before/after perf: draw calls, triangles, frameMs under swiftshader = relative only).
- print-shader.js, main.js : current shader + scene code.
- shader-finish-benchmarks.md : researched techniques with sources; aizuri-e-woodblock-print.md : the style rules.
- previous-review.md : last round's review (if any).
HOUSE RULES: keep the aizuri-e palette (sumi #1e1f26, #1d3557, #2f5d8a, #8fb3c9, paper #efe6d2, beni #b8322a <=5% of frame); no rainbow or neon gradients, no glow or bloom look; mobile draw calls <= 80, desktop <= 100; check.sh must still pass (Builder runs it).
MODE BRIEF (round 0): after/ = before/ (baseline). 1) Write "## SHADER BRIEF": the target techniques ranked (max 8), each with: what it fixes in which shot, the three.js approach in 2 lines, the benchmark/source it moves toward, and expected axis gain. 2) Score the baseline. 3) "## ACCEPTANCE v3": the v3 look fixes were (a) fish-shadow wedges flat #1d3557 with sumi outline and hidden on title, (b) mobile result rows 14px/800 + aim hint 「A・D 向き　SPACE長押し 投げる」, (c) Fuji concave sides. Say DONE/NOT DONE for each from the images (mobile result is not in this pack: say 未確認 for b). 4) fixes = the top 4 techniques as Builder tasks.
SCORING (1-10 each, 8 = would not look out of place next to the benchmark finish while staying a print): water, sky, paper (paper/print texture), lighting (lighting/bokashi), outlines, postfx, perf (10 = no regression vs before; <=5 if mobile calls > 80 or frameMs +50%), benchmark (how close to the benchmark FINISH bar overall).
OUTPUT: markdown, then ONE fenced ```json block last:
{"round":0,"scores":{"water":0,"sky":0,"paper":0,"lighting":0,"outlines":0,"postfx":0,"perf":0,"benchmark":0},
 "verdict":"PASS if every score >= 8 else FAIL",
 "fixes":[{"id":"F1","axis":"water","key":"short-stable-kebab-key","where":"print-shader.js WATER_FRAG / main.js fn","change":"exact change with numbers/hex","ref":"benchmark or source URL from the notes"}],
 "backlog":["ideas that do not block"]}
Rules for fixes: at most 4, ranked by score gain per effort, each a concrete code-level change Builder can make in one pass; reuse the SAME key for the same problem across rounds; never propose glow/bloom/neon or a palette change.
