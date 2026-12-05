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
