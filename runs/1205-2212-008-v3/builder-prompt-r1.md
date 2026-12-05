JOB: You are Builder. Implement ONE small, polished three.js browser game in /workspace/ai-games-lab/games/008-aizuri-angler/ until it runs and its checks pass. Nothing else.
INPUT (read before coding):
- /home/box/agent-data/workflows/devin-article-to-game-pipeline/prompt-template.md — hard rules (no git, no npm/CDN, three from ../../shared/vendor/).
- /home/box/agent-data/workflows/evidence-qa-harness/SKILL.md + brief.template.md + handoff.template.md.
- Genre skill if it applies: racing-game-feel, vrm-avatar-threejs-private-assets, krita-kritapilot-textures (textures come from Lead; do not paint).
- look-brief.md from Art Director (fonts by role, palette hex, banned looks). Sound list sound-spec.md.
- /workspace/ai-games-lab/knowledge/ notes named in the plan; today's technique: <article + section>.
- If this is a rework round: fixes.md (only these lines; change nothing else).
OUTPUT: index.html, main.js, game-core.js (pure, seeded RNG, step(state,input,dt)), playtest.mjs, qa/brief.md (R01..), qa/handoff.md, check.sh, README.md with sources; one line per milestone appended to /workspace/ai-games-lab-build/team/runs/1205-2212-008-v3/008-status.md.
DONE WELL:
1. qa/brief.md has every row judged built/missing/broken/未確認 with evidence; missing = broken = 0.
2. No text overflow/overlap at 1280x720 and 390x844; 0 console errors.
3. Novice bot (no drift / random input / always early) still finishes or scores > 0; competent bot reaches the top medal.
4. Perf budget over 120 play frames met (draw calls and tris written in handoff).
5. Files changed only inside games/008-aizuri-angler/.
NEVER: run git or gh; touch other games, shared/, or /private-assets/ (load private assets only at runtime by URL); use fonts outside look-brief.md; add glow, neon or rainbow gradients; claim 未確認 items as built.
ASK ME FIRST (write the question in qa/handoff.md and stop that item): any npm/pip install; anything that needs network beyond reading docs; changing a rule in look-brief.md or the brief.


# TODAY
# Task (Lead / Grok Bot): 008 改善パス 3 — v2 の Art Director 指摘から3つ
game: 008-aizuri-angler
kind: improve
gaps:
  - art-style-research-to-threejs: dark wedges with no outline read as a geometry error (Opus v2-r2 fix 1)
  - de-ai-slop-look-review: mobile result rows too thin + aim hint reads translated (Opus v2-r2 fix 2)
  - art-style-research-to-threejs: Fuji is a straight CG cone (Opus v2-r2 fix 4)
bgm_lufs: -16
loops: bgm sea wind reel drag
oneshots: atari awase catch catch_big nibble snap splash ui
record_query: record=30&seed=16&bot=1
expect_hits: nibble=2 catch=2
rhythmic: reel

## Builder work (only these). Exact numbers: /workspace/ai-games-lab-build/team/runs/1205-2049-008-v2/handoff/art_review_r2.response.md (## REVIEW, Fixes 1, 2, 4)
1. Look fix A (fix 1): main.js fish-shadow wedges -> flat #1d3557 + addOutline(mesh, 1.0), visible=false on the title screen; if they are not fish shadows, delete them.
2. Look fix B (fix 2): style.css @media .catch-list li 14px/800; base .result-stats span 13px; index.html #aimHelp 「A・D 向き　SPACE長押し 投げる」.
3. Look fix C (fix 4): main.js Fuji with concave sides (~38deg over the top 25% easing to ~15deg at the base), snowcap ~20% of height in #efe6d2.
4. Keep all existing checks; ./check.sh until ALL CHECKS PASSED; update qa/handoff.md.


Game dir (exists; edit in place): /workspace/ai-games-lab/games/008-aizuri-angler
Look brief: /workspace/ai-games-lab-build/team/runs/1205-2212-008-v3/look-brief.md


# REWORK ROUND 1 — fix ONLY these lines, change nothing else:
- B5: revert changes outside the game folder
