# 009 status
09:23 start (routine). Article: vol.4 blender-skills (EL4CTEO/blender-skills) — technique: headless Blender asset build + asset-qa gate + web glb export.
## Gaps to close
1. devin-article-to-game-pipeline: log run start/end time + session size in status.
2. devin-article-to-game-pipeline: grep that counts source URLs per README section.
3. art-style-research-to-threejs: verify the checklist prevents the "flat CG" first pass on a new style.
Mac (audio/Opus): offline at start -> ship silent with audio hooks unless it comes back.
09:25 research done (tin toy litho, charge-release, fonts, clearcoat); game folder + fonts ready; RoomEnvironment vendored to shared/vendor/addons/environments. NEXT: Devin prompt + run
09:26 Devin run 1 started (swe-2-1-max, Free). log 009-run.log NEXT: refs + knowledge notes while it runs
09:28 swe-2-1-max/xhigh refused server-side (error 13); run-devin.sh now probes+falls back. Devin run 1 restarted. NEXT: refs + knowledge
09:29 devin: reference game, knowledge notes, blender-skills routing and required SKILL.md files inspected NEXT: design assets/core and run Blender environment report
09:29 knowledge notes written (visual/showa-tin-toy-litho.md, design/windup-charge-release.md + README rows); refs sheet 009/refs/refs-sheet.jpg. NEXT: poll Devin
09:36 audio: 12 jobs x3 takes on Mac (3m29s incl. setup), picks -> games/009/sound (14 sounds incl. 3 tick variants), audition 009/audio/audition-009.mp3. NEXT: tell Devin sound exists (prompt2 after run), poll
09:44 devin: Blender toy assets modeled, UV packed, per-asset QA gate pass true; web GLB exported at 350K NEXT: implement game core, renderer, litho UI and harness
10:01 devin: runtime, deterministic playtest, browser harness, fonts, README/LICENSES implemented; first full check reached harness with only input timing issue NEXT: complete three clean check runs
10:05 devin: all checks passed 3 consecutive runs; browser verdicts built=14 missing=0 broken=0 uncounfirmed=1; Blender QA all pass NEXT: complete
10:07 Devin run1 EXIT 0 (38 min, 477 msgs/136 tools), check 3x pass, built 14/未確認 1. NEXT: look review vs refs, prompt2
10:09 look review r0 vs refs: matte-plastic look, stuck-on decal planes, cab text 記達, blob house print, beige void bg, paper cup. prompt2 (audio wiring + look deltas, Bokeh vendored) started -> 009-run2.log

10:09 devin: second pass started; inspecting existing implementation and assets
10:09 knowledge: visual/blender-agent-skills-asset-gate.md, audio/tin-toy-clockwork-sfx.md + README rows. NEXT: wait run2
10:10 knowledge Page updated (EditCanvas, 4 edits, no new image slot). NEXT: wait run2
15:25 resume: inspected run2 -> died with NO game file changes after run1 (only shared/vendor + knowledge new). Rerunning as prompt2b via run-devin.sh -> 009-run2b.log. NEXT: poll, check.sh 3x, QA shots
15:30 devin: audio wiring done (real files, seeded tick variants/rate jitter, speed-driven loop, BGM duck, decode harness); investigating unrelated desktop key-up flake
15:44 devin: tin sheen done (ink/bare-tin PBR split, clearcoat, stronger RoomEnvironment; closeup shows bright cab/bevel streaks)
15:44 devin: decals removed and litho atlases mapped directly onto re-exported GLB UV islands
15:44 devin: cab print corrected to 配達 with non-mirrored side UVs plus printed windows/driver/grille/maker marks
15:44 devin: house print rebuilt as clapboard/brick walls, signed shops, curtains/occupants, doors and tiled roofs
15:55 devin: background replaced with two-wall shoji/plaster room, window light and low chest; HIGH uses BokehPass+OutputPass, LOW stays direct
15:55 devin: foreground cup rebuilt as glossy deep-green 湯のみ with cream inner rim and wooden coaster
15:58 devin: docs updated (sound/license, before-after look, Bokeh tiers, source URLs per section); font subset rerun; Blender review PNGs verified 6x480px under 200KB
16:03 devin: verification complete: check.sh printed ALL CHECKS PASSED in 3 consecutive runs; verdicts built=15 broken=0 missing=0 未確認=1; perf HIGH/Bokeh=188/52270 LOW=111/34250
16:05 Devin run2b EXIT 0 (39 min, 555 msgs/133 tools), built 15/未確認 1. NEXT: my check.sh 3x, look screenshots, name guard, docs, publish
16:10 my check.sh 3x pass (built 15/missing 0/broken 0/未確認 1), shots reviewed, README+index rows added, name guard clean (Opus review skipped: optional, 未確認). NEXT: publish.sh
16:10 PUBLISHED 8de29a0 pushed to main. screenshots in 009-deliver/. NEXT: user verify URL on device; Opus review 未確認
16:35 look-loop start (user: no skipping Opus/video). r0 baseline pack -> Mac Opus max (009-look/r0). NEXT: fix 4 known issues while Opus runs
16:43 known fixes done by me: closeup blocks = metal/rough fleck squares in litho tinPbrCanvas (not shadow map) -> tiny soft dots; shadow frustum follows view + normalBias .045; portrait hides fg cup/pencil; title maker-print MADE IN JAPAN (no dup); bake static meshes by material -> HIGH 188->115 calls, LOW 111->58; harness now budgets HIGH <120. NEXT: check.sh 3x, commit, ingest Opus r0
16:49 Opus r0 (666 s, max): FAIL mat4 mod5 light5 comp5 env4 ui6 mob4 perf4 overall5; must M1 tin-fleck M2 calls M3 event-wrap M4 title M5 pads. check 3x pass after my fixes; committed. NEXT: r1 edits (M1 metal-from-sheet, M3, M5 pads, S1 copy, S3 mat, S4 tatami)
16:56 r1 applied by Lead (Opus r0 M1-M5,S1-S4: metal-from-sheet, nowrap, tin pads, copy, mat detail, tatami+legs, axle-merged wheels, table shadow). harness 15/0/0/1 perf high 102 low 50. shots -> 009-deliver/r1. NEXT: check 3x, commit, Opus r1
17:01 r1 check 3x pass, fonts resubset, committed 72ddf10. Opus r1 running on Mac. NEXT: video capture
17:10 Opus r1 (850 s): FAIL mat6 mod5 light6 comp5 env6 ui7 mob6 perf10 overall6; must: room-floor-void (back wall end), fg-pencil-primitive, truck-side-block. video capture killed (dry run rendered every frame; adding skip-render + r2 look first). NEXT: r2 edits
17:16 r2 applied (wall extend, rim pencil, fender tabs removed, title card off truck, 次も, label keyline, soft wall). harness 15/0/0/1 high 103 low 52. NEXT: Opus r2 + check 3x
17:21 r2 check 3x pass, committed 7c9851d. NEXT: video capture (nohup), wait Opus r2
17:31 Opus r2 (737 s): FAIL mat6 mod6 light6 comp6 env7 ui8 mob7 perf10 overall7; must: fg-cup-floating. r3 applied (cup ease-out, lens falloff, mat tufts/creases, bare-tin litho edges, handle off 達). NEXT: check 3x, Opus r3, video
17:37 r3 check 3x pass, committed a68870c. video capture started (nohup) while Opus r3 runs
17:42 Opus r3 (631 s): PASS must_fix=[] mat6 mod6 light7 comp7 env7 ui8 mob7 perf10 overall7. applying its 4 should-fix as r4 (edge wear, result card left, tatami joints, handle); capture restarted after
17:44 r4 applied (edge wear chips, result card left, tatami joints, handle under beltline). harness 15/0/0/1. nohup run-r4.sh: check 3x then capture (009-video/r4.log)
17:53 r4 check 3x pass, committed 4daf7fe. capture running (nohup). NEXT: Opus r4 shots review
17:53 Opus r4 started on Mac
17:59 capture bug: __rec.step returned film:false on dry/pre-roll frames -> record.mjs never advanced (infinite). fixed film:true, capture restarted (run-cap.sh)
18:05 Opus r4 (638 s): PASS must_fix=[] mat6 mod6 light7 comp8 env8 ui8 mob7 perf10 overall7. r5 = its 4 should-fix applied (pad keyline+arrows, creased normals tyres/lamps, rubs+scratches, result card 38vw). r4 capture still running (pipeline test); recapture after with r5
18:05 Opus r4 (638 s): PASS must_fix=[] mat6 mod6 light7 comp8 env8 ui8 mob7 perf10 overall7. r5 = its 4 should-fix applied (pad keyline+arrows, creased normals tyres/lamps, rubs+scratches, result card 38vw). r4 capture running as pipeline test; recapture with r5 after
18:08 r5 harness 15/0/0/1 high 103 low 52; fixed record virtual time (frameNo) + mixdown bgm. nohup run-r5.sh (check3x->capture->mix->encode->cut), markers in 009-video/r5.log
18:14 r5 check 3x pass. capture stopped: new scope = Sakurai game-feel pass before video
18:17 Sakurai pass implemented (risk-reward scoring, ギリギリ巻き, streak, あと○ HUD, hitstop/vertical shake, edge teeter, Enter/R retry); README+knowledge note; fonts resubset; check3 running
18:29 check3 pass (15/0/0/1, high 103 low 52). commit 56b92ea pushed (r5 + sakurai). packing Opus r5
18:29 Opus r5 started on Mac; video capture restarted (post-sakurai, commit 56b92ea)
18:40 Opus r5 PASS 471s: mat7 mod7 light7 comp8 env8 ui8 mob8 perf10 overall8; must_fix none; should: event-call-colour-code, hud-next-rank-small, wind-gauge-risk-band, event-call-over-truck -> applying as r6, capture stopped
18:52 r6 check3 pass 15/0/0/1 high103 low52; committed; video pipeline restarted
18:53 new scope: Blender hen + tyre/lamp segments; capture stopped (re-record after)
18:55 Blender r7: hen remodel (raised back, neck, 5-leaf tail fan, comb+wattle, wing plates, feet), tyres 40 seg / rims 32 / hubs 20, lamps 32 + tin bezel; nohup 009-blender/rebuild.sh
19:12 Blender r7 rebuilt: all 10 asset QA pass, GLB 421.8KB; hen review shot blender/qa/review_hen.png; check3 running
19:25 check3 after Blender: run1 rc=3 (R05/R10 input test), run2/3 pass -> rerunning check3 keeping failed evidence
19:37 check3 pass x3 (15/0/0/1, high 103/66610 low 52/39836); earlier R05/R10 flake 1 of 6 runs
19:37 r7 committed; video pipeline started; Opus r7 pack built
19:44 resumed after interrupt: capture running (6 procs), Opus r7 running on Mac (no review yet); Mac reported offline
19:48 Opus r7 FAIL 464s: mat8 mod8 light8 comp7 env8 ui8 mob8 perf10 overall8; must: fall-sinks-through-table; should: event-call-success-stroke, event-points-size-mobile, mat-grass-specks. capture stopped -> r8
19:49 r8 fixes applied (fall tip-over, success stroke, +pts 26px min, printed tufts); check3 running
19:58 check3 pass; r8 committed; video pipeline started; Opus r8 pack
20:07 Opus r8 PASS 431s: all 8 (perf10, overall8), must none; should: mobile-fall-truck-offframe -> applying r9, capture stopped
20:08 r9 fix applied; check3 running
20:18 R05/R10 flake root cause: fixed 180ms sample after release lags on loaded box (desktop releaseSnap still winding; mobile not running). harness now polls 40ms x25. check3 rerun
20:28 r9 check3 pass x3, committed; video pipeline started
20:57 video done: 58.99 s, mix -16 LUFS, cues: 19 release / 15 deliver+perfect / 17 bump
20:57 Opus r9 (shots + video sheet) started
21:09 Opus r9 PASS 510s (all 8, perf 10, overall 8), must none; should: delivery-spot-behind-house, mobile-portrait-fov-narrow, hud-timer-final-seconds -> applying r10 (re-record after)
21:09 r10 fixes applied; playtest 8/8; check3 running
21:21 r10 check3 pass x3 (high 103/66610 low 56/41148), committed; finals refreshed; r9 video kept in 009-video/r9-video; re-record started
21:45 r10 video done 58.995 s h264 1280x720 30fps + aac; cues 16 release / 11 deliver+perfect / 11 bump
21:46 Opus r10 confirm (shots + r10 video sheet) started; before/after + finals already from r10 evidence
21:55 Opus r10 PASS 414s: mat8 mod8 light8 comp8 env8 ui8 mob8 perf10 overall8; must none; 1 optional should: offscreen-target-pointer (not applied, reported). LOOP DONE at 0c5e787
21:56 new scope: offscreen target arrow (research done: framesprite, takasuki, bobthief, gametech.byte888, brunodelorence) + differentiate duplicate shop names
21:57 r11: arrow + パン屋 implemented, note+README, fonts resubset, playtest 8/8; check3 running
22:03 r11 check3 x3 pass (high 103/65962 low 56/40716); committed; r10 video kept; re-record started; Opus pack after video (rule 6 check added to pack.sh)
22:27 r11 video done 58.995 s h264 1280x720 aac
22:28 Opus r11 started (pack complete, 16 named files)
22:40 Opus r11 PASS 631s all 8, perf 10, overall 8, must none; should: target-arrow-edge-placement, target-arrow-reads-as-button, hen-generic-litho-sheet -> applying r12 (small, user wants nothing left)
22:40 r12 applied (arrow placement, ring+orbiting tip, hen feather sheet); check3 running
22:46 r12 check3 x3 pass (high 103/65962 low 56/40716); committed; re-record started
- 23:10 r12 video CUT_DONE 58.995s; arrow shot refreshed
- 23:15 Opus r12 started on Mac
- 23:19 Opus r12 PASS 268s, all 8 perf 10, must_fix [] should_fix [] -> STOP (no known issues)
