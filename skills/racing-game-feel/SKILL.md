---
name: racing-game-feel
description: >-
  Use when building or tuning an arcade racing or time-attack game: a drift
  anyone can do with charge tiers and boost, assists tuned with novice and
  expert bots, a ghost rival with splits, trackside dressing, speed feel, and
  circuit road markings modelled on real racing games.
---
# Racing game feel (drift, boost, ghost, trackside)

From 007 ミルフィ・スカイカービング, versions v1 to v5.
Method notes:
- `knowledge/design/hover-race-drift-boost.md`
- `knowledge/design/ghost-rival-time-attack.md`
- `knowledge/visual/racing-trackside-and-speed.md`
- `knowledge/visual/circuit-road-and-crowd.md`

## 1. Track and core
1. Build the track as a Catmull-Rom spline resampled by arc length, storing the tangent and curvature at each point.
   - The player lives in (s, d) coordinates: distance along the track and lateral offset. A wall test is then just `|d| > halfWidth − boardHalf`.
2. Run the rules in a fixed-step deterministic `game-core.js`. Bots go through the same `step`.
3. Time attack: 3 laps, with medal targets set from the bots (007: gold ≤ 90 s, silver 97 s, bronze 106 s).
   - Always show 「残り○周」 and the target time. R gives an instant retry (Sakurai's "tempo"; kociden/sakurai-skill).

## 2. Drift that anyone can do (v5, after the user said 「ドリフトが難しすぎる」)
Sources:
- Mario Kart 8 DX drift and Smart Steering: https://www.nintendo.com/jp/ichikara/aabpa/index_en.html , https://www.mariowiki.com/Smart_Steering
- Sonic Racing CrossWorlds hold-to-charge: https://traxion.gg/sonic-racing-crossworlds-tips-and-tricks/
- Ridge Racer 3D's one-button drift with forgiving walls: https://www.everyeye.it/notizie/ridge-racer-3d-sar-pi-accessibile-90205.html
- Hot Shot Racing, "anyone can drift in race one": Wireframe #39
- Tiers on Mario Kart's Mini-Turbo: https://game8.jp/mariokart8dx/145332

Settings 007 shipped (`RULES`):

| Rule | Value |
|---|---|
| Entry | while the button is held, steering > 0.12 starts the drift at any time, so pressing before steering works |
| Minimum speed | 9 |
| Line assist | with neutral steering, the drift follows track curvature (`driftAssist` 0.8 + 0.12 inward bias); tilting in or out tightens or widens it |
| Wall guard | within 1.6 m of the wall, steering into the wall gets pushed back at 2.0 rad/s |
| Wall hits | a scrape keeps the charge; a hard hit costs **one** tier (not all of it) |
| Tier times | 0.4 / 0.9 / 1.5 s |
| Boost on release | 0.75 / 1.25 / 1.9 s |
| Drift decel | 0.7/s |

- Each tier changes three things at once: **a separate flat colour** (blue, orange, pink; no gradient), the arc-sound pitch, and the FOV kick.
- On-screen cue before curves: 「SPACEを押しながら曲がろう」, then 「押し続けて火花をためよう」. Stop showing it after 4 drifts.
- **Tune with bots, not by feel alone.** Three bots in `playtest.mjs`:
  - AUTO/expert: 86.27 s, gold.
  - No-drift: 95 s. Gold must require drifting.
  - Novice (holds the button through curves and only steers the curve's way): v4 109 s, 0 boosts, 162 wall hits → v5 92 s, 21 boosts, 27 hits (silver).
  - A wall assist of 2.6 let the novice take gold, so 2.0 was kept.
- Playtest asserts (13):
  - pressing first and then steering starts a drift;
  - with neutral steering, the tightest curve (curvature 0.039) reaches pink without touching a wall;
  - a hard hit drops exactly one tier.

## 3. Ghost rival and splits (v3)
Sources: https://gamemechanicshoard.com/mechanic/ghost-data/ , https://tparkergames.substack.com/p/trackmania-and-the-one-more-run-feeling , https://kcimgdliamgallacher.wordpress.com/2016/01/28/forza-6-analysis/

- Record (s, d, yaw) at 10 Hz, about 20 KB per race. Keep one personal best in localStorage.
- First run: a **staff ghost** from the deterministic AUTO bot, slightly faster than gold (88.18 s against 90 s). A ghost about 2% faster motivates; a much faster one just becomes wallpaper.
- Split = the ghost's time when it reached the same s (`timeAt(ghost, s)`), which stays fair across different racing lines.
  - Show it on lap banners (−0.35 and so on), and add 「自己ベスト更新!」 on the results.
- Draw the ghost in a semi-transparent paper colour (opacity ~0.4–0.55, no depthWrite) that fades when it overlaps you. No glow.
- Minimap: small, in a top corner. You are an orange dot; the ghost is a hollow dot.
- Tests:
  - the staff ghost finishes;
  - `timeAt(poseAt(t)) ≈ t`;
  - the same line gives a split of 0;
  - a save/load round trip works.

## 4. Trackside and speed feel (v3)
Sources:
- Forza GDC "Art Direct for 100 MPH": https://www.youtube.com/watch?v=COqSiGFnK50
- https://gamedesign.gg/articles/racing-game-design/
- https://c4rl05.github.io/pcg-ts/guides/racetrack.html
- https://www.gamedeveloper.com/design/racing-level-design-the-rally-case
- https://www.vectorunit.com/blog-posts/2016/12/14/making-tracks

Steps:
1. Shoot the same five situations (grid, straight, drift, boost, result), lay them out against official screenshots of real racing games, and list the gaps.
2. Dressing that also gives directions:
   - poles every 16 m;
   - kerbs on the inside of corners and chevron boards on the outside;
   - an arch 22 m before long corners;
   - a start gate with 6 lights and grandstands;
   - 1–3 landmarks, such as a lighthouse at the vanishing point or wind turbines.
3. Speed feel:
   - FOV widens with speed; the camera sits low and lags slightly;
   - reference objects close to the player;
   - 3D wind streaks;
   - edge-only radial blur on HIGH/MED.
4. Performance:
   - bake flat props into one vertex-coloured geometry; use InstancedMesh for rotors and lights;
   - place props with a deterministic RNG plus occupancy circles;
   - set per-tier counts (crowd 1520 / 900 / 390).

## 5. Circuit road and crowd (v4)
- The road must not read as a public street:
  - no centre line, no yellow;
  - continuous white edge lines about 20 cm wide (FIA Appendix O 7.6, FIM 4.11);
  - a darker rubbered groove with broken edges;
  - a few single tyre marks;
  - start line and grid boxes as a decal mesh lifted 2 cm with polygonOffset (PiBoSo, Assetto Corsa).
  - Paint it with the krita-kritapilot-textures skill.
- Crowd: camera-facing billboard "cardboard people" in a single draw call (the rFactor 2 approach; GPU Gems 3).

## Checks
- `playtest.mjs` asserts the expert, no-drift and novice bot bands.
- check.sh passes 3 times.
- A drift-cue screenshot exists, and the situational contact sheet has been compared against the references.

## Known gaps / to verify next build
- The drift assist values are proven only by bots. No human has played since v5. Ask the user for a lap time and a 1-line feel note.
- Wall hits are still weak in feel (planned: stronger shake, sound layering, a short speed scrub).
- Not done: a replay mode, a sky that changes with the time of day, the roughness tweak under tyre marks, and a v5 GPU benchmark on the Mac.
- In the video the ghost overlaps the AUTO line, because the bot and the staff ghost are the same driver. For videos, use a different ghost or hide it.
