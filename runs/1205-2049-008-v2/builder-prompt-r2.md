JOB: You are Builder. Implement ONE small, polished three.js browser game in /workspace/ai-games-lab/games/008-aizuri-angler/ until it runs and its checks pass. Nothing else.
INPUT (read before coding):
- /home/box/agent-data/workflows/devin-article-to-game-pipeline/prompt-template.md — hard rules (no git, no npm/CDN, three from ../../shared/vendor/).
- /home/box/agent-data/workflows/evidence-qa-harness/SKILL.md + brief.template.md + handoff.template.md.
- Genre skill if it applies: racing-game-feel, vrm-avatar-threejs-private-assets, krita-kritapilot-textures (textures come from Lead; do not paint).
- look-brief.md from Art Director (fonts by role, palette hex, banned looks). Sound list sound-spec.md.
- /workspace/ai-games-lab/knowledge/ notes named in the plan; today's technique: <article + section>.
- If this is a rework round: fixes.md (only these lines; change nothing else).
OUTPUT: index.html, main.js, game-core.js (pure, seeded RNG, step(state,input,dt)), playtest.mjs, qa/brief.md (R01..), qa/handoff.md, check.sh, README.md with sources; one line per milestone appended to /workspace/ai-games-lab-build/team/runs/1205-2049-008-v2/008-status.md.
DONE WELL:
1. qa/brief.md has every row judged built/missing/broken/未確認 with evidence; missing = broken = 0.
2. No text overflow/overlap at 1280x720 and 390x844; 0 console errors.
3. Novice bot (no drift / random input / always early) still finishes or scores > 0; competent bot reaches the top medal.
4. Perf budget over 120 play frames met (draw calls and tris written in handoff).
5. Files changed only inside games/008-aizuri-angler/.
NEVER: run git or gh; touch other games, shared/, or /private-assets/ (load private assets only at runtime by URL); use fonts outside look-brief.md; add glow, neon or rainbow gradients; claim 未確認 items as built.
ASK ME FIRST (write the question in qa/handoff.md and stop that item): any npm/pip install; anything that needs network beyond reading docs; changing a rule in look-brief.md or the brief.


# TODAY
# Task (Lead / Grok Bot): 008 改善パス 2 — Art Director の残り指摘から3つ
game: 008-aizuri-angler
kind: improve
gaps:
  - de-ai-slop-look-review: palette discipline — ochre boat block pulls the eye (Opus r0 fix 6)
  - art-style-research-to-threejs: dusk beni band reads as a CG sunset (Opus r0 fix 7)
  - art-style-research-to-threejs: ripple ring reads as a UI target marker (Opus r0 fix 10)
bgm_lufs: -16
loops: bgm sea wind reel drag
oneshots: atari awase catch catch_big nibble snap splash ui
record_query: record=30&seed=16&bot=1
expect_hits: nibble=2 catch=2
rhythmic: reel

## Builder work (only these). The exact numbers are in /workspace/ai-games-lab-build/team/runs/1205-1914-008-v1/look-review-r0.md
1. Fix 6: boat, bucket, rod and lantern lose 黄土 #c8a464; boat/bucket use print-shader.js createBokashiMaterial with pigment 浅葱 #8fb3c9 and dark 藍 #2f5d8a, rail edge 生成り #efe6d2, sumi #1e1f26 outlines; rod 生成り with a thin sumi outline. Remove ochre from PALETTE and --ochre/--paper2 from style.css (gauge track and gyotaku background become 生成り).
2. Fix 7: print-shader.js SKY_FRAG beni band: strength 0.95 once uDusk > 0.15 (ramp 0..0.15); upper falloff 0.145 -> 0.02 + 0.065*uDusk; paper pre-lift 0.42 -> 0.20; edge raggedness 0.11 -> 0.6. Core must read #b8322a.
3. Fix 10: ripple ring = two rings (1.2 px and 0.8 px look), 生成り #efe6d2 at 0.7 opacity, cut into 3 arcs with ~25% gaps, expand 1.0 -> 1.6x and fade over 1.2 s, spawn only on landing / nibble / アタリ. Keep the record-mode seam clearing.
4. Keep all existing checks; run ./check.sh until ALL CHECKS PASSED; update qa/handoff.md.


Game dir (exists; edit in place): /workspace/ai-games-lab/games/008-aizuri-angler
Look brief: /workspace/ai-games-lab-build/team/runs/1205-2049-008-v2/look-brief.md


# REWORK ROUND 2 — fix ONLY these lines, change nothing else:
- A2: apply Art Director fixes 1-3 exactly as written in /workspace/ai-games-lab-build/team/runs/1205-2049-008-v2/look-review-r1.md (1. desktop-title / mobile-title | 2. desktop-title / desktop-dusk | 3. title / fight / dusk)
