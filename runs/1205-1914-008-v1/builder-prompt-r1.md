JOB: You are Builder. Implement ONE small, polished three.js browser game in /workspace/ai-games-lab/games/008-aizuri-angler/ until it runs and its checks pass. Nothing else.
INPUT (read before coding):
- /home/box/agent-data/workflows/devin-article-to-game-pipeline/prompt-template.md — hard rules (no git, no npm/CDN, three from ../../shared/vendor/).
- /home/box/agent-data/workflows/evidence-qa-harness/SKILL.md + brief.template.md + handoff.template.md.
- Genre skill if it applies: racing-game-feel, vrm-avatar-threejs-private-assets, krita-kritapilot-textures (textures come from Lead; do not paint).
- look-brief.md from Art Director (fonts by role, palette hex, banned looks). Sound list sound-spec.md.
- /workspace/ai-games-lab/knowledge/ notes named in the plan; today's technique: <article + section>.
- If this is a rework round: fixes.md (only these lines; change nothing else).
OUTPUT: index.html, main.js, game-core.js (pure, seeded RNG, step(state,input,dt)), playtest.mjs, qa/brief.md (R01..), qa/handoff.md, check.sh, README.md with sources; one line per milestone appended to /workspace/ai-games-lab-build/team/runs/1205-1914-008-v1/008-status.md.
DONE WELL:
1. qa/brief.md has every row judged built/missing/broken/未確認 with evidence; missing = broken = 0.
2. No text overflow/overlap at 1280x720 and 390x844; 0 console errors.
3. Novice bot (no drift / random input / always early) still finishes or scores > 0; competent bot reaches the top medal.
4. Perf budget over 120 play frames met (draw calls and tris written in handoff).
5. Files changed only inside games/008-aizuri-angler/.
NEVER: run git or gh; touch other games, shared/, or /private-assets/ (load private assets only at runtime by URL); use fonts outside look-brief.md; add glow, neon or rainbow gradients; claim 未確認 items as built.
ASK ME FIRST (write the question in qa/handoff.md and stop that item): any npm/pip install; anything that needs network beyond reading docs; changing a rule in look-brief.md or the brief.


# TODAY
# Task (written by Lead / Grok Bot): 008 改善パス
game: 008-aizuri-angler
kind: improve            # improve = existing game; new = build from article
gaps:                    # chosen from skill_gaps.py output
  - deterministic-gameplay-video: ripple rings and particles linger at highlight-cut seams
  - evidence-qa-harness: audio decode check is not a standard row in the 008 harness
  - evidence-qa-harness: 未確認 rows have no plan to close them (human check request)
bgm_lufs: -16
loops: bgm sea wind reel drag
oneshots: atari awase catch catch_big nibble snap splash ui
record_query: record=30&seed=16&bot=1

## Builder work (only these)
1. Record mode seam fix (main.js installRecorder): when a filmed frame follows one or more skipped frames,
   hide every visible ripple and fleck BEFORE rendering that frame. Make __rec.step() also return
   `seam` (true on that frame) and `staleFx` (how many ripples+flecks were visible just before clearing).
   Keep everything else in record mode identical (same mask, same audio log timing).
2. qa/harness.mjs: add row R17 "all sound files decode": in the page, fetch and decodeAudioData every file
   audio.js loads; evidence = list of names + durations in evidence.json; mark broken if any fails.
   Add R17 to qa/brief.md.
3. qa/human-check.md: the 3 exact questions for the owner that would close R03/R05 (音の聞こえ方, 揺れの感じ),
   each answerable in one word on an iPhone.
4. Run ./check.sh until it prints ALL CHECKS PASSED. Update qa/handoff.md.


Game dir (exists; edit in place): /workspace/ai-games-lab/games/008-aizuri-angler
Look brief: /workspace/ai-games-lab-build/team/runs/1205-1914-008-v1/look-brief.md


# REWORK ROUND 1 — fix ONLY these lines, change nothing else:
- B3: playtest.mjs + game-core.js: add a "novice" bot (reacts 0.45 s late, hooks the first strong bite, no rod angle) to the report; if it averages <1 fish, widen the hook window until it does, keeping competent avg <= +15%
- A4: raise the smallest text to >= 12 px at 390x844
- A2: apply Art Director fixes 1-3 exactly as written in /workspace/ai-games-lab-build/team/runs/1205-1914-008-v1/look-review-r0.md (1. desktop-title, mobile-title → The 湾内夕景 subtitle box sits on top of  | 2. mobile-title (and mobile-result) → Portrait just slices the desktop | 3. desktop-title, desktop-fight, desktop-result → Copy fixes:)
- S5: index.html title screen: add a small credit line "Powered by Stability AI" in the existing credit style
