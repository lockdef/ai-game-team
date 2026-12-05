Verdict: **FAIL**. All four fixes from r1 went in, and sky and outlines now reach 8. Water, paper, lighting, postfx, perf and benchmark are still below 8. The desktop frameMs tripled because of the MSAA that r1 asked for, not because of shader cost.

## DELTA

- **F1 `post-rt-quality`: DONE.**
  - MSAA can no longer drop below 2 samples, and the frameMs reset is gone ([main.js:1165-1171](main.js#L1165-L1171)).
  - shots.json reports desktop `postSamples: 2` (r1: 0).
  - In desktop-title and desktop-fight the Fuji contour, rod, fishing line and pine pads are antialiased and look clean at 1280×720.
- **F2 `print-grain-baren`: DONE.**
  - The hash no longer uses sin ([print-shader.js:38](print-shader.js#L38)), the woodgrain is a figure at 0.05 ([print-shader.js:50-52](print-shader.js#L50-L52)), and every q=low material uses `PG_LOW`.
  - Mobile frameMs is 9.35 (target ≤ 10.2; r1 was 11.2).
  - mobile-dusk and mobile-night keep the print mottle, and the flat water no longer shows the 9 px scan lines.
- **F3 `sky-printed-bands`: DONE.**
  - a) desktop-title and desktop-fight: a flat paper haze band at y≈100–125 behind Fuji and both headlands, and a pale-blue band at y≈60–78.
  - b) desktop-dusk: one flat beni band at y≈118–137 that fades briefly into paper; the two glow wedges are gone. mobile-dusk is the same. Beni covers about 1–1.5% of the frame.
  - c) The moon is now in frame: desktop-night x≈730 y≈35 with 4–5 stars, mobile-night x≈300 y≈42. Night costs 2 more draw calls (86 desktop / 66 mobile).
- **F4 `water-line-weight`: DONE, with one leftover.**
  - The near water (desktop y≈400–720) now has 3–6 px dark ink strokes and paper wave crests.
  - The glitter band is down to a few long pale strokes at y≈320–345, which is acceptable.
  - Leftover: near crests print as straight ruled lines. desktop-dusk, desktop-night and desktop-fight each show one at y≈522, x≈85–230. Each crest stroke is 240–520 px long at the bottom of the frame, while one wave of its curve spans about 1700 px, so the stroke stays straight.

**Regressions**
- Desktop frameMs went from 26.89 to 82.32 (+206%), and the 120-frame wall time from 7625 to 24044 ms (+215%).
  - Cause: the 2× MSAA from F1, computed on the CPU by SwiftShader.
  - Evidence: mobile has the same shader changes without the MSAA render target and is only +9.7%. In r1, desktop at 0 samples was only +7% (+14% wall time).
- Draw calls, triangles and shader programs are unchanged (84 desktop / 64 mobile).
- No visual regressions: the palette holds and nothing glows.

## SCORES (after/)

| axis | r1 | r2 | reason |
|---|---|---|---|
| water | 6 | 7 | Near strokes now have weight and crests. Near crests are straight lines, and dusk/night light never reaches the water. |
| sky | 5 | 8 | Printed haze bands, one beni sunset band, moon and stars in frame. The plain night sky is acceptable for a print. |
| paper | 6 | 6 | Mottle on both tiers, and the woodgrain no longer looks like scan lines. Paper-coloured areas (sails, haze band, snow, gunwale) are flat, and misregistration is invisible. |
| lighting | 6 | 6 | Dusk changes only the sky: land and water in desktop-dusk look the same as in desktop-fight (16:31). The moon lights nothing. |
| outlines | 6 | 8 | Antialiasing is back (2 samples in the capture; 4 on real GPUs while frames stay under 35 ms). Line weights are consistent: Fuji/headlands ≈2 px, boat ≈4–5 px, fishing line 1.85 px. The faint fish-shadow rim fits the style rule of no outlines on water marks. |
| postfx | 4 | 5 | Antialiasing restored. Misregistration (a 0.85/0.45 px offset mixed in at ≤10%) and the ±2% paper fibre are invisible. |
| perf | 7 | 7 | Mobile +9.7%, draw calls flat. I did not apply the "≤5 at +50% frameMs" cap: the desktop rise is the MSAA r1 routed, which r1 left to AD judgment. Desktop shader-only cost is still unmeasured, so F2 adds that measurement. |
| benchmark | 5 | 6 | Sky and edges meet the benchmark finish. Light on the water, the dusk mood and the paper finish do not yet. |

Fixes, ranked by gain per effort:
1. F1: bend and shorten the near wave crests (three lines).
2. F2: sin-free hash everywhere, plus a timing that separates the MSAA cost.
3. F3: visible misregistration of the beni block, and paper texture in light areas.
4. F4: dusk and moonlight on the land and water.

```json
{"round":2,
 "scores":{"water":7,"sky":8,"paper":6,"lighting":6,"outlines":8,"postfx":5,"perf":7,"benchmark":6},
 "verdict":"FAIL",
 "fixes":[
  {"id":"F1","axis":"water","key":"water-line-weight",
   "where":"print-shader.js WATER_FRAG crest block (L310-328)",
   "change":"Near crests print as straight rules (desktop-dusk/night/fight y~522, x 85-230): crest segments are 3-6.5 world units (240-520 px at the frame bottom) against a ~1700 px sway period. Shorten and bend them per crest row: after h1 add float crestNear = 1.0 - smoothstep(0.0, 6.0, crestSeed); then freq1 = mix(0.22, 0.38, h1) * mix(1.0, 2.4, crestNear); and crestSegWidth = mix(3.0, 6.5, h1) * mix(1.0, 0.45, crestNear); -> bottom strokes ~107-232 px on a 550-940 px sway period, bending up to ~45 px. Keep amp1: |sway1| <= 0.40 < 0.5 keeps crestSeed constant along a line, so rows never jump. crestSeed >= 6 (vis > 0.3, y < ~350) unchanged. Acceptance: no straight paper rule on the near water in any shot; near crests read as curved, tapered strokes.",
   "ref":"https://wamupdates.worcesterart.org/2019/03/travels-with-hiroshige-from-technical.html"},
  {"id":"F2","axis":"perf","key":"hash-without-sine",
   "where":"print-shader.js hash() in BOKASHI_FRAG, LAND_FRAG, WATER_FRAG, SKY_FRAG, POST_FRAG and OUTLINE_VERT / main.js __qa.metrics()",
   "change":"1) Replace every float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123); } with the pgHash body: float hash(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); } (paste the body: WATER_FRAG declares hash before PRINT_GRAIN, POST_FRAG has no PRINT_GRAIN). OUTLINE_VERT: float hash(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }. Removes ~24 sin per water fragment and ~16 per sky fragment. 2) Make the MSAA share measurable: metrics() also returns renderMs and renderMsNoAA, each the mean of 6 post.render(scene, camera, sceneTime) calls closed by renderer.getContext().finish(), first at the current samples, then after post.setSamples(0); restore the previous count afterwards (q=low: both equal). Acceptance: mobile frameMs <= 9.0 with F3/F4 in; desktop frameMs * renderMsNoAA / renderMs <= 32.3 (r0 +20%). Hash patterns change: re-shoot and confirm no new glitter band and kasumi breaks still clear of Fuji.",
   "ref":"shader-finish-benchmarks.md, Perf guard"},
  {"id":"F3","axis":"postfx","key":"kento-zure-visible",
   "where":"print-shader.js POST_FRAG main() + PRINT_GRAIN printGrain()",
   "change":"Misregistration (0.85/0.45 px mixed at <=10%) and fibre (+-2%) are invisible; paper areas are flat. a) Beni block printed 1 px off, sumi never moves: replace the off/darker/mix lines with vec3 offB = texture2D(tDiffuse, vUv - vec2(1.0, -1.0) * px).rgb; float beniHere = smoothstep(0.10, 0.22, col.r - max(col.g, col.b)); float beniOff = smoothstep(0.10, 0.22, offB.r - max(offB.g, offB.b)); float notInk = smoothstep(0.03, 0.08, dot(col, vec3(0.2126, 0.7152, 0.0722))); col = mix(col, offB, beniOff * (1.0 - beniHere) * notInk * 0.9); col = mix(col, uPaper, beniHere * (1.0 - beniOff) * 0.65); (torii and float tip: 1 px paper sliver inside the key line on their upper-left edges, beni overprint only onto non-ink neighbours; whole-pixel offset stays crisp). b) Washi on light areas: replace the fibre line and the paperish multiply with vec2 fc = vUv * uResolution; float lum = dot(col, vec3(0.2126, 0.7152, 0.0722)); float paperArea = smoothstep(0.20, 0.60, lum); float tooth = noise(fc * 0.55) - 0.5; float fib = smoothstep(0.64, 0.90, noise(fc * vec2(0.075, 0.55) + 11.0)); col *= 1.0 + tooth * mix(0.025, 0.07, paperArea) - fib * 0.05 * paperArea - grain; (~1.8 px tooth, sparse 13x2 px fibres; keep the grain line). c) q=low has no post pass: in printGrain, under #ifdef PG_LOW, multiply the returned colour by 1.0 + (pgNoise(fc * 0.55) - 0.5) * 0.07 * (1.0 - ink) (sails, kasumi, float body on mobile). Acceptance: desktop-title kasumi band, sails and snow show tooth/fibre at 1:1; the desktop-dusk torii shows the paper sliver; mean luminance of colour areas moves < 2%.",
   "ref":"https://github.com/lemomo-ai/lemo-opuscar/blob/main/styles/ukiyoe/STYLE.md"},
  {"id":"F4","axis":"lighting","key":"land-time-of-day-ramp",
   "where":"print-shader.js WATER_FRAG (end of main) + BOKASHI_FRAG/LAND_FRAG dusk tint / main.js updateWorld()",
   "change":"Dusk and night change only the sky (desktop-dusk land/water = desktop-fight). a) Moon path as printed dashes, no colour lift: WATER_FRAG uniforms uMoonSx, uDusk, uBeni (hex beni); after the paper mix add vec4 vp = viewMatrix * vec4(vWorld, 1.0); float sx = vp.x / max(0.001, -vp.z); float moonPath = (1.0 - smoothstep(0.55, 1.0, abs(sx - uMoonSx) / mix(0.020, 0.007, vis))) * smoothstep(0.28, 0.60, vis) * (1.0 - smoothstep(0.93, 0.99, vis)) * smoothstep(0.34, 0.60, uNight); col = mix(col, uPaper, clamp((contour + crest) * moonPath, 0.0, 1.0) * 0.85); updateWorld: camera.updateMatrixWorld(); moonV.set(6.0, 9.4, -78.8).applyMatrix4(camera.matrixWorldInverse); waterMat.uniforms.uMoonSx.value = moonV.x / -moonV.z; waterMat.uniforms.uDusk.value = dusk; (6.0 = crescent centroid; column under desktop x~728 / mobile x~300, half-width ~22 px at y~360 narrowing to ~11 px at the horizon). b) Beni on the far water: float duskStroke = smoothstep(0.70, 0.76, vis) * (1.0 - smoothstep(0.86, 0.90, vis)) * clamp(uDusk / 0.15, 0.0, 1.0) * (1.0 - uNight); col = mix(col, uBeni, clamp(contour * duskStroke, 0.0, 1.0) * 0.70); (far hairlines at desktop y~197-225 print beni, ~1% of frame, beni total <= 3%). c) Dusk silhouette in BOKASHI_FRAG and LAND_FRAG: col *= mix(vec3(1.0), vec3(0.66, 0.70, 0.84), uDusk * (1.0 - uNight) * uNightAmt); (was 0.82, 0.86, 0.94 without uNightAmt; lantern nightAmt 0 stays paper, boat takes half). Acceptance: desktop-night and mobile-night show a column of broken paper dashes under the moon from the horizon, fading out by y~360 on desktop; desktop-dusk Fuji, headlands and pines clearly darker than desktop-fight; the water colour itself is not lifted (no glow); 0 new draw calls.",
   "ref":"shader-finish-benchmarks.md item 7; https://www.mdpi.com/2413-4155/2/2/32"}
 ],
 "backlog":[
  "water-fuji-reflection: analytic mirrored Fuji in WATER_FRAG (r1 backlog); the day water's remaining gap once F1/F4 land.",
  "sky-night-bands: keep kasumi at night as asagi (uNight * 0.72 -> 0.45; paper band turns asagi at night instead of being erased) and star radius 0.07-0.12 -> 0.10-0.16; the field above Fuji in desktop-night is blank.",
  "boat-hull-pale: boatWood dark ai -> deep, strength 0.82 -> 0.9; the bow reads as pale plastic in every shot.",
  "print-grain-texture: bake mottle + woodgrain + fibre into one 256x256 DataTexture; also lets snow (flatPaper) and gunwale (rimMat) take grain via onBeforeCompile while keeping material.color for __qa.look().fuji.snowColor.",
  "fish-shadow-rim-weight: optional x1.6 flat-mode extrusion; the style rule keeps water marks unoutlined, so only if the fish read needs it.",
  "mobile-play-framing: portrait FOV 30 crops Fuji's summit and the torii (mobile-dusk/night); composition, not shader.",
  "msaa-gpu-check: on a GPU capture, confirm q=high holds 4x at 16.7 ms; the 35 ms step-down only trips on swiftshader."
 ]}
```